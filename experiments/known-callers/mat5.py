"""Small reader for MATLAB 5 files: numeric arrays, char, cell, struct."""
import struct, zlib, array
T={1:('b',1),2:('B',1),3:('h',2),4:('H',2),5:('i',4),6:('I',4),7:('f',4),9:('d',8),12:('q',8),13:('Q',8),16:('B',1),17:('H',2),18:('I',4)}
def elements(b):
    p=0
    while p+8<=len(b):
        t,n=struct.unpack_from('<II',b,p)
        if t>>16: yield t&0xffff,b[p+4:p+4+(t>>16)]; p+=8; continue
        yield t,b[p+8:p+8+n]
        p+=8+n
        if t!=15: p+=(-n)%8
def nums(t,b):
    c,s=T[t]; return list(struct.unpack('<%d%s'%(len(b)//s,c),b))
def matrix(b):
    if not b: return '',[]
    e=list(elements(b)); cls=nums(*e[0])[0]&0xff; dims=nums(*e[1]); name=bytes(e[2][1]).decode()
    if cls==1: return name,dict(dims=dims,cells=[matrix(x[1])[1] for x in e[3:]])
    if cls==2:
        w=nums(*e[3])[0]; raw=bytes(e[4][1]); f=[raw[i:i+w].split(b'\0')[0].decode() for i in range(0,len(raw),w)]
        v=[matrix(x[1])[1] for x in e[5:]]
        return name,dict(dims=dims,items=[dict(zip(f,v[i:i+len(f)])) for i in range(0,len(v),len(f))] if f else [])
    if cls==4: return name,''.join(map(chr,nums(*e[3]))) if len(e)>3 else ''
    if len(e)<4: return name,dict(dims=dims,x=[])
    return name,dict(dims=dims,x=nums(*e[3]))
def load(b):
    out={}
    for t,x in elements(b[128:]):
        if t==15: t,x=next(elements(zlib.decompress(x)))
        if t==14: n,v=matrix(x); out[n]=v
    return out
