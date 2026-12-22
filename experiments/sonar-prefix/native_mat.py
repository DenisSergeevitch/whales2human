"""Small independent read-only MATLAB v5 numeric/struct/cell parser for selected published records."""
import struct,zlib
from pathlib import Path
import numpy as np
DT={1:'i1',2:'u1',3:'<i2',4:'<u2',5:'<i4',6:'<u4',7:'<f4',9:'<f8',12:'<i8',13:'<u8',16:'u1',17:'<u2',18:'<u4'}
def els(raw):
 p=0; raw=memoryview(raw)
 while p<len(raw):
  if len(raw)-p<8:assert not any(raw[p:]);return
  t,n=struct.unpack_from('<II',raw,p)
  if t>>16:h= t&65535;sz=t>>16;assert 1<=sz<=4;yield h,raw[p+4:p+4+sz];p+=8
  else:
   yield t,raw[p+8:p+8+n];p+=8+(n if t==15 else (n+7)//8*8)
def extract(b,keep):
 it=iter(els(b));t,h=next(it);assert t==6;cls=struct.unpack_from('<I',h)[0]&255
 t,d=next(it);assert t==5;shape=tuple(int(x)for x in np.frombuffer(d,'<i4'));t,n=next(it);name=bytes(n).decode()
 if cls==2:
  _,size=next(it);w=struct.unpack_from('<i',size)[0];_,names=next(it);names=bytes(names);keys=[names[i:i+w].split(b'\0')[0].decode()for i in range(0,len(names),w)];r=[]
  for j in range(int(np.prod(shape))):
   row={}
   for k in keys:
    t,v=next(it);assert t==14
    if k in keep:_,row[k]=extract(v,keep)
   r.append(row)
  return name,r
 if cls==1:
  vals=[]
  for t,v in it:
   assert t==14;_,out=extract(v,keep);vals.append(out)
  return name,vals
 z=next(it,None)
 if z is None:return name,np.empty(shape)
 t,v=z;return name,np.frombuffer(v,DT[t]).reshape(shape,order='F').squeeze()
def read(file,fields):
 b=Path(file).read_bytes();assert b[126:128]==b'IM';out={}
 for t,v in els(b[128:]):
  if t==15:
   for s,x in els(zlib.decompress(v)):assert s==14;n,obj=extract(x,set(fields));out[n]=obj
  else:assert t==14;n,obj=extract(v,set(fields));out[n]=obj
 assert len(out)==1
 return next(iter(out.values()))
