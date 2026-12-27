emu.speedmode("maximum")


for i=1,1179 do
 local function pad(p)
 local start=i<=405 and (i-1)%100<5 or i==800 or i>850 and i%60==0 and memory.readbyte(64)~=14
 joypad.set(p,{start=p==1 and start or p==2 and i==820,select=p==1 and (i==510 or i==530 or i==550),right=i>1300 and i<1480, A=i>1400 and i%60<4,B=i>1350 and i%12<5})
 end
 for p=1,4 do pad(p) end
 if i==590 then joypad.set(1,{start=true}) end
 emu.frameadvance()
 end
local root='./'
local tag="four-score-"..os.time()
local r=memory.readbyte
local f=io.open(root..tag..".bin","wb")
local log=io.open(root..tag..".txt","w")
local seen=0
local faces={128,128,128,128}
local last=-1;local stamp=0
for i=1,76000 do
 local boss=AND(r(0x5e0),32)>0 and r(0x788) or 0
 if i%500==0 then log:write(i," ",r(64)," ",r(123)+256*r(124)," ",boss," ",r(126)*256+r(125)," ",r(1144)," ",r(1145)," ",r(1174)," ",r(1175)," ",r(120)," ",r(1234),"\n");log:flush() end
 if r(64)==14 then
 if boss>0 then seen=seen+1 end
 if seen>=1200 or r(88)>0 then break end
 local x=r(123)+256*r(124)
 if last~=x then last=x;stamp=i end
 if i%500==0 and x>=2048 then
 for j=0,7 do log:write(r(0x529+j),"/",r(0x621+j)," ") end
 log:write("pad ",r(0x7fe0)," ",r(0x7fe1)," ",r(0x4fd)," ",r(0x4fe),"\n")
 end
 local foes={}
 for k=0,7 do
 if r(0x529+k)>0 and (r(0x621+k)>0 and r(0x621+k)<240 or k==7) and r(0x539+k)==0 then table.insert(foes,k) end
 end
 if i<6500 or boss>0 then f:write(string.char(boss),memory.readbyterange(512,256)) end
 if i%2000==0 or (seen>0 and seen%35==0) or i==120 then
 local g=io.open(root..tag.."-scene"..(seen>0 and seen or i)..".gd","wb");g:write(gui.gdscreenshot());g:close() end
 for p=1,4 do
 local o=(p>2 and 0x7000 or 0)+(p-1)%2
 if r(106+o)<2 then memory.writebyte(106+o,3) end
 local key=128
 if #foes>0 then
 local score,dx,dy=10000,0,0
 for _,k in ipairs(foes)do
 local a,b=r(0x47a+k)-r(0x478+o),r(0x498+k)-r(0x496+o)
 local d=math.abs(a)+2*math.abs(b)
 if d<score then score=d;dx=a;dy=b end
 end
 local dr=dx>0 and 128 or 64
 key=math.abs(dy)>5 and (dy>0 and 32 or 16) or 0
 if math.abs(dx)>27 or faces[p]~=dr then key=OR(key,dr);faces[p]=dr end
 if i%10<5 then key=OR(key,2) end
 if i%160<3 then key=OR(key,1) end
 if i%270<65 then key=i%10<4 and 130 or 128 end
 if i%60<3 then key=OR(key,1) end
 if p>2 and i%11<5 then key=OR(key,2) end
 if i%90<3 then key=OR(key,3) end
 else
 if x>=1150 and x<1280 then key=i%300<120 and 128 or 32 end
 if x>=1280 and x<1900 then key=i%380<160 and 32 or (i%380<260 and 160 or 129) end
 if x>=1900 and x<2048 then key=i%480<80 and 64 or (i%480<200 and 32 or 161) end
 if x>=2048 and x<2304 then key=i%360<230 and 128 or 32 end
 end
 if x>=2048 and x<2288 and r(120)<128 then
 key=i%360<230 and 128 or 32
 if i%80<10 then key=OR(key,3) end
 elseif x>=1900 and x<2288 and #foes==0 then
 local py=r(0x496+o)
 key=r(126)==0 and (py<193 and 32 or 160) or (py<156 and 160 or 128)
 if i%100<6 then key=OR(key,1) end
 elseif #foes==0 and i-stamp>1700 then
 local directions={64,16,128,160,32,128,128,160}
 key=directions[math.floor(i/125)%8+1]+(i%60<4 and 1 or 0)
 elseif #foes>0 and i-stamp>2200 and boss==0 then
 key=(i%600<300 and 128 or 64)+(i%360<180 and 16 or 32)+(i%12<4 and 3 or 0)
 end
 joypad.set(p,{A=AND(key,1)>0,B=AND(key,2)>0,right=AND(key,128)>0,left=AND(key,64)>0,up=AND(key,16)>0,down=AND(key,32)>0})
 end
 end
 emu.frameadvance()
end
log:write("boss ",seen);log:close();f:close();emu.exit()
