from pathlib import Path
import hashlib,sys,zipfile,shutil
out=Path('dist')
folder=Path('.')
tags=['ru3','ru4','us3','us4']
expected=[(0,1),(2,2),(3,3),(3,4),(5,5),(6,6),(7,7),(8,8),(9,9),(11,10),(12,6),(13,11),(14,12)]
def rows(tag):
 for line in Path('run29'+tag,'events').read_text(encoding='ascii').splitlines():
  if line and line[0].isdigit():
   yield tuple(map(int,line.split()[:9]))
def summary(tag):
 data=list(rows(tag))
 fights=list(dict.fromkeys((l,boss)for t,l,p,boss,*rest in data if p==14 and boss))
 transitions=list(dict.fromkeys(l for t,l,p,*rest in data if p==14))
 exits=list(dict.fromkeys(l for t,l,p,*rest in data if p==17))
 end=data[-1][1]==15
 print(tag,'frame',data[-1][0],'section',data[-1][1],'bosses',len(fights),'exits',len(exits),Path('run29'+tag,'events').read_text().splitlines()[-1][:20])

if __name__=='__main__':
 for tag in tags:summary(tag)
