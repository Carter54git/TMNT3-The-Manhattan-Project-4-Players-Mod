from pathlib import Path
from py65.assembler import Assembler
from py65.devices.mpu6502 import MPU
import re,struct
asm=Assembler(MPU())
def word(a):return struct.pack('<H',a)
def make(ed):
 src=next(Path('roms',ed).glob('*.nes')).read_bytes()
 header=bytearray(src[:16]);header[4]=32
 if header[7]&8:header[10]=7;header[15]=2
 else:header[7]=8;header[10]=7;header[15]=2
 prg=bytearray(src[16:262160]*2)
 ram=bytearray(4096)
 labels={}
 def put(addr,data):
  if 0x6000<=addr<0x7000:ram[addr-0x6000:addr-0x6000+len(data)]=data
  else:
   i=(0x70000 if addr>=0xe000 else 0x74000)+addr
   prg[i:i+len(data)]=data
 def emit(addr,s):
  for line in s.strip().splitlines():
   line=line.strip()
   if not line:continue
   if line.endswith(':'):labels[line[:-1]]=addr;continue
   line=re.sub(r'@(\w+)',lambda m:'$%04x'%labels.get(m[1],addr),line)
   d=asm.assemble(line,addr)
   if line[:1]=='B' and line[:3]!='BIT' and run:
    assert -128<=int(line.split('$')[1],16)-addr-2<=127,line
   put(addr,d);addr+=len(d)
  return addr
 fields=[0x54,0x56,0x34,0x68,0x6a,0x6c,0x6e,0x70,0x72,0x74,0x76,0x400,0x410,0x41e,0x42e,0x43c,0x44c,0x45a,0x478,0x488,0x496,0x4a6,0x4b4,0x4c4]+list(range(0x4d3,0x529,2))
 for run in range(2):
  emit(0xf7e7,'JSR $fea0')
  emit(0xfea0,'''JSR $f622
  LDA #$80
  STA $a001
  LDA #$46
  STA $8000
  LDA #$00
  STA $8001
  LDA #$47
  STA $8000
  LDA #$12
  STA $8001
  LDX #$00
  copy:
  '''+'\n'.join('LDA $%04x,X\nSTA $%04x,X'%(0xa000+i,0x6000+i) for i in range(0,4096,256))+'''
  INX
  BNE @copy
  STX $7057
  STX $7055
  STX $7ff0
  STX $7ff1
  STX $7fec
  STX $7feb
  STX $7ff7
  STX $7fd4
  STX $7ff4
  LDA #$20
  STA $8001
  RTS''')
  put(0x807a,[4])
  # The fourth menu item used the original title credit slot. Queue both.
  prg[0x580c3:0x580c8]=bytes.fromhex("20c06feaea")
  prg[0x581c8:0x581ca]=word(0x6fda)
  put(0x6fda,src[16+0x181a8:16+0x181b8])
  emit(0x6fc0,"LDA #$25\nJSR $8596\nLDA #$09\nJMP $8596")
  # A fresh hit during an airborne attack must not inherit its subphase.
  assert run or prg[0x4ee24:0x4ee27]==bytes.fromhex("4cd9a4")
  prg[0x4ee24:0x4ee27]=bytes.fromhex("4c806f")
  assert run or prg[0x4ed1a:0x4ed1d]==bytes.fromhex("4cd9a4")
  prg[0x4ed1a:0x4ed1d]=bytes.fromhex("4c806f")
  assert run or prg[0x4c5f1:0x4c5f4]==bytes.fromhex("bd0705")
  prg[0x4c5f1:0x4c5f4]=bytes.fromhex("20a06f")
  emit(0x6fa0,"LDA $0507,X\nCMP #$02\nBCC @phaseOK\nLDA #$00\nSTA $0507,X\nphaseOK:\nRTS")
  # Jump directly to the release routine, never fall through the height LUT.
  assert run or prg[0x49826:0x49828]==bytes.fromhex("f009")
  prg[0x49827]=0x8f
  # The last phase of Leo's attack needs gravity to enter its landing path.
  assert run or prg[0x4f995:0x4f998]==bytes.fromhex("bde304")
  prg[0x4f995:0x4f998]=bytes.fromhex("4c006d")
  emit(0x6d00,"LDA $0509,X\nORA $04e1,X\nBNE @fall\nLDA $04b4,X\nCMP $04c4,X\nBNE @fall\nJMP $d9bb\nfall:\nLDA $04e3,X\nJMP $d998")
  # Foot soldier walking outside the signed entrance corridor.
  assert run or prg[0x456eb:0x456ee]==bytes.fromhex('2002cb')
  prg[0x456eb:0x456ee]=bytes.fromhex('20406d')
  # The two respawn selectors only know about their own pair.
  # Preserve the selected hero in multiplayer, including during pair swaps.
  for bank in (0,0x40000):
   for pos in (0xe2ba,0xe393):
    off=bank+pos
    assert run or prg[off:off+4]==bytes.fromhex('9568b574')
    prg[off:off+4]=bytes.fromhex('20806dea')
  # State $0a has only three vectors at $a5a3. A stale subphase 3
  # would dispatch through the following instruction bytes ($07bd).
  # Mirror the original dispatch exactly to preserve normal frame timing.
  # Extra subphases take the existing landing / KO path.
  assert run or prg[0x4c4f3:0x4c4f5]==word(0xa59d)
  assert prg[0x4c59d:0x4c5a9]==bytes.fromhex('bd070520838265ac84ac4aa8')
  put(0x6da0,prg[0x4c59d:0x4c5a9]+word(0xa84a)*8)
  prg[0x4c4f3:0x4c4f5]=word(0x6da0)
  # Release an orphaned hold after the last enemy has despawned.
  assert run or prg[0x4c563:0x4c565]==word(0xa723)
  prg[0x4c563:0x4c565]=word(0x6dc0)
  emit(0x6dc0,'''
  LDA $04eb,X
  CMP #$06
  BNE @continueHold
  LDY #$07
  checkHolder:
  LDA $0529,Y
  BNE @continueHold
  DEY
  BPL @checkHolder
  LDA #$80
  STA $04eb,X
  LDA #$00
  STA $050d,X
  continueHold:
  JMP $a723''')
  emit(0x6d80,'''
  PHA
  LDA $7ff0
  CMP #$02
  PLA
  BCS @retainSlot
  STA $68,X
  retainSlot:
  LDA $74,X
  RTS''')
  emit(0x6d40,'''
  LDA $0539,X
  BEQ @walk
  BMI @left
  LDA $047a,X
  CMP #$40
  BCC @walk
  LDA #$d0
  BNE @returnFoot
  left:
  LDA $047a,X
  CMP #$c0
  BCS @walk
  LDA #$10
  returnFoot:
  STA $047a,X
  STA $048a,X
  LDA #$00
  STA $0539,X
  STA $0569,X
  LDA $0402,X
  AND #$7f
  STA $0402,X
  walk:
  JMP $cb02''')

  emit(0x6f80,"LDA #$00\nSTA $0507,X\nJMP $a4d9")
  assert run or prg[0x4983d:0x4983f]==bytes.fromhex("b0f6")
  prg[0x4983d:0x4983f]=bytes.fromhex("eaea")

  prg[0x4d23b:0x4d23f]=bytes.fromhex("20406fea")
  emit(0x6f40,"LDA $54,X\nAND #$cf\nBNE @escape\nLDA $23\nAND #$03\nEOR #$00\nBEQ @push\nLDA #$00\nRTS\npush:\nLDA #$01\nescape:\nRTS")
  emit(0x8082,'LDA $6e00,Y')
  prg[0x580d9:0x580dc]=bytes.fromhex('b9006e')
  put(0x6e00,[156,172,188,204])
  for j in range(4):
   ptr=0x6e10+32*j
   name=('9896a19e9a'+('90' if j else '')) if ed=='ru' else ('a3a4a1a39b94'+('a2' if j else ''))
   put(ptr,word(0x228c+64*j)+bytes([129+j,0])+bytes.fromhex(name)+bytes([255]))
   prg[0x5817e+j*2:0x58180+j*2]=word(ptr)
  emit(0x8098,'JMP @choose')
  emit(0xf941,'BNE $f92a')
  emit(0xf940,'JMP @more')
  emit(0xfac0,'JSR @update')
  emit(0xf84d,'JSR @restore')

  put(0x6ea0,src[16+0x18b03:16+0x18b13])
  put(0x6f00,[i*6//64 for i in range(64)])
  put(0x6eb0,[0,8,16,24])
  put(0x6eb4,[0,128,0])
  put(0x6eb8,[34,44,47])
  emit(0xfad5,'JSR @hud')
  # In 4P keep the native depth list instead of alternating X bands.
  # The second pass already draws every actor not marked by pass one.
  assert run or prg[0x7d34f:0x7d352]==bytes.fromhex('a5236a')
  emit(0x934f,'JMP $6ec0')
  emit(0x6ec0,'''
  LDA $7ff0
  CMP #$03
  BNE @normalBands
  LDA $40
  CMP #$0e
  BNE @normalBands
  LDA #$ff
  JMP $9356
  normalBands:
  LDA $23
  ROR A
  JMP $9352''')
  # Four players: place P1/P2 before ordinary enemies. The first
  # pass marks emitted actors, so the second pass never duplicates them.
  assert run or prg[0x7d37e:0x7d386]==bytes.fromhex('850a2940c51ad02e')
  emit(0x937e,'JSR $6ee0')
  put(0x9381,[234,234,234])
  emit(0x6ee0,'''
  STA $0a
  LDA $1a
  CMP #$ff
  BNE @bands
  CPY #$02
  BCS @lateObject
  CMP #$ff
  RTS
  lateObject:
  LDA #$01
  RTS
  bands:
  LDA $0a
  AND #$40
  CMP $1a
  RTS''')
  emit(0x930f,'JSR @extraSprites')
  put(0x9312,[234])
  emit(0xf853,'JSR @exit')
  emit(0xf856,'JSR @sprites')
  end=emit(0x6000,'''
  exit:
  LDA $40
  CMP #$0f
  BNE @ordinary
  LDA $41
  CMP #$02
  BNE @ordinary
  LDX #$01
  nextHero:
  LDA $6a,X
  AND #$3f
  BEQ @keepHero
  LDA $0505,X
  BEQ @keepHero
  CMP #$03
  BCS @keepHero
  LDA #$00
  STA $0505,X
  STA $0507,X
  STA $04ff,X
  STA $04e9,X
  STA $04eb,X
  STA $04e1,X
  STA $04e3,X
  STA $0509,X
  STA $050b,X
  LDA $04c4,X
  STA $04b4,X
  keepHero:
  DEX
  BPL @nextHero
  ordinary:
  JMP $8000

  target:
  PHA
  LDA $7ff0
  CMP #$02
  BCC @keep
  LDA $40
  CMP #$0e
  BNE @keep
  LDA $0529,X
  CMP #$05
  BCC @keep
  CMP #$70
  BCS @keep
  LDA #$ff
  STA $7fd0
  LDA #$00
  STA $7fd3
  LDY $7ff0
  nearest:

  CPY #$04
  BCC @primary
  LDA $7068,Y
  BMI @ignore
  LDA $7476,Y
  JSR @distX
  LDA $7494,Y
  JMP @compare
  primary:
  LDA $006a,Y
  BMI @ignore
  LDA $0478,Y
  JSR @distX
  LDA $0496,Y
  compare:
  SEC
  SBC $0498,X
  BCS @positive
  EOR #$ff
  positive:
  ASL A
  BCS @ignore
  ADC $7fd2
  BCS @ignore
  CMP $7fd0
  BCS @ignore
  STA $7fd0
  STY $7fd3
  ignore:
  DEY
  BPL @nearest
  LDY $7fd3
  CPY #$04
  BCC @keep
  STY $7fd4
  JSR @aim
  keep:
  PLA
  JMP $849c
  distX:
  SEC
  SBC $047a,X
  BCS @abs
  EOR #$ff
  abs:
  STA $7fd2
  RTS
  reset:
  LDA $7fd4
  BEQ @skipReset
  LDA #$00
  STA $7fd4
  JSR @unAim
  skipReset:
  JMP $dcd1
  aim:
  '''+'\n'.join('LDA $%04x\nSTA $%04x'%(a,0x7fa0+j) for j,a in enumerate([0x478,0x479,0x488,0x489,0x496,0x497,0x4a6,0x4a7,0x4f5,0x4f6]))+'\n'+'\n'.join('LDA $%04x,Y\nSTA $%04x\nSTA $%04x'%(a+0x6ffe,a,a+1) for a in [0x478,0x488,0x496,0x4a6,0x4f5])+'''
  RTS
  unAim:
  '''+'\n'.join('LDA $%04x\nSTA $%04x'%(0x7fa0+j,a) for j,a in enumerate([0x478,0x479,0x488,0x489,0x496,0x497,0x4a6,0x4a7,0x4f5,0x4f6]))+'''
  RTS
  hud:
  LDA $7ff0
  CMP #$02
  BCC @defaultHUD
  LDA $40
  CMP #$0e
  BNE @defaultHUD
  LDA $26
  CMP #$38
  BCS @defaultHUD
  JSR @row
  LDA #$2c
  RTS
  defaultHUD:
  JMP $85a3
  RTS
  row:
  INC $7feb
  LDA $7feb
  AND #$0f
  STA $10
  LSR A
  LSR A
  STA $11
  AND #$01
  TAY
  LDA $11
  CMP #$02
  BCS @other
  LDA $0068,Y
  STA $12
  LDA $006a,Y
  STA $13
  LDA $04f1,Y
  STA $14
  JMP @base
  other:
  LDA $7068,Y
  STA $12
  LDA $706a,Y
  STA $13
  LDA $74f1,Y
  STA $14
  base:
  LDY $94
  CPY #$03
  BCC @okRow
  RTS
  okRow:
  LDX $26
  LDA #$01
  STA $0300,X
  LDA $6eb8,Y
  STA $0302,X
  LDA $10
  AND #$03
  STA $15
  ASL A
  ASL A
  ASL A
  ASL A
  ASL A
  ORA $6eb4,Y
  LDY $11
  ORA $6eb0,Y
  STA $16
  LDY #$03
  LDA $7069
  AND #$03
  BEQ @gap
  CMP #$03
  BEQ @gap
  LDY #$00
  scanHero:
  LDA $0068,Y
  CPY #$02
  BCC @isShort
  LDA $7068
  isShort:
  AND #$03
  BEQ @gap
  CMP #$03
  BEQ @gap
  INY
  CPY #$03
  BCC @scanHero
  gap:
  CPY $11
  BCC @positioned
  INC $16
  positioned:
  LDA $16
  STA $0301,X
  TYA
  LDY #$08
  CMP $11
  BNE @narrow
  DEY
    narrow:
  LDA #$00
  clear:
  STA $0303,X
  INX
  DEY
  BNE @clear
  LDA #$ff
  STA $0303,X
  INX
  INX
  INX
  INX
  TXA
  LDX $26
  STA $26
  LDA $7ff0
  CMP $11
  BCS @faceDraw
  RTS
  faceDraw:
  LDA $12
  AND #$03
  ASL A
  ASL A
  ASL A
  ASL A
  ORA #$40
  ORA $15
  STA $0303,X
  CLC
  ADC #$04
  STA $0304,X
  ADC #$04
  STA $0305,X
  ADC #$04
  STA $0306,X
  LDA $15
  BEQ @heroName
  CMP #$03
  BEQ @lives
  CMP #$01
  BEQ @rowDone
  LDA $14
  BMI @rowDone
  LSR A
  TAY
  LDA $6f00,Y
  TAY
  barLoop:
  CPY #$01
  BCC @halfBar
  LDA #$0f
  STA $0307,X
  INX
  DEY
  DEY
  BPL @barLoop
  RTS
  halfBar:
  LDA #$1e
  STA $0307,X
  RTS
  lives:
  LDA #$a0
  STA $0307,X
  LDA #$b0
  STA $0308,X
  LDA $13
  AND #$0f
  ORA #$80
  STA $0309,X
  RTS
  heroName:
  LDA $12
  AND #$03
  ASL A
  ASL A
  TAY
  LDA $6ea0,Y
  STA $0307,X
  LDA $6ea1,Y
  STA $0308,X
  LDA $6ea2,Y
  STA $0309,X
  LDA $6ea3,Y
  CMP #$35
  BEQ @rowDone
  STA $030a,X
  rowDone:
  RTS
  choose:
  LDA $29
  STA $7ff0
  LDA #$00
  STA $7ff1
  LDA $29
  BEQ @one
  LDA #$01
  STA $29
  one:
  LDA #$70
  STA $4a
  JMP $809c
  more:
  DEY
  BEQ @extra
  JMP $f92a
  extra:
  LDA $7ff0
  CMP #$02
  BCC @done
  LDY #$08
  read:
  LDA $4016
  LSR A
  ROL $7fe0
  LDA $4017
  LSR A
  ROL $7fe1
  DEY
  BNE @read
  LDY #$08
  readThird:
  LDA $4016
  LSR A
  ROL $7fe2
  LDA $4017
  LSR A
  ROL $7fe3
  DEY
  BNE @readThird
  LDA $7fe2
  AND #$f0
  CMP #$10
  BNE @absent
  LDA $7fe3
  AND #$f0
  CMP #$20
  BEQ @valid
  absent:
  LDA #$00
  STA $7fe0
  STA $7fe1
  valid:
  CPX #$02
  BNE @done
  save:
  LDA $7ff0
  CMP #$02
  BNE @accept
  CPY #$01
  BEQ @done
  accept:
  LDA $7fe0,Y
  EOR $7056,Y
  AND $7fe0,Y
  STA $7054,Y
  LDA $7fe0,Y
  STA $7056,Y
  INY
  CPY #$02
  BNE @save
  done:
  RTS
  update:
  LDA $40
  CMP #$0e
  BEQ @possible
  JMP $8547
  possible:
  LDA $7ff0
  CMP #$02
  BCS @multi
  JMP $8547
  multi:
  LDA $7ff1
  BEQ @init
  LDA $58
  CMP $7ff2
  BEQ @active
  init:
  JSR @clone
  active:
  LDA $78
  PHA
  ORA #$80
  STA $78
  JSR @swap
  LDA $28
  PHA
  LDA $7ff0
  SEC
  SBC #$02
  STA $28
  JSR $86b1
  LDA $28
  BEQ @single
  JSR $cc55
  JMP @pop
  single:
  LDA #$80
  STA $6b
  STA $0401
  LDA #$00
  STA $041f
  STA $042f
  JSR $cc69
  pop:
  JSR $871c
  LDA $7ff0
  CMP #$02
  BNE @hit
  LDA #$80
  STA $04ee
  STA $04f4
  hit:
  JSR $8626
  PLA
  STA $28
  JSR @swap
  PLA
  STA $78
  JSR $8547
  LDX #$01
  scroll:
  LDA $7478,X
  SEC
  SBC $79
  CMP #$10
  BCS @inside
  LDA #$10
  inside:
  STA $7478,X
  LDA $7496,X
  SEC
  SBC $7a
  STA $7496,X
  DEX
  BPL @scroll
  RTS
  normal:
  JMP $8547
  clone:
  LDA #$01
  STA $7ff1
  LDA $58
  STA $7ff2
  LDX #$01
  cloneLoop:
  '''+'\n'.join('LDA $%04x,X\nSTA $%04x,X'%(i,i+0x7000) for i in fields[2:])+'''
  DEX
  BMI @heroes
  JMP @cloneLoop
  heroes:
  LDX #$00
  LDY #$00
  find:
  CPX $68
  BEQ @next
  CPX $69
  BEQ @next
  TXA
  STA $7068,Y
  INY
  next:
  INX
  CPX #$04
  BCC @find
  LDX #$01
  spread:
  LDA $0478,X
  CLC
  ADC #$48
  STA $7478,X
  STA $7488,X
  STA $74f5,X
  LDA $58
  BNE @sameDepth
  LDA $7ff0
  CMP #$03
  BNE @sameDepth
  TXA
  BEQ @frontLeft
  LDA #$0a
  frontLeft:
  CLC
  ADC #$b4
  STA $0496,X
  STA $04a6,X
  SBC #$2f
  STA $7496,X
  STA $74a6,X
  sameDepth:
  DEX
  BPL @spread
  RTS
  swap:
  '''+'\n'.join('LDA $%04x\nLDX $%04x\nSTA $%04x\nSTX $%04x'%(i,i+0x7000,i+0x7000,i) for a in fields for i in (a,a+1))+'''
  RTS
  sprites:
  LDA $40
  CMP #$0e
  BNE @vanilla
  LDA $7ff1
  BEQ @vanilla
  LDA $7ff0
  CMP #$02
  BCC @vanilla
  LDA $2b
  BNE @vanilla
  LDX #$0d
  scan:
  LDA $0420,X
  ORA $0430,X
  BNE @busy
  DEX
  BPL @scan
  LDA $36
  STA $7ff5
  LDA $37
  STA $7ff6
  LDA $7034
  STA $36
  LDA $7035
  STA $37
  LDA #$80
  STA $7ff7
  busy:
  LDA #$01
  STA $7fec
  vanilla:
  JMP $9300
  extraSprites:
  LDA $7fec
  BEQ @returnDraw
  LDA #$00
  STA $7fec
  STA $7fed
  JSR @oneDraw
  LDA $7ff0
  CMP #$03
  BNE @returnDraw
  INC $7fed
  JSR @oneDraw
  returnDraw:
  LDA #$03
  STA $19
  RTS
  oneDraw:
  LDY $7fed
  LDA $7400,Y
  BMI @doneDraw
  STA $1d
  LDA $741e,Y
  BEQ @doneDraw
  STA $7fee
  LDA $7478,Y
  STA $0a
  LDA $7496,Y
  STA $09
  LDA $74b4,Y
  SEC
  SBC $078d
  STA $1e
  LDA $743c,Y
  STA $08
  LDA $745a,Y
  STA $1f
  LDA $7ff7
  BNE @pose
  LDA $7034,Y
  CMP $0034,Y
  BEQ @pose
  LDA $041e,Y
  BEQ @doneDraw
  STA $7fee
  pose:
  LDA $1b
  STA $7fef
  LDA $7fee
  DEY
  BNE @first
  JSR $94b2
  JMP @remap
  first:
  JSR $95b9
  remap:
  LDA $7ff7
  BEQ @doneDraw
  LDX $7fef
  tile:
  CPX $1b
  BCS @doneDraw
  LDA $0201,X
  ORA #$80
  STA $0201,X
  INX
  INX
  INX
  INX
  JMP @tile
  doneDraw:
  RTS
  restore:
  LDA $7ff7
  BEQ @skip
  LDA $7ff5
  STA $36
  LDA $7ff6
  STA $37
  LDA #$00
  STA $7ff7
  skip:
  JMP $f8e8

  ''')
  for off,label in [(0x43a35,'target'),(0x43a4b,'reset')]:
   prg[off:off+3]=bytes([32])+word(labels[label])
  print(hex(end))
  assert end<0x6d00,hex(end)
 prg[0x24000:0x25000]=ram
 Path('r29-'+ed+'.nes').write_bytes(header+prg+src[262160:])
for ed in ['us','ru']:make(ed)
