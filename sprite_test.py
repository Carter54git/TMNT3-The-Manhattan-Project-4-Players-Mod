import sys,glob
core=sys.argv[3]
s=open('audit29.py').read().split('import statistics')[0].replace('fce21/fceumm_libretro.dll',glob.glob(core+'/*libretro.dll')[0].replace(chr(92),'/')).replace('if k==15:',"""if k in (9,31):c.cast(p,c.POINTER(S))[0]=b'.';return True
 if k==15:""").replace('if v[0]==',"""if b'four' in v[0] or b'4p' in v[0]:print(v[0]);v[1]=b'enabled';return True
  if v[0]==""").replace('j,513','j,int(sys.argv[4])').replace('if p:pixels','if False:pixels')
if core=='m':s=s.replace('d.retro_init()','').replace('@bind(\'audio_sample_batch','d.retro_init()\n@bind(\'audio_sample_batch')

s=s.replace('if False:pixels','if p:pixels').replace('if b\'four\'',"""if v[0] in (b'mesen_nospritelimit',b'nestopia_nospritelimit'):print('option',v[0]);v[1]=b'disabled';return True
  if b'four'""")
tag=sys.argv[5]+'-'+sys.argv[1]
s=s.replace("'r29-'","'"+sys.argv[5]+"-'")
exec(s)
from PIL import Image

assert a[64]==14

assert d.retro_serialize_size()>0
snap=c.create_string_buffer(d.retro_serialize_size())
assert d.retro_serialize(snap,len(snap))
offset=snap.raw.index(data[0x24010:0x24030])
name=core+tag
face=[128]*4
last=0;stamp=0;prev=None;res=0
seen=0
out=open(name+'.bin','wb')
for i in range(50000):
 if i%12==0:
  assert d.retro_serialize(snap,len(snap))
  b=memoryview(snap.raw)[offset+4096:offset+6144]
  if a[64]==14:
   for j in range(2):
    if b[106+j]<2:snap[offset+4096+106+j]=3
   if min(b[106:108])<2:assert d.retro_unserialize(snap,len(snap))
 l=a[88];phase=a[64];x=a[124]*256+a[123];y=a[126]*256+a[125]
 boss=a[0x788] if a[0x5e0]&32 and phase==14 else 0
 if i%2000==0:print(i,l,phase,x,boss,flush=True)
 if boss:seen+=1
 if seen>=1200 or l>0:break
 if phase==14 and (boss or any(a[0x529:0x531])):
  out.write(bytes([boss])+bytes(a[512:768]))
 if seen in (150,400,700) or i in (4000,8000):Image.frombytes('RGB',(256,len(pixels)//1024),pixels,'raw','BGRX').save(name+'-scene'+str(seen or i)+'.png')
 if (l,x//16,y//16,phase)!=prev:stamp=i;prev=(l,x//16,y//16,phase)
 if i-stamp>(95000 if boss or l in (1,10,14) else 90000):raise RuntimeError("stalled")
 if phase!=14:
  step(1,8 if phase in (3,6,17) and i%80<3 else 0);continue
 for j in range(2):
  if a[106+j]<2:a[106+j]=3;res+=1
 foes=[k for k in range(8)if a[0x529+k] and (0<a[0x621+k]<240 or a[0x529+k] in (113,114,115,116,117,118,122,124,125,205) or k==7 and a[0x529+k]<32) and not a[0x539+k]]
 pads=[]
 for j in range(num):
  m=a if j<2 else b;px=m[0x478+j%2];py=m[0x496+j%2]
  inp=128
  if foes:
   dx,dy=min(((a[0x47a+k]-px,a[0x498+k]-py) for k in foes),key=lambda p:abs(p[0])+2*abs(p[1]))
   dr=128 if dx>0 else 64
   inp=(32 if dy>0 else 16) if abs(dy)>5 else 0
   if abs(dx)>27 or face[j]!=dr:inp|=dr;face[j]=dr
   if abs(dx)<52 and i%9<5:inp|=2
   if i%160<3:inp|=1
   if i%270<65:inp=128|(2 if i%10<4 else 0)
  else:
   face[j]=128
   if l==0:
    if 1150<=x<1280:inp=128 if i%300<120 else 32
    if 1280<=x<1900:inp=32 if i%380<160 else 160 if i%380<260 else 129
    if 1900<=x<2048:inp=64 if i%480<80 else 32 if i%480<200 else 161 if i%36<5 else 160
    if 2048<=x<2304:inp=128 if i%360<230 else 32
   if l==3:inp=(32 if py<195 else 128) if x>3100 else (16 if py>133 else 128)
   if l==4 and x>=1050:inp=32 if i%420<130 else 160 if i%420<210 else 128
   elif l==4 and x>=560:inp=(64 if i%360<100 else 32 if i%360<220 else 160) if x>=640 else (64 if i%550<180 else 32 if i%550<300 else 128)
   if l==6 and a[120]==2:inp=(128 if i%250<100 else 16) if x==925 else (64 if px>180 else 16)
   if l==11 and 950<x<1152:inp=32 if i%240<80 else 160
   if l==11 and 1100<=x<1400:inp=32
   if (l==11 and x==1728) or (l==13 and a[120]>=128) or (l==12 and x in (928,1024)):inp=64 if i%500<290 else 128
  if l in (1,10,14):inp|=int((i+j*15)%70<5)|2*int((i+j*3)%11<5)
  if i%60<3 and (foes or l not in (0,4)):inp|=1
  if j>=2 and foes:inp|=2*int(i%11<5)
  if foes and i%90<3:inp|=3
  if not foes and i-stamp>1700:
   inp=[64,16,128,160,32,128,128,160][i//125%8]|int(i%60<4)
  if not boss and foes and i-stamp>9000:inp=(128 if i%600<300 else 64)|(16 if i%360<180 else 32)|(3 if i%12<4 else 0)
  elif foes and not boss and i-stamp>4000 and i%180<90:inp=3 if i%8<3 else (128 if i%360<180 else 64)
  if l==8 and x==1680:
   inp=(inp&240)|(1 if (i+j*7)%46<5 else 0)|(2 if (i+j*7)%9<4 else 0)
   if i%500<130:inp=(128 if i%1000<500 else 64)|(3 if i%12<4 else 0)
  if num==4 and ed=="us" and l==4 and x>1800 and not foes:inp=128 | int(i%40<5)
  pads.append((inp&252)|((inp&1)<<1)|((inp&2)>>1))
 step(1,*pads)
print('boss frames',seen)
assert seen>100
