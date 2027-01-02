# read a short piece from the middle of a big FLAC file over the network, without the rest
import io,urllib.request,av,numpy as np,time
B='https://storage.googleapis.com/noaa-passive-bioacoustic/'
def rng(n,a,b):
    for t in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(B+n,headers={'Range':f'bytes={a}-{b}'}),timeout=60).read()
        except Exception as e: err=e; time.sleep(1+t)
    raise err
def crc8(b):
    c=0
    for x in b:
        c^=x
        for _ in range(8): c=((c<<1)^7 if c&128 else c<<1)&255
    return c
def sync(b,i=0):
    "first true frame header: byte offset, frame number"
    while True:
        i=b.find(b'\xff\xf8',i)
        if i<0 or i+20>len(b): return None,None
        h=b[i:i+20]; bs,sr=h[2]>>4,h[2]&15; j=4; f=h[4]; n=0
        if f<128: v=f;j=5
        else:
            while f&(128>>n): n+=1
            if n<2 or n>7: i+=1; continue
            v=f&(127>>n)
            for q in h[5:4+n]: v=(v<<6)|(q&63)
            j=4+n
        j+={6:1,7:2}.get(bs,0)+{12:1,13:2,14:2}.get(sr,0)
        if bs and sr!=15 and not h[3]&1 and crc8(h[:j])==h[j]: return i,v
        i+=1
def info(n):
    b=rng(n,0,41); assert b[:4]==b'fLaC',n
    v=int.from_bytes(b[18:26],'big'); return b[8:42],int.from_bytes(b[8:10],'big'),v>>44,((v>>36)&31)+1,v&((1<<36)-1)
def piece(n,off,nbytes,inf):
    "samples (float), rate, seconds from file start"
    si,bl,sr,bits,tot=inf; b=rng(n,off,off+nbytes-1); i,k=sync(b)
    if i is None: return None
    c=av.open(io.BytesIO(b'fLaC\x80\x00\x00\x22'+si+b[i:]),format='flac'); X=[]
    try:
        for p in c.demux(audio=0):
            for f in p.decode(): X.append(f.to_ndarray()[0])
    except av.error.InvalidDataError: pass
    x=np.concatenate(X); return (x/(2.**31 if x.dtype==np.int32 else 2.**15)).astype(np.float32),sr,k*bl/sr
if __name__=='__main__':
    n='sanctsound/audio/mb01/sanctsound_mb01_02/audio/SanctSound_MB01_02_671391784_190512225448.flac'; f=info(n); print(f[1:],'hours',f[4]/f[2]/3600)
    t=time.time(); x,sr,s=piece(n,200000000,2000000,f); print(len(x)/sr,'s at',s,sr,x.std(),abs(x).max(),time.time()-t)
