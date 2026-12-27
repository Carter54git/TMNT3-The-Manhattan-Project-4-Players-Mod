import subprocess,sys
from pathlib import Path
assert not list(Path('.').glob('run29??'))
ps=[subprocess.Popen([sys.executable,'run29.py',e,n]) for e in ['ru','us'] for n in '34']
assert [p.wait() for p in ps]==[0]*4
