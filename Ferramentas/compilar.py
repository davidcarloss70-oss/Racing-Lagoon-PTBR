from pathlib import Path
import struct,hashlib,shutil,json
r=Path(__file__).resolve().parents[1]
src=r/'ROM/Racing Lagoon (English v1.1).bin'
if hashlib.file_digest(src.open('rb'),'sha256').hexdigest()!='a1e5c2bc12a9aec67164be8713d00fc8d3eccc40ddfe34cd9c97925f29acc989':
 raise ValueError('Base inglesa v1.1 diferente')
def cod(v):
 out=bytearray(b'\xe9\x01')
 for c in v:
  if c.isascii() and c.isalpha():out.append(ord(c)-(61 if c.islower() else 55))
  elif c.isdigit():out.append(int(c))
  else:out.extend({' ':b'\xe9\x04','|':b'\xdf\xe9\x01','?':b'\xd1\x2c','.':b'\xd2\x36'}[c])
 if v.endswith('?'):out.extend(bytes.fromhex('dfe9141c2c30dfe914172432'))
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
 for name,lba in [('sistema',46839),('eventos',48277)]:
  rows=json.loads((r/'Textos'/(name+'.json')).read_text('utf8'))
  for key,v in rows.items():
   pos=int(key,16)
   raw=cod(v)
   if name=='eventos':
    raw=raw[2:].replace(b'\xe9\x04',b'a').replace(b'\xdf\xe9\x01',b'\xdf')
   f.seek((lba+pos//2048)*2352)
   original=b''.join(f.read(2352)[24:2072] for _ in range(2))[pos%2048:]
   limit=original.index(254)
   if len(raw)>limit:raise ValueError((key,v))
   gap=limit-len(raw)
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
 for sector,block in changes.items():
  f.seek(sector*2352)
  f.write(fix(block))
 for sector,block in changes.items():
  f.seek(sector*2352)
  if f.read(2352)!=fix(block[:]):raise ValueError(sector)
tmp.replace(dest)
dest.with_suffix('.cue').write_text(src.with_suffix('.cue').read_text().replace(src.name,dest.name),'ascii')
print('Setores conferidos',len(changes))
