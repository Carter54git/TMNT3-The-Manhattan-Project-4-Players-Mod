import subprocess,sys
from report29 import tags
for tag in tags:
 subprocess.run([sys.executable,'audit29.py',tag[:2],tag[2],'5000','40'],check=True)
