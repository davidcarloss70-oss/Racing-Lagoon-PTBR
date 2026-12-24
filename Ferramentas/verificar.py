"""Verifica o patch incremental, o áudio e os cabeçalhos STR da abertura."""
from pathlib import Path
import hashlib,struct
root=Path(__file__).resolve().parents[1]
patch=(root/'Patches/Racing-Lagoon-PTBR.ppf').read_bytes()
assert patch.startswith(b'PPF30\x02') and patch[56:60]==bytes(4)
with (root/'ROM/Racing Lagoon (English v1.1).bin').open('rb') as original, (root/'Edicoes/Racing-Lagoon-PTBR.bin').open('rb') as novo:
 pos=60
 def compare(n):
  while n:
   size=min(1048576,n)
   a=original.read(size)
   assert len(a)==size and a==novo.read(size)
   n-=size
 while pos<len(patch):
  off,n=struct.unpack_from('<QB',patch,pos)
  assert off>=original.tell() and n>0
  pos+=9
  compare(off-original.tell())
  assert novo.read(n)==patch[pos:pos+n]
  original.seek(n,1)
  pos+=n
 compare(748996752-original.tell())
 assert not original.read(1) and not novo.read(1)
 original.seek(193154*2352)
 novo.seek(original.tell())
 audio=0
 frames=set()
 for i in range(14884):
  a=original.read(2352);b=novo.read(2352)
  if a[18]&4:
   assert a==b
   audio+=1
  if a!=b:
   assert a[:36]==b[:36] and a[24:28]==bytes.fromhex('60010180')
   j,n,id,size=struct.unpack_from('<HHII',b,28)
   assert j<n and size<=n*2016 and b[40:44]==a[40:44]
   frames.add(id)
 assert frames==set(range(856,1448)) and audio==930
 original.seek(208038*2352)
 novo.seek(original.tell())
 demo=set()
 for i in range(13544):
  a=original.read(2352);b=novo.read(2352)
  if a[18]&4:assert a==b
  if a!=b:
   assert a[:36]==b[:36] and a[24:28]==bytes.fromhex('60010180')
   j,n,id,size=struct.unpack_from('<HHII',b,28)
   assert j<n and size<=n*2016 and b[40:44]==a[40:44]
   demo.add(id)
 assert demo==set(range(72,150))
 print('Demonstração',len(demo))
 novo.seek(0)
 print('PPF OK',hashlib.file_digest(novo,'sha256').hexdigest())
 print('Abertura:',len(frames),'quadros alterados e',audio,'setores de áudio intactos')
