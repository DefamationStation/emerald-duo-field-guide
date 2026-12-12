"""Extract static indexed map previews from the validated ROM."""
import struct
from functools import lru_cache
from collections import defaultdict
import numpy as np
from PIL import Image
from rom import integer, pointer

def unpack(r,p):
 assert r[p]==16
 n=integer(r,p)>>8;p+=4
 assert 0<n<=16384 and n%32==0
 b=bytearray()
 while len(b)<n:
  mask=r[p];p+=1
  for bit in range(7,-1,-1):
   if len(b)>=n:break
   if mask&(1<<bit):
    u,v=r[p:p+2];p+=2
    for _ in range((u>>4)+3):b.append(b[-1-v-256*(u&15)])
   else:b.append(r[p]);p+=1
 assert len(b)==n
 return b

@lru_cache(None)
def tiles(r,t):
 p=pointer(r,t+4)
 data=unpack(r,p) if r[t] else r[p:p+16384]
 b=np.frombuffer(data,np.uint8)
 pix=np.stack([b&15,b>>4],axis=-1).reshape(-1,8,8)
 c=np.frombuffer(r,'<u2',256,pointer(r,t+8)).reshape(16,16)
 pal=(((c[:,:,None]>>np.array([0,5,10]))&31)*255//31).astype('uint8')
 return pix,pal

missing=defaultdict(set)
@lru_cache(None)
def block(r,t0,t1,j):
 ts=(t0,t1)
 b=np.zeros((16,16),np.uint8)
 for k,v in enumerate(struct.unpack_from('<8H',r,pointer(r,ts[j>=512]+12)+(j%512)*16)):
  t=v&1023;p=v>>12
  tilebank=ts[t>=512]
  bank=tiles(r,tilebank)[0]
  if t%512>=len(bank):
   missing[hex(tilebank)].add((t%512,len(bank),p,k//4))
   continue
  pix=bank[t%512][::-1 if v&2048 else 1,::-1 if v&1024 else 1]
  y,x=k//2%2*8,k%2*8
  dst=b[y:y+8,x:x+8]
  if k<4:dst[:]=pix+(p<<4)
  else:np.copyto(dst,pix+(p<<4),where=pix!=0)
 return b

def render(rom,entry):
 r=rom
 a=entry['addr']-0x8000000;w,h=entry['width'],entry['height']
 ids=np.frombuffer(r,'<u2',w*h,pointer(r,a+12))&1023
 t0,t1=pointer(r,a+16),pointer(r,a+20)
 assert r[t0+1]==0 and r[t1+1]==1
 blocks=np.zeros((1024,16,16),np.uint8)
 for j in np.unique(ids).tolist():blocks[j]=block(r,t0,t1,j)
 img=Image.fromarray(blocks[ids].reshape(h,w,16,16).transpose(0,2,1,3).reshape(h*16,w*16))
 img.putpalette(np.concatenate([tiles(r,t0)[1][:6],tiles(r,t1)[1][6:]]).tobytes())
 return img
