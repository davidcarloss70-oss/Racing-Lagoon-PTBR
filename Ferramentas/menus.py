"""Rótulos TIM de quatro bits. Mantém dimensões, paletas e ícones."""
from PIL import Image, ImageDraw, ImageFont
import json,struct

def desenhar(w,h,s,size,fg,bg,central=False):
 m=Image.new('L',(w,h))
 d=ImageDraw.Draw(m)
 while size>6:
  font=ImageFont.truetype('arialbd.ttf',size)
  x,y,a,b=d.multiline_textbbox((0,0),s,font=font,spacing=2)
  if a-x<=w-2 and b-y<=h-1:break
  size-=1
 d.multiline_text(((w-a+x)//2-x if central else 1,(h-b+y)//2-y),s,font=font,spacing=2,fill=255)
 return m.point([fg if i>=110 else bg for i in range(256)])

def menus(f,r,changes):
 tabela=json.loads((r/'Textos/graficos.json').read_text('utf8'))
 for offset,item in tabela.items():
  sistema=offset.startswith('S')
  inicio=int(offset.lstrip('S'),16)
  def bloco(pos):
   setor,i=divmod(inicio+pos,2048)
   setor+=46839 if sistema else 38281
   if setor not in changes:
    f.seek(setor*2352)
    changes[setor]=bytearray(f.read(2352))
   return changes[setor],i+24
  cab,idx=bloco(0)
  assert cab[idx:idx+8]==bytes.fromhex('1000000008000000')
  p=8+struct.unpack_from('<I',cab,idx+8)[0]
  size,x,y,w,h=struct.unpack_from('<IHHHH',cab,idx+p)
  w*=4
  assert size==w*h//2+12
  if sistema:
   retangulos=[(x,y,desenhar(l,a,v,t,fg,bg,True)) for x,y,l,a,t,fg,bg,v in item]
  elif isinstance(item,str):
   bg=next(i for i in range(16) if struct.unpack_from('<H',cab,idx+20+2*i)[0]==0)
   largura=h
   pos=0 if h==224 else 29
   img=Image.new('L',(largura,w),bg)
   img.paste(desenhar(largura-pos,w,item,14 if h==224 else 40,0,bg),(pos,0))
   retangulos=[(0,0,img.transpose(Image.Transpose.ROTATE_270))]
  else:
   retangulos=[(x+16,y,desenhar(44,13,v,11,1,14,True)) for x,y,v in item]
  for x,y,img in retangulos:
   assert x+img.width<=w and y+img.height<=h
   dados=img.tobytes()
   for j in range(0,len(dados),2):
    linha,coluna=divmod(j,img.width)
    buf,i=bloco(p+12+((linha+y)*w+x+coluna)//2)
    buf[i]=dados[j]|dados[j+1]<<4
 print('Imagens de menu',len(tabela))
