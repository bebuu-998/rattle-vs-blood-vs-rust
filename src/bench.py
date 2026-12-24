"""Linux x86-64. Supply directories for three executables and data. All verification is outside the clocks."""
import sys,subprocess,struct,hashlib,pathlib,random,itertools,statistics,os,json
P=pathlib.Path
exe,data=map(P,sys.argv[1:3])
names=('rattle','blood','rust')
seeds=(42,314,2026)
cpu=int(os.environ.get('RACE_CPU','3'))
def digest(v):return hashlib.sha256(v).hexdigest()
def read(n):return (data/n).read_bytes()
expected=read("answer.bin")
check=sum(x[0] for x in struct.iter_unpack('<Q',expected))
inputs={i:read(f'input-{i}.bin') for i in seeds}
rows={i:read(f'rows-{i}.bin') for i in seeds}
def one(name,seed):
 cmd=['taskset','-c',str(cpu),'bwrap','--unshare-all','--clearenv','--die-with-parent','--new-session','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--ro-bind','/usr','/usr','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--ro-bind',str((exe/name).resolve()),'/main','--','/main']
 r=subprocess.run(cmd,input=inputs[seed],stdout=subprocess.PIPE,timeout=20,check=True).stdout
 if len(r)!=16_000_256:raise RuntimeError((name,len(r)))
 hdr=struct.unpack_from('<32Q',r)
 if not (hdr[0]==check and r[256:8000256]==rows[seed] and r[8000256:]==expected and all(x<y for x,y in zip(hdr[1:-1],hdr[2:]))): raise RuntimeError((name,hdr[0],check,hdr[1:],digest(r[256:8000256]),digest(r[8000256:])))
 return list(hdr[1:])
print('Warmups. Checksum, full intermediate and output required on every invocation.',flush=True)
for name in names:
 t=one(name,42)
 print(name,t[0],t[10],t[-1],'ns, verified',flush=True)
if '--smoke' in sys.argv:sys.exit(0)
session=int(sys.argv[3]) if len(sys.argv)>3 else 1
rng=random.Random(1026+session)
blocks=[]
for cycle in range(2):
 turns=list(itertools.product(seeds,itertools.permutations(names)))
 rng.shuffle(turns)
 blocks+=turns
trials=[]
for i,(seed,order) in enumerate(blocks):
 stamps={name:one(name,seed) for name in order}
 trials.append(dict(seed=seed,order=order,ns=stamps))
 print(i+1,seed,' '.join('%s %.3f'%(k,v[-1]/1e6) for k,v in stamps.items()),flush=True)
meta=dict(cpu=cpu,cpu_model=next(s.split(':')[1].strip() for s in P('/proc/cpuinfo').read_text().splitlines() if s.startswith('model name')),kernel=os.uname().release,executable_sha256={n:digest((exe/n).read_bytes()) for n in names},fixture_sha256={f.name:digest(f.read_bytes()) for f in data.glob('*.bin')},trials=trials)
meta['median_ms']={n:statistics.median(x['ns'][n][-1] for x in trials)/1e6 for n in names}
print(meta['median_ms'])
P(f'set-{session}.json').write_text(json.dumps(meta,indent=2))
