"""Banco de resultados de corrida em SYSTEM.BIN."""
import json
def un(src,start,trace=None):
 n=int.from_bytes(src[start:start+4],'little')
 p=start+6;out=bytearray()
 while len(out)<n:
  if trace is not None:trace.append((len(out),p))
  c=src[p];p+=1
  if c==126:
   out.extend(bytes([src[p+1]])*(src[p]+4));p+=2
  elif c<128:
   if not c:break
   out.extend(src[p:p+c]);p+=c
  else:
   d=((c&7)*256+src[p])+1;p+=1
   if d>len(out):break
   for _ in range(((c-128)>>3)+3):out.append(out[-d])
 return out,p

def resultado(f,r,changes):
 lba=46839+0x28d800//2048
 f.seek(lba*2352)
 blocks=[bytearray(f.read(2352)) for _ in range(131)]
 data=b''.join(v[24:2072] for v in blocks)
 trace=[]
 old,end=un(data,0,trace)
 assert len(old)==int.from_bytes(data[:4],'little') and not any(data[end:])
 target=old[:]
 labels=json.loads((r/'Textos/resultado.json').read_text('utf8'))
 for k,v in labels.items():
  i=int(k,16);j=old.index(0,i)
  value=v.encode('ascii')
  if len(value)>j-i:raise ValueError(v)
  target[i:j]=value.ljust(j-i,b' ')
 result=bytearray(data[:6])
 trace.append((len(old),end))
 for (i,p),(j,q) in zip(trace,trace[1:]):
  c=data[p]
  if c>=128:
   dist=(c&7)*256+data[p+1]+1
   keep=target[i:j]==target[i-dist:j-dist]
  else:keep=target[i:j]==old[i:j]
  if keep:result.extend(data[p:q])
  else:
   for off in range(i,j,120):
    chunk=target[off:min(j,off+120)]
    result.append(len(chunk));result.extend(chunk)
 assert len(result)<len(data)
 assert un(result,0)[0]==target
 result=result.ljust(len(data),bytes(1))
 for i,block in enumerate(blocks):
  new=result[i*2048:(i+1)*2048]
  if block[24:2072]!=new:
   block[24:2072]=new;changes[lba+i]=block
 print('Rótulos de resultado',len(labels))
