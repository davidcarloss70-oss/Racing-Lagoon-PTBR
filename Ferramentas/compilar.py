from pathlib import Path
import struct,hashlib,shutil,json
r=Path(__file__).resolve().parents[1]
src=r/'ROM/Racing Lagoon (English v1.1).bin'
if hashlib.file_digest(src.open('rb'),'sha256').hexdigest()!='a1e5c2bc12a9aec67164be8713d00fc8d3eccc40ddfe34cd9c97925f29acc989':
 raise ValueError('Base inglesa v1.1 diferente')
import unicodedata
from roteiro import roteiro,ACENTOS as acentos
def gravar(f,base,index,mat):
 value=0
 for row in mat:
  for pixel in row:value=value*4+pixel
 for j,c in enumerate(value.to_bytes(30,'big')):
  n,i=divmod((128+index)*30+j,2048)
  sector=base+n
  if sector not in changes:
   f.seek(sector*2352);changes[sector]=bytearray(f.read(2352))
  changes[sector][24+i]=c
def fonte(f,base):
 for index,ch in enumerate(acentos):
  if ch in 'ºª':
   # Ordinais: desenho próprio, pequeno e alto.
   mat=[[0]*10 for _ in range(12)]
   for y,row in enumerate([' XX','X  X','X  X',' XX'] if ch=='º' else [' XX','   X',' XXX','X  X',' XXX']):
    for x,c in enumerate(row):
     if c=='X':mat[y+1][x]=1
   gravar(f,base,index,mat)
   continue
  letra,sinal=unicodedata.normalize('NFD',ch)
  k=ord(letra)-(61 if letra.islower() else 55)
  f.seek(base*2352+24+k*30)
  bits=int.from_bytes(f.read(30),'big')
  mat=[[(bits>>(238-2*(y*10+x)))&3 for x in range(10)] for y in range(12)]
  if letra=='i':mat[:4]=[[0]*10 for _ in range(4)]
  if ch in 'çÇ':
   mat[10][4]=1;mat[11][2:5]=[1,1,1]
  else:
   shapes={769:['    XX','   XX '],768:[' XX','  XX'],770:['   XX','  X  X'],771:['  XX  X',' X  XX']}
   for y,row in enumerate(shapes[ord(sinal)]):
    for x,c in enumerate(row):
     if c=='X':mat[y+(2 if letra.islower() else 0)][x]=1
  gravar(f,base,index,mat)
def cod(v,sistema):
 out=bytearray(b'\xe9\x01')
 for c in v:
  if c.isascii() and c.isalpha():out.append(ord(c)-(61 if c.islower() else 55))
  elif c==chr(39):out.extend(bytes([210,28]))
  elif c in acentos:out.append(128+acentos.index(c))
  elif c=='!':out.extend(bytes([209,34]))
  elif c==',':out.extend(bytes([216,45]))
  elif c.isdigit():out.append(int(c))
  else:out.extend({' ':b'\xe9\x04','|':b'\xdf\xe9\x01','?':b'\xd1\x2c','.':b'\xd2\x36'}[c])
 if sistema and v.endswith('?'):out.extend(bytes.fromhex('dfe9141c2c30dfe914178532'))
 return out
F={};B={};T={}
for i in range(256):
 j=(i<<1)^(0x11d if i&128 else 0)
 F[i]=j;B[i^j]=i
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 T[i]=x
def ecc(data,m,n,mult,inc):
 out=bytearray(2*m)
 for k in range(m):
  i=(k>>1)*mult+(k&1)
  a=b=0
  for _ in range(n):
   x=data[i];i=(i+inc)%(m*n)
   a=F[a^x];b^=x
  a=B[F[a]^b]
  out[k]=a;out[k+m]=a^b
 return out
def fix(s):
 assert s[15]==2 and not s[18]&32 and s[16:20]==s[20:24]
 v=0
 for x in s[16:2072]:v=(v>>8)^T[(v^x)&255]
 struct.pack_into('<I',s,2072,v)
 head=s[12:16];s[12:16]=bytes(4)
 s[2076:2248]=ecc(s[12:],86,24,2,86)
 s[2248:]=ecc(s[12:],52,43,86,88)
 s[12:16]=head
 return s



dest=r/'Edicoes/Racing-Lagoon-PTBR.bin'
dest.parent.mkdir(exist_ok=True)
tmp=dest.with_suffix('.tmp')
shutil.copyfile(src,tmp)
changes={}
with tmp.open('r+b') as f:
 for base in [11954,40848,48277]:fonte(f,base)
 # Rótulos ASCII das categorias e pistas.
 labels=json.loads((r/'Textos/categorias.json').read_text('utf8'))
 for key,text in labels.items():
  at=int(key,16)
  sector=46839+at//2048
  if sector not in changes:
   f.seek(sector*2352);changes[sector]=bytearray(f.read(2352))
  block=changes[sector]
  i=24+at%2048
  j=block.index(0,i)
  value=text.encode('ascii')
  if len(value)>j-i:raise ValueError(text)
  block[i:j]=value.ljust(j-i,bytes(1))
 for name,lba in [('sistema',46839)]:
  rows=json.loads((r/'Textos'/(name+'.json')).read_text('utf8'))
  for key,v in rows.items():
   pos=int(key,16)
   raw=cod(v,name=='sistema')
   if name=='eventos':
    raw=raw[2:].replace(b'\xe9\x04',b'a').replace(b'\xdf\xe9\x01',b'\xdf')
   f.seek((lba+pos//2048)*2352)
   original=b''.join(f.read(2352)[24:2072] for _ in range(2))[pos%2048:]
   limit=original.index(254)
   if original.startswith(bytes([226,227,223])):raw=original[:3]+raw
   if len(raw)>limit:raise ValueError((key,v))
   if key=='e26ba':raw.extend(original[limit-2:limit])
   gap=limit-len(raw)
   if gap<0:raise ValueError(key)
   if name=='sistema':
    # Avancos horizontais invisiveis e quebra final para comprimentos impares.
    raw+=bytes([233,1])*(gap//2)+bytes([223])*(gap%2)
   else:raw=raw.ljust(limit,b'a')
   for j,c in enumerate(raw+b'\xfe'):
    sector,i=divmod(pos+j,2048)
    sector+=lba
    if sector not in changes:
     f.seek(sector*2352)
     changes[sector]=bytearray(f.read(2352))
    block=changes[sector]
    if block[24+i]==254 and c!=254:raise ValueError((key,v))
    block[24+i]=c
  print(name,len(rows))
 # Textos curtos de menu que ficam no EVENT.BIN, fora das cenas.
 avulsos=json.loads((r/'Textos/avulsos.json').read_text('utf8'))
 for key,(size,text) in avulsos.items():
  pos=int(key,16)
  raw=cod(text,False)[2:].replace(bytes([233,4]),b'a').replace(bytes([223,233,1]),bytes([223]))
  if len(raw)>size:raise ValueError((key,text))
  for j,c in enumerate(raw.ljust(size,b'a')):
   num,i=divmod(pos+j,2048)
   sector=48277+num
   if sector not in changes:
    f.seek(sector*2352)
    changes[sector]=bytearray(f.read(2352))
   if changes[sector][24+i] in (254,255,233,235,234):raise ValueError(key)
   changes[sector][24+i]=c
 # Roteiro completo, cena por cena (Textos/roteiro.json).
 avisos=roteiro(f,r,changes)
 (r/'Edicoes/avisos-leiaute.txt').write_text('\n'.join(map(str,avisos)),'utf-8')
 from menus import menus
 menus(f,r,changes)
 from resultado import resultado
 resultado(f,r,changes)
 from video import video
 video(f,r,changes)
 for sector,block in changes.items():
  f.seek(sector*2352)
  f.write(fix(block))
 for sector,block in changes.items():
  f.seek(sector*2352)
  if f.read(2352)!=fix(block[:]):raise ValueError(sector)
tmp.replace(dest)
dest.with_suffix('.cue').write_text(src.with_suffix('.cue').read_text().replace(src.name,dest.name),'ascii')
print('Setores conferidos',len(changes))

# PPF3 incremental, destinado apenas à base inglesa verificada acima.
patch=r/'Patches/Racing-Lagoon-PTBR.ppf'
patch.parent.mkdir(exist_ok=True)
ppf=bytearray(b'PPF30\x02'+b'Racing Lagoon PTBR - requer English v1.1'.ljust(50)+bytes(4))
with src.open('rb') as orig:
 for sector,block in sorted(changes.items()):
  orig.seek(sector*2352)
  before=orig.read(2352)
  i=0
  while i<len(block):
   if before[i]==block[i]:
    i+=1
    continue
   j=i+1
   while j<len(block) and j-i<255 and before[j]!=block[j]:j+=1
   ppf.extend(struct.pack('<QB',sector*2352+i,j-i)+block[i:j])
   i=j
h=hashlib.sha256()
with src.open('rb') as orig:
 i=60
 while i<len(ppf):
  pos,n=struct.unpack_from('<QB',ppf,i);i+=9
  while orig.tell()<pos:h.update(orig.read(min(1048576,pos-orig.tell())))
  h.update(ppf[i:i+n]);orig.seek(n,1);i+=n
 while chunk:=orig.read(1048576):h.update(chunk)
with dest.open('rb') as img:
 if h.digest()!=hashlib.file_digest(img,'sha256').digest():raise ValueError('Patch divergente')
patch.write_bytes(ppf)
print('PPF verificado',h.hexdigest())
