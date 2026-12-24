import os, sys, struct, hashlib, pathlib, json, subprocess
from pathlib import Path
p=Path('data')
r=json.loads(Path('results.json').read_text())
def digest(b):return hashlib.sha256(b).hexdigest()
expected=(p/'answer.bin').read_bytes()
rows=(p/'film-rows.dat').read_bytes()
inp=(p/'film-input.dat').read_bytes()
exe=Path(sys.argv[1]).resolve()
audit={}
for name in ('rust','blood','rattle'):
 assert (exe/name).is_file()
 cmd=['taskset','-c',os.environ.get('RACE_CPU','3'),'bwrap','--unshare-all','--clearenv','--die-with-parent','--new-session','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--ro-bind','/usr','/usr','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--ro-bind',str((exe/name).resolve()),'/main','--','/main']
 got=subprocess.run(cmd,input=inp,stdout=subprocess.PIPE,timeout=20,check=True).stdout
 assert len(got)==16_000_256
 assert got[256:8000256]==rows and got[8000256:]==expected
 print(name,'Two byte-exact passes, 1,000,000 pixels',digest(got[8000256:]))
 audit[name]=dict(after_1=digest(got[256:8000256]),after_2=digest(got[8000256:]))
(exe/'filmcheck.json').write_text(json.dumps(dict(input=digest(inp),checks=audit),indent=2))
