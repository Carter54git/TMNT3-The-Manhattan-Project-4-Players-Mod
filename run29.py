import ctypes as c,sys,time,os
from pathlib import Path
C=c.CFUNCTYPE
U=c.c_uint;P=c.c_void_p;S=c.c_char_p;B=c.c_bool
d=c.CDLL(str(Path('fce21/fceumm_libretro.dll').resolve()))
cb=[]
def bind(k,r,*args):
 def dec(fn):
  obj=C(r,*args)(fn);cb.append(obj);getattr(d,'retro_set_'+k)(obj);return fn
 return dec
@bind('environment',B,U,P)
def env(k,p):
 if k==47:c.cast(p,c.POINTER(U))[0]=0;return True
 if k==3:c.cast(p,c.POINTER(B))[0]=False;return True
 if k==10:return True
 if k==15:
  v=c.cast(p,c.POINTER(S))
  if v[0]==b'fceumm_nospritelimit':v[1]=b'enabled';return True
 if k==36:print("map")
 if k==35:
  v=c.cast(p,c.POINTER(P))
  for j in range(0,8,2):
   if not v[j]:break
   a=c.cast(v[j],c.POINTER(P))
   if j==0:print([(c.cast(a[i*2],S).value,a[i*2+1])for i in range(v[j+1])])
  return True
 return False
@bind('audio_sample_batch',c.c_size_t,P,c.c_size_t)
def aud(p,n):return n
@bind('audio_sample',None,c.c_short,c.c_short)
def sample(a,b):pass
@bind('video_refresh',None,P,U,U,c.c_size_t)
def video(p,w,h,s):pass
@bind('input_poll',None)
def poll():pass
keys=[0]*4
bits=[1,0,4,8,16,32,64,128,2,0,0,0,0,0,0,0]
@bind('input_state',c.c_int16,U,U,U,U)
def inp(j,dev,idx,k):return int(j<len(keys) and k<16 and bool(keys[j]&bits[k]))
class Info(c.Structure):_fields_=[('path',S),('data',S),('size',c.c_size_t),('meta',S)]
ed=sys.argv[1];num=int(sys.argv[2])
d.retro_init()
file='r29-'+ed+'.nes'
data=Path(file).read_bytes()
assert d.retro_load_game(c.byref(Info(file.encode(),data,len(data),None)))
for j in range(4):d.retro_set_controller_port_device(j,513)
d.retro_get_memory_data.restype=P
a=(c.c_ubyte*2048).from_address(d.retro_get_memory_data(2))
def step(t,*ks):
 global keys
 keys=ks
 for _ in range(t):d.retro_run()
for i in range(5):step(5,8);step(95)
for i in range(1,num):step(4,4);step(15)
print('title',a[41])
step(4,8);step(200);step(40);step(5,8);step(10);step(5,0,8);step(100)
for i in range(700):
 if a[64]==14:break
 step(1,8 if a[64] in (3,6) and i%60<4 else 0)
step(100)
root=Path('run29'+ed+str(num))
root.mkdir(exist_ok=True)
log=open(root/'events','a',buffering=1)
d.retro_serialize_size.restype=c.c_size_t
size=d.retro_serialize_size()
snap=c.create_string_buffer(size)
def save(i):
 if d.retro_serialize(snap,size):(root/str(i)).write_bytes(snap.raw)
face=[128]*4
last=None;stamp=0;prev=None;res=0
start=max([int(f.name)for f in root.iterdir()if f.name.isdigit()] or [0])
if start:
 assert d.retro_unserialize((root/str(start)).read_bytes(),size)
 print("resume",start,file=log)
assert d.retro_serialize(snap,size)
offset=snap.raw.index(data[0x24010:0x24030])
def secondary():
 assert d.retro_serialize(snap,size)
 return bytearray(snap.raw)
roster=None; checks=0
for i in range(start,1100000):
 if i%12==0 or i==start:
  copy=secondary()
  b=memoryview(copy)[offset+4096:offset+6144]
  if a[64]==14:
   if copy[offset+0x1ff1] and copy[offset+0x1ff2]==a[88]:
    heroes=tuple(a[104:106])+tuple(b[104:102+num])
    if roster is None:roster=heroes
    assert len(set(heroes))==num and heroes==roster and max(heroes)<4,(i,heroes,roster)
    checks+=1
   changed=False
   for j in range(num-2):
    if b[106+j]<2:b[106+j]=3;res+=1;changed=True
   if changed:assert d.retro_unserialize(bytes(copy),size)

 l=a[88];phase=a[64];x=a[124]*256+a[123];y=a[126]*256+a[125]
 boss=a[0x788] if a[0x5e0]&32 and phase==14 else 0
 code=(l,phase,boss)
 if code!=last or i%1000==0:
  print(i,*code,x,y,a[120],a[0x628],a[0x76f],a[0x6a:0x6c],a[0x478:0x47a],a[0x496:0x498],res,list(b[106:108]),list(b[0x478:0x47a]),list(b[0x4f1:0x4f3]),file=log)
  if code!=last or i%5000==0:save(i)
  last=code
 if l==15:break
 if i%3000==0 and phase==14:
  pc=int.from_bytes(copy[29:31],'little')
  if pc==0x07e5:raise RuntimeError(('invalid CPU dispatch',i,l,boss))
 if (l,x//16,y//16,phase)!=prev:stamp=i;prev=(l,x//16,y//16,phase)
 if i-stamp>(95000 if boss or l in (1,10,14) else 90000):print("stalled",file=log);save(i);break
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
  if num==4 and ed=="ru" and l==12 and x<440 and not foes:inp=128 | (1 if i%45<4 else 0)
  pads.append((inp&252)|((inp&1)<<1)|((inp&2)>>1))
 step(1,*pads)















print('roster',roster,'checks',checks,'refills',res,file=log)

