
from array import array
import struct,math,re,json
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
VLC = {tuple(map(int,p.split(','))):v for p,v in (s.split(':') for s in
    "0,1:11 1,1:011 0,2:0100 2,1:0101 0,3:00101 4,1:00110 3,1:00111 7,1:000100 6,1:000101 1,2:000110 5,1:000111 2,2:0000100 9,1:0000101 0,4:0000110 8,1:0000111 13,1:00100000 0,6:00100001 12,1:00100010 11,1:00100011 3,2:00100100 1,3:00100101 0,5:00100110 10,1:00100111 16,1:0000001000 5,2:0000001001 0,7:0000001010 2,3:0000001011 1,4:0000001100 15,1:0000001101 14,1:0000001110 4,2:0000001111 0,11:000000010000 8,2:000000010001 4,3:000000010010 0,10:000000010011 2,4:000000010100 7,2:000000010101 21,1:000000010110 20,1:000000010111 0,9:000000011000 19,1:000000011001 18,1:000000011010 1,5:000000011011 3,3:000000011100 0,8:000000011101 6,2:000000011110 17,1:000000011111 10,2:0000000010000 9,2:0000000010001 5,3:0000000010010 3,4:0000000010011 2,5:0000000010100 1,7:0000000010101 1,6:0000000010110 0,15:0000000010111 0,14:0000000011000 0,13:0000000011001 0,12:0000000011010 26,1:0000000011011 25,1:0000000011100 24,1:0000000011101 23,1:0000000011110 22,1:0000000011111 0,31:00000000010000 0,30:00000000010001 0,29:00000000010010 0,28:00000000010011 0,27:00000000010100 0,26:00000000010101 0,25:00000000010110 0,24:00000000010111 0,23:00000000011000 0,22:00000000011001 0,21:00000000011010 0,20:00000000011011 0,19:00000000011100 0,18:00000000011101 0,17:00000000011110 0,16:00000000011111 0,40:000000000010000 0,39:000000000010001 0,38:000000000010010 0,37:000000000010011 0,36:000000000010100 0,35:000000000010101 0,34:000000000010110 0,33:000000000010111 0,32:000000000011000 1,14:000000000011001 1,13:000000000011010 1,12:000000000011011 1,11:000000000011100 1,10:000000000011101 1,9:000000000011110 1,8:000000000011111 1,18:0000000000010000 1,17:0000000000010001 1,16:0000000000010010 1,15:0000000000010011 6,3:0000000000010100 16,2:0000000000010101 15,2:0000000000010110 14,2:0000000000010111 13,2:0000000000011000 12,2:0000000000011001 11,2:0000000000011010 31,1:0000000000011011 30,1:0000000000011100 29,1:0000000000011101 28,1:0000000000011110 27,1:0000000000011111".split())}
AC = re.compile('000001[01]{16}|(?:'+'|'.join(VLC.values())+')[01]')
Q = [2,16,19,22,26,27,29,34,16,16,22,24,27,29,34,37,
     19,22,26,27,29,34,34,38,22,22,26,27,29,34,37,40,
     22,26,27,29,32,35,40,48,26,27,29,32,35,40,48,58,
     26,27,29,34,38,46,56,69,27,29,35,38,46,56,69,83]
Z = sorted(range(64),key=lambda i:(i//8+i%8,i if (i//8+i%8)%2 else -i))
C = [[math.cos((2*x+1)*u*math.pi/16)*(.5 if u else .5/math.sqrt(2))
      for x in range(8)] for u in range(8)]

def codificar(coef,q,corte):
    partes=[]
    anterior=0
    for i in range(1,64):
        valor=max(-511,min(511,round(coef[i]*8/(Q[Z[i]]*q))))
        if valor and abs(coef[i])>=corte:
            zeros=i-anterior-1
            codigo=VLC.get((zeros,abs(valor)))
            partes.append(codigo+str(int(valor<0)) if codigo else '000001'+format(zeros,'06b')+format(valor&1023,'010b'))
            anterior=i
    return ''.join(partes)+'10',len(partes)


@lru_cache(None)
def faixa(text,h,q,corte):
 im=Image.new('L',(320,h),12)
 d=ImageDraw.Draw(im)
 for size in range(16,10,-1):
  font=ImageFont.truetype('arialbd.ttf',size)
  box=d.multiline_textbbox((0,0),text,font=font,spacing=3)
  if box[2]<312 and box[3]<h:break
 d.multiline_text((160-box[2]/2,(h-box[3]-box[1])/2),text,font=font,spacing=3,align='center',fill=245)
 out=[];cont=0
 for x in range(0,320,16):
  seq=[]
  for y in range(0,h,16):
   seq.extend(['000000000010']*2);cont+=4
   for dx,dy in ((0,0),(8,0),(0,8),(8,8)):
    trecho,n=quadrado(im.crop((x+dx,y+dy,x+dx+8,y+dy+8)).tobytes(),q,corte)
    seq.append(trecho);cont+=2+n
  out.append(''.join(seq))
 return out,cont
@lru_cache(None)
def quadrado(data,q,corte):
 linha=[[sum((data[8*j+i]-128)*v[i] for i in range(8)) for v in C] for j in range(8)]
 co=[sum(linha[j][i%8]*C[i//8][j] for j in range(8)) for i in Z]
 ac,n=codificar(co,q,corte)
 return format(round(co[0]/2)&1023,'010b')+ac,n

def legendar(raw,n,text,h,top):
 assert raw[6:8]==b'\x02\x00'
 a=array('H',raw[8:]);a.byteswap()
 bits=bin(int.from_bytes(a.tobytes(),'big'))[2:].zfill(len(a)*16)
 ptr=0;orig=[];cont=0
 for x in range(20):
  start=ptr
  for y in range(90):
   keep=not top//16*6<=y<(top+h)//16*6
   if y==top//16*6:prefix=bits[start:ptr]
   if y==(top+h)//16*6:start=ptr
   ptr+=10
   if keep:cont+=2
   while not bits.startswith('10',ptr):
    ptr=AC.match(bits,ptr).end()
    if keep:cont+=1
   ptr+=2
  orig.append((prefix,bits[start:ptr] if top+h<240 else ""))
 for corte in (10,25,45,65,85,110,150,200,280):
  legenda,extra=faixa(text,h,raw[4],corte)
  s=''.join(x+y+z for (x,z),y in zip(orig,legenda))+bits[ptr:ptr+10]
  length=(len(s)+31)//32*4
  if length+8<=n*2016:break
 else:raise ValueError('Legenda excede quadro')
 out=array('H',int(s.ljust(length*8,'0'),2).to_bytes(length,'big'));out.byteswap()
 return struct.pack('<H',(cont+extra+63)//64*32)+raw[2:8]+out.tobytes(),corte

def video(f,r,changes):
 for base,quantidade,nome in [(193154,14884,'legendas'),(208038,13544,'demonstracao')]:
  subs=json.loads((r/'Textos'/(nome+'.json')).read_text('utf8'))
  traduzir(f,changes,base,quantidade,subs)

def traduzir(f,changes,base,quantidade,subs):
 frames=0;maximo=0
 f.seek(base*2352)
 for lba in range(base,base+quantidade):
  s=f.read(2352)
  if s[24:28]!=b'\x60\x01\x01\x80':continue
  j,n,i,length=struct.unpack_from('<HHII',s,28)
  if not j:parts=[]
  parts.append((lba,s))
  if j+1!=n:continue
  for ini,end,top,h,text in subs:
   if ini<=i<=end:break
  else:continue
  raw=b''.join(s[56:2072] for _,s in parts)[:length]
  data,corte=legendar(raw,n,text,h,top)
  maximo=max(maximo,corte)
  for k,(sector,s) in enumerate(parts):
   v=bytearray(s)
   struct.pack_into('<I',v,36,len(data));v[44:52]=data[:8]
   chunk=data[k*2016:(k+1)*2016]
   v[56:56+len(chunk)]=chunk
   if v!=s:changes[sector]=v
  frames+=1
 assert frames==sum(b-a+1 for a,b,_,_,_ in subs)
 print('Quadros legendados',frames,'corte máximo',maximo,flush=True)
