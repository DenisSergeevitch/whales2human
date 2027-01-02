"""python3 hide3.py practice|test near|far OUT FIRST LAST PROCS.  As hide2.py, without the cleaning. near: a known call lies in the piece. far: 5 minutes or more from every known call, 100 clicks of 18 dB or more: whales hunting."""
import sys,pathlib,pickle,time,numpy as np,hide2 as h
from multiprocessing import get_context
LEN,N=h.LEN,h.N; listen=h.listen; w=h.w
LEARN=("dep01","dep02","phr_b_13")
def hosts(which):
    """learn and exam: recordings of the old lists, shared out by recorder"""
    if which in("practice","test"): return h.hosts(which)
    F,P=h.hosts("test"); return {s:[x for x in v if x[0].startswith(LEARN)==(which=="learn")] for s,v in F.items()},P
def read(ww,name,size,u):
    for k in range(4):
        try: x,t0=ww.sound(name,size,u,u+LEN); return np.array(x,"f4"),t0
        except Exception as e: err=e; time.sleep(1+2*k)
    raise err
def one(a):
    which,kind,sea,i,out=a; f=pathlib.Path(out)/f"{which}-{kind}_{sea}_{i:03d}.pkl"
    if f.exists(): return f.stem+" is there"
    c0=time.time(); g=np.random.default_rng([dict(practice=1,test=2,learn=3,exam=4)[which],dict(gulf=1,pacific=2)[sea],i]+([77] if kind=="far" else [])); F=H[0][sea]
    for tries in range(12):
        d,stem=F[g.integers(len(F))]; known=sorted(p[2] for p in H[1] if p[:2]==(d,stem)); ww=listen.sea(d); name,size=listen.files(d)[stem]; end=ww.length(name)-LEN-1
        if kind=="near": at=known[g.integers(len(known))]; u=float(np.clip(at-g.uniform(20,LEN-20),0,max(0,end)))
        else:
            u=float(g.uniform(0,end))
            if any(u-300<k<u+LEN+300 for k in known): continue
        try: x,t0=read(ww,name,size,u)
        except Exception as e: return f.stem+" "+repr(e)[:80]
        sec=len(x)/ww.FS
        if sec<LEN-5: continue
        was=w.CLICK_DB; w.CLICK_DB=h.LOW; zb=w.clicks(x); w.CLICK_DB=was; n18=int((zb["s"]>=18).sum())
        if kind=="near" or n18>=100: break
    else: return f.stem+" no hunting found"
    near=[q for q in h.D if listen.sea(q["deployment"]) is ww]; M=[]; step=(sec-10)/N; x=x.copy()
    for j in range(N):
        n=int(g.integers(3,11)); gaps,typ=h.G[n][g.integers(len(h.G[n]))]; q=near[g.integers(len(near))]; s0=4+j*step+g.uniform(0,step-sum(gaps)-4) if step-sum(gaps)>4 else 4+j*step; top=g.uniform(18,38)
        T,L,ms,db=h.lay(x,ww,g,q["clicks"],np.array(gaps),s0,top); M.append(dict(n=n,type=typ,T=T*ww.FS/w.FS,L=L,top=top,echo=ms*1e3,echo_db=db))
    w.CLICK_DB=h.LOW; zz=w.clicks(x); w.CLICK_DB=was
    o=dict(kind=kind,sea=sea,host=(d,stem,t0),scale=w.FS/ww.FS,sec=sec,made=M,known=[(c-t0)*ww.FS/w.FS for c in known if -2<c-t0<sec+2],n18=n18,clicks=dict(bare=h.few(zb),none=h.few(zz)),L=dict(bare=zb["L"],none=zz["L"]))
    pickle.dump(o,open(f,"wb"),4); return f"{f.stem} {time.time()-c0:.0f} s, clicks {n18}, tries {tries+1}"
if __name__=="__main__":
    which,kind,out,a,b,p=*sys.argv[1:4],*map(int,sys.argv[4:7]); H=hosts(which); pathlib.Path(out).mkdir(parents=True,exist_ok=True); [listen.files(d) for d in sorted({q[0] for v in H[0].values() for q in v})]
    with get_context("fork").Pool(p) as P:
        for s in P.imap_unordered(one,[(which,kind,s,i,out) for i in range(a,b) for s in ("gulf","pacific")]): print(s,flush=True)
