"""All 462 diving calls and 462 decoys against every recording. python seascan.py WORKERS | time | read"""
from fp import *;import pickle,time,random;from multiprocessing import Pool
Lj=ctypes.CDLL(str(H/'libfj.dylib'));Lj.scanj.restype=None;WIN=.8;KEEP=200;PER=round(WIN/32/HOP);OUT=H/'sea';FLOOR=.35
def decoys(c,n,rg):
    """n random rhythms with the same number of clicks and the same length, no gap under 40 ms (or under 0.6 of the call's shortest gap)"""
    g=np.diff(c);lo=min(.04,.6*g.min());z=rg.dirichlet(np.ones(len(g)),n)*(g.sum()-lo*len(g))+lo;return [np.r_[0,np.cumsum(v)] for v in z]
def bank():
    p=H/'bank.pkl'
    if not p.exists():
        d,C,S=tags();k=np.flatnonzero((d.vertical_ms>.2).to_numpy());A,_=prints(np.stack([draw(c,z,WIN) for c,z in zip(C,S)]),KEEP);rg=np.random.default_rng(0);B0=[];sim=[]
        for i in k:
            u,_=prints(np.stack([draw(c,S[i],WIN) for c in decoys(C[i],60,rg)]),KEEP);m=jac(u,A).max(1);ok=np.flatnonzero(m<=.45);j=ok[0] if len(ok) else int(m.argmin());B0.append(u[j]);sim.append(m[j])
        pc=lambda u:np.unpackbits(u.view(np.uint8).reshape(len(u),-1),axis=1).sum(1);print('patterns',len(k),'; decoy like the nearest of all tag calls: median',np.median(sim).round(2),'max',np.max(sim).round(2),'; bits',pc(A[k]).mean(),pc(np.stack(B0)).mean());pickle.dump((k,np.concatenate([A[k],np.stack(B0)])),open(p,'wb'))
    return pickle.load(open(p,'rb'))
def files():
    src=(H/'scan.py').read_text();g=dict(globals());sys.argv=['x','0','1'];exec(src[src.index('S=sets()'):src.index('P=P[a::n]')],g);P=[p for p in g['P'] if p[0]!='falsefinds'];raw=R/'one-detector-high/raw'
    P+=[('dominica',str(p)) for p in sorted([*raw.glob('s04/*.flac'),*raw.glob('remote/*.flac'),*raw.glob('ext/dswp_*'),*raw.glob('ext/s07_*')])];return P
def one(a):
    kind,p=a;o=[];n=0
    try:
        f=sf.SoundFile(p);sr=f.samplerate;s=len(f)/sr;off=0;LN=max(20,int(300*min(1,48000/(sr*f.channels))))
        while True:
            x=f.read((LN+2)*sr,dtype='float32',always_2d=True)
            if len(x)<.5*sr:break
            last=f.tell()>=len(f);x=np.ascontiguousarray(x[:,0]);t,q=peaks(x,sr);t=t[q>=9]*FR;at=np.unique(np.maximum(np.round((t-1.3*WIN/32)/HOP).astype(np.int64),0));n+=len(at)
            if len(at):
                E=np.ascontiguousarray(levels(x,sr),np.float32);sj=np.empty((len(at),2),np.float32);aj=np.empty((len(at),2),np.int32);Lj.scanj(ptr(E),N(len(E)),ptr(at),N(len(at)),I(PER),I(KEEP),ptr(BK),I(2),I(len(BK)//2),ptr(sj),ptr(aj));m=sj.max(1);tt=at*HOP
                for i in np.argsort(-m):
                    if m[i]<FLOOR:break
                    if (tt[i]>=LN and not last) or any(abs(tt[i]+off-h[0])<.4 for h in o):continue
                    o.append((float(tt[i]+off),float(sj[i,0]),float(sj[i,1]),int(aj[i,0]),int(aj[i,1])))
            if last:break
            f.seek(f.tell()-2*sr);off+=LN
        return dict(kind=kind,path=p,s=s,windows=n,hits=o)
    except Exception as e:return dict(kind=kind,path=p,error=repr(e)[:150])
def init():
    global BK;BK=np.ascontiguousarray(bank()[1])
if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    if sys.argv[1]=='time':
        import resource
        init();P=files();[one(p) for p in P if p[0]=='hawaii pilot'][:0] if 0 else print('hawaii',{k:v for k,v in one([p for p in P if p[0]=='hawaii pilot'][0]).items() if k in('s','windows','error')},'GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9);print(len(P),'files',pd.Series([p[0] for p in P]).value_counts().to_dict());random.seed(1)
        for k in('gulf','dominica'):
            q=random.sample([p for p in P if p[0]==k],6);t=time.time();r=[one(a) for a in q];h=sum(z.get('s',0) for z in r)/3600;print(k,round((time.time()-t)/h,1),'s per hour; windows',sum(z.get('windows',0) for z in r),'hits',sum(len(z.get('hits',[])) for z in r),[z['error'] for z in r if 'error' in z])
        q=[p for p in P if p[0]=='reef'][3];x,sr=sf.read(q[1],start=3600*48000,frames=300*48000);tmp=os.path.join(os.environ.get('TMPDIR','/tmp'),'t.wav');sf.write(tmp,x,sr);t=time.time();r=one(('reef',tmp));print('reef',round((time.time()-t)*12,1),'s per hour; windows',r['windows'],'hits',len(r['hits']));print('peak GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9)
    else:
        n=int(sys.argv[1]);bank();P=files();have=set();
        for f in OUT.glob('*.pkl'):have|={z['path'] for z in pickle.load(open(f,'rb'))}
        P=[p for p in P if p[1] not in have];random.seed(0);random.shuffle(P);t0=time.time();buf=[];b=0;st=int(t0)
        with Pool(n,init) as pool:
            for i,r in enumerate(pool.imap_unordered(one,P,chunksize=1)):
                buf.append(r)
                if len(buf)>=150 or i==len(P)-1:pickle.dump(buf,open(OUT/f'{st}_{b}.pkl','wb'));b+=1;buf=[];print(i+1,'of',len(P),round(time.time()-t0),'s',flush=True)
