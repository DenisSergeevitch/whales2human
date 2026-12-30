"""Read parts of a WhaleSonic file from the ETH share over HTTP ranges. Counts bytes and stops at a cap."""
import io,base64,time,threading,http.client
B='https://libdrive.ethz.ch/public.php/webdav/Recordings/'
class Part(io.RawIOBase):
    def __init__(s,name,size,cap=4e9,block=1<<18):
        s.u=B+name;s.n=size;s.p=0;s.c={};s.got=0;s.cap=cap;s.b=block;s.l=threading.local()
    def readable(s):return True
    def seekable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def fetch(s,a,z):
        if s.got+z-a>s.cap:raise RuntimeError('cap reached')
        # one connection per thread stays open: at this server a new one can take 1 to 10 s, a kept one answers in .5 s
        for t in range(9):
            try:
                k=getattr(s.l,'c',None) or http.client.HTTPSConnection('libdrive.ethz.ch',timeout=30);s.l.c=k
                k.request('GET',s.u[len('https://libdrive.ethz.ch'):],headers={'Range':f'bytes={a}-{z-1}','Authorization':'Basic '+base64.b64encode(b'teraP2NGnZWWSAi:').decode()})
                r=k.getresponse();d=r.read()
                if r.status!=206:raise OSError(f'status {r.status}')
                if len(d)==z-a:s.got+=len(d);return d
            except (OSError,EOFError,http.client.HTTPException) as e:
                k.close();s.l.c=None
                if t==8:raise
            time.sleep(min(2**t/4,20))
        raise RuntimeError('short read')
    def readinto(s,m):
        z=min(s.p+len(m),s.n);a=s.p
        if z<=a:return 0
        if z-a>4*s.b:d=s.fetch(a,z)
        else:
            d=b''
            for i in range(a//s.b,(z-1)//s.b+1):
                if i not in s.c:s.c[i]=s.fetch(i*s.b,min((i+1)*s.b,s.n))
                d+=s.c[i]
            o=a-a//s.b*s.b;d=d[o:o+z-a]
        m[:len(d)]=d;s.p+=len(d);return len(d)
