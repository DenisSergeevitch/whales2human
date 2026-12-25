"""stream.py TAG OUTDIR [workers]: reads a zip of raw DTAG-3 files as a stream and keeps only the sensor frames (source 4) and the settings (source 0). Nothing else touches the disk"""
import sys,os,struct,time,zlib,collections,numpy as np
from concurrent.futures import ThreadPoolExecutor
from rz import R,U,SZ,op
tag,out=sys.argv[1:3]; W=int(sys.argv[3]) if len(sys.argv)>3 else 10; CH=4<<20; r=R(U%(tag+'.zip'),SZ[tag]); z=op(tag)
def chunks(a,b):
    """the bytes a to b in order, W pieces under way at once"""
    with ThreadPoolExecutor(W) as p:
        q=collections.deque(); k=a
        while k<b or q:
            while k<b and len(q)<W+2: q.append(p.submit(r.get,k,min(b,k+CH))); k+=CH
            yield q.popleft().result()
for i in z.infolist():
    if not i.filename.endswith('.dtg') or '__MACOSX' in i.filename: continue
    nm=out+'/'+os.path.basename(i.filename)[:-4]
    if os.path.exists(nm+'.npz'): continue
    h=r.get(i.header_offset,i.header_offset+30); a=i.header_offset+30+sum(struct.unpack('<HH',h[26:30])); t0=time.time(); dz=zlib.decompressobj(-15) if i.compress_type else None; buf=b''; T=[];D=[];X=[];O=[];base=0;lost=0;crc=0; first=True
    for c in chunks(a,a+i.compress_size):
        c=dz.decompress(c) if dz else c; crc=zlib.crc32(c,crc); buf+=c; p=0
        if first: p=buf.find(b'\xa9\x52'); first=False
        while p+18<=len(buf):
            if buf[p:p+2]!=b'\xa9\x52':
                q=buf.find(b'\xa9\x52',p); lost+=1
                if q<0: p=len(buf)-1; break
                p=q; continue
            sid,n1,nb,ns,sec,us=struct.unpack('>BBHHII',buf[p+2:p+16])
            if p+18+nb+4>len(buf): break
            if n1==4 and nb==ns*160: T.append((sec+us/1e6,ns)); O.append(base+p); D.append(buf[p+18:p+18+nb])
            elif n1==0: X.append((sec+us/1e6,buf[p+18:p+18+nb].decode('latin1')))
            p+=22+nb
        buf=buf[p:]; base+=p
    x=np.frombuffer(b''.join(D),'>i2').astype('i2').reshape(-1,80); np.savez_compressed(nm+'.npz',x=x,t=np.array(T),pos=np.array(O),xml=np.array([str(e) for e in X])); print(i.filename,x.shape,'%.0f min'%(len(x)/20/60),'lost',lost,'crc ok',crc==i.CRC,'%.0f s'%(time.time()-t0),flush=True)
