from report29 import *
from itertools import groupby
import subprocess,concurrent.futures
def audit(tag):
 ds=list(rows(tag))
 assert ds[0][0]==0 and ds[-1][1]==15
 assert all(a[0]<b[0] for a,b in zip(ds,ds[1:]))
 assert [l for l,_ in groupby(r[1] for r in ds)]==list(range(16))
 assert [k for k,_ in groupby((l,b) for t,l,p,b,*_ in ds if p==14 and b)]==expected
 assert [l for l,_ in groupby(r[1] for r in ds if r[2]==17)]==list(range(15))
 assert 'resume' not in Path('run29'+tag,'events').read_text()
 for flag in [[],['proof']]:
  log=subprocess.check_output([sys.executable,'audit29.py',tag[:2],tag[2],*flag])
  Path(('proof' if flag else 'pad')+tag+'.txt').write_bytes(log)
  if flag:assert log.count(b'verified')==13 and b'ending' in log
 print(tag,ds[-1][0])
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(audit,tags))
