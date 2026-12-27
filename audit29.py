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
 if k==3:c.cast(p,c.POINTER(B))[0]=False;return True
 if k==10:print("format",c.cast(p,c.POINTER(U))[0]);return True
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
def video(p,w,h,s):
 global pixels
 if p:pixels=b"".join(c.string_at(p+i*s,w*4)for i in range(h))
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
import statistics
from PIL import Image
def screen():
 return Image.frombytes("RGB",(256,len(pixels)//1024),pixels,"raw","BGRX")
def capture(name):screen().save(name+'.png')
prefix='check29-'+ed+str(num)
if len(sys.argv)>3 and sys.argv[3]=='proof':
 from report29 import rows,expected
 folder=Path("run29"+ed+str(num))
 events=list(rows(ed+str(num)))
 for section,number in expected:
  fight=[r for r in events if r[1:4]==(section,14,number)]
  if not fight:continue
  start=fight[0][0]
  best=min((r[0] for r in fight if (folder/str(r[0])).exists()),key=lambda t:abs(t-fight[len(fight)//2][0]))
  state=(folder/str(best)).read_bytes()
  assert d.retro_unserialize(state,len(state))
  assert a[0x788]==number and a[88]==section and a[64]==14
  step(360 if best==start else 40)
  capture(prefix+'-section%02d-boss%02d'%(section,number))
  print('verified',section,number,start,best)
 if events[-1][1]==15:
  state=(folder/str(events[-1][0])).read_bytes()
  assert d.retro_unserialize(state,len(state))
  for i in range(1800):
   step(1)
   if i in (250,800,1650):capture(prefix+'-end'+str(i))
  print('ending',a[88],a[64])
 quit()

if len(sys.argv)>3:
 path=Path("run29"+ed+str(num))/sys.argv[3]
 state=path.read_bytes()
 assert d.retro_unserialize(state,len(state))
 for _ in range(int(sys.argv[4]) if len(sys.argv)>4 else 3):step(1)
 capture(prefix+'-'+path.name)
 print(path,a[64],a[88],a[0x529:0x531])
 quit()
assert a[64]==14
s=c.create_string_buffer(d.retro_serialize_size())
assert d.retro_serialize(s,len(s))
offset=s.raw.index(data[0x24010:0x24030])
def readPlayers():
 assert d.retro_serialize(s,len(s))
 b=s.raw[offset+4096:offset+6144]
 return [(m[0x478+j],m[0x496+j],m[104+j])for m in (a,b)for j in range(2)][:num]
pos=readPlayers()
assert len(set(t[2]for t in pos))==num
print(prefix,'initial',pos)
mins=[999]*num
for i in range(120):
 step(1)
 pic=screen()
 if i==0:capture(prefix)
 for j,(x,y,hero) in enumerate(pos):
  pixels=list(pic.crop((x-11,y-39,x+11,y-6)).get_flattened_data())
  green=sum(g>r*1.25 and g>b*1.20 and g>60 for r,g,b in pixels)
  mins[j]=min(mins[j],green)
print('green minimum per player',mins)
assert min(mins)>5
for j in range(num):
 before=readPlayers()
 k=[0]*4;k[j]=128 if j<2 else 64
 step(12,*k);step(2)
 after=readPlayers()
 dx=[q[0]-p[0]for p,q in zip(before,after)]
 print('pad',j+1,dx)
 assert abs(dx[j])>=4 and all(abs(v)<=1 for t,v in enumerate(dx) if t!=j)
print('OK')
