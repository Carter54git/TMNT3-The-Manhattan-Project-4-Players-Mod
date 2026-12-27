import numpy as np
from pathlib import Path
import sys
def stats(data):
 # Center scanline visibility of each 8x16 hardware sprite.
 y=data[:,:,0].astype('i2')
 visible=(y<192)&(np.sum((abs(2*(y[:,:,None]-y[:,None,:])+1)<=15) & (np.arange(64)[:,None]>np.arange(64)),axis=2)<8)
 lost=total=0
 for i in range(len(data)-1):
  old={k:v for k,v in zip(data[i].view('u4').ravel().tolist(),visible[i].tolist()) if k%256<192}
  new={k:v for k,v in zip(data[i+1].view('u4').ravel().tolist(),visible[i+1].tolist()) if k%256<192}
  if old==new and np.array_equal(data[i],data[i+1]):continue
  for k in old.keys()&new.keys():
   total+=1;lost+=int(old[k]!=new[k])
 return round(100*lost/max(1,total),2),float(round(100*(1-visible.sum()/(y<192).sum()),1))
for p in sorted(Path('.').glob('*.bin')):
 if not p.name.startswith(('moriginal-', 'mr29-', 'nestopiaoriginal-', 'nestopiar29-', 'fx', 'fb')):continue
 raw=p.read_bytes()
 a=np.frombuffer(raw[:len(raw)//257*257],dtype='u1').reshape(-1,257)
 print(p,len(a),sum(a[:,0]>0),*[stats(a[a[:,0].astype(bool)==b,1:].reshape(-1,64,4))for b in (False,True) if np.any(a[:,0].astype(bool)==b)],flush=True)
