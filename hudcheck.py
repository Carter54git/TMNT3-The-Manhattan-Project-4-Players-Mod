from PIL import Image
from pathlib import Path
for ed in ['ru','us']:
 def crop(im,x,y,w,h):return im.crop((x,y,x+w,y+h)).tobytes()
 ref=Image.open('check29-'+ed+'4-5000.png').convert('RGB')
 faces=[crop(ref,x,198,32,32) for x in range(8,256,64)]
 widths=[24,24 if ed=='ru' else 32,32,24]
 names=[crop(ref,40+i*64,198,w,8) for i,w in enumerate(widths)]
 files=list(Path('.').glob('check29-'+ed+'?-section*.png'))+list(Path('.').glob('check29-'+ed+'?-5000.png'))
 hits=0
 for f in files:
  im=Image.open(f).convert('RGB')
  count=0
  for y in range(192,207):
   for x in range(8,201,8):
    face=crop(im,x,y,32,32)
    if face in faces:
     i=faces.index(face)
     if crop(im,x+32,y,widths[i],8)==names[i]:count+=1
  if count!=int(f.name[10]):print(f,count)
  else:hits+=1
 print(ed,hits,len(files))
 assert hits==len(files)==28
