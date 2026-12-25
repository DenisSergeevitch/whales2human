import io,urllib.request,zipfile,time
class R(io.RawIOBase):
    def __init__(s,u,n): s.u,s.n,s.p,s.c=u,n,0,{}
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def get(s,a,b):
        for k in range(8):
            try:
                d=urllib.request.urlopen(urllib.request.Request(s.u,headers={'Range':'bytes=%d-%d'%(a,b-1),'User-Agent':'python'}),timeout=60).read()
                if len(d)==b-a: return d
            except Exception: time.sleep(2)
        raise OSError('range')
    def readinto(s,b):
        B=1<<20; k=s.p//B
        if s.p>=s.n: return 0
        if k not in s.c:
            if len(s.c)>8: s.c.pop(next(iter(s.c)))
            s.c[k]=s.get(k*B,min(s.n,(k+1)*B))
        d=s.c[k][s.p-k*B:][:len(b)]; b[:len(d)]=d; s.p+=len(d); return len(d)
U='https://zenodo.org/api/records/5090359/files/%s/content'
SZ={'mn246b':12329870972,'mn247b':5492699470,'mn238b':977487379,'mn238':1606263810,'mn239a':1709724955,'mn239b':1188657637,'mn241a':2056606152,'mn242a':4688240297,'mn243a':4068863556,'mn247a':7536542787}
def op(n): return zipfile.ZipFile(R(U%(n+'.zip'),SZ[n]))
if __name__=='__main__':
    print(urllib.request.urlopen(U%'README.txt',timeout=30).read().decode())
    from concurrent.futures import ThreadPoolExecutor
    def f(n):
        try: return n,[(i.filename,i.file_size,i.compress_size) for i in op(n).infolist() if not i.is_dir()]
        except Exception as e: return n,repr(e)
    with ThreadPoolExecutor(4) as p:
        for n,l in p.map(f,SZ):
            print('##',n,len(l)); [print('   ',*x) for x in ([l] if isinstance(l,str) else l)[:7]]; print('    ...',l[-1])
