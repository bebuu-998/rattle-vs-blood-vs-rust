"""Pack 1,000,000 pixels for testing. No image file parsing in the timed code."""
import subprocess, hashlib
from pathlib import Path
import numpy as np, imageio_ffmpeg as ff
base=Path(__file__).resolve().parent
d=base.parent/'data'
d.mkdir(exist_ok=True)
raw=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(base/'date.png'),'-vf','scale=1000:1000:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
rgb=np.frombuffer(raw,'u1').reshape((-1,3)).astype('<u8')
i=np.arange(1000000,dtype='<u8')
v=((i//1000)<<34)|((i%1000)<<24)|(rgb[:,0]<<16)|(rgb[:,1]<<8)|rgb[:,2]
def store(n,a):
 data=a.astype('<u8').tobytes()
 (d/n).write_bytes(data)
 print(n,hashlib.sha256(data).hexdigest())
store('answer.bin',v)
for seed in [42,314,2026]:
 a=np.random.Generator(np.random.PCG64(seed)).permutation(v)
 store(f'input-{seed}.bin',a)
 store(f'rows-{seed}.bin',a[np.argsort(a>>34,kind='stable')])
