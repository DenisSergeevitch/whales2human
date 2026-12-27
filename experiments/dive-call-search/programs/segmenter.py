"""Rule: PLAN.md. python -P seg.py pics WORKERS | train | t1"""
import sys,io,re,glob,json,pickle,zipfile,datetime as D;from pathlib import Path
import numpy as np;from scipy import signal
H=Path(__file__).resolve().parent;R0=H.parents[1];C=R0/'cache/segmenter';ZIP=R0/'cache/three/glider/1_CESCAB-raw-flac.zip';TAB=R0/'cache/three/glider/2_CESCAB-annotation-table.txt';RAW=R0/'one-detector-high/raw'
SR=48000;E=np.geomspace(1000,22000,65);STEP=4   # pictures 10 ms, answers 40 ms
def bands(f,P):
    o=[]
    for a,b in zip(E[:-1],E[1:]):
        k=(f>=a)&(f<b);k=k if k.any() else np.arange(len(f))==np.argmin(abs(f-(a+b)/2));o.append(P[k].mean(0))
    return 10*np.log10(np.array(o)+1e-14)
def pic(x,sr):
    """two pictures, one sharp in time (clicks), one in pitch (whistles); each band minus its middle value"""
    if sr!=SR:g=np.gcd(SR,sr);x=signal.resample_poly(x,SR//g,sr//g).astype(np.float32)
    f,_,P=signal.spectrogram(x,SR,nperseg=256,noverlap=136);n=P.shape[1]//4;a=bands(f,P[:,:n*4]).reshape(64,n,4).max(2)
    f,_,Q=signal.spectrogram(np.pad(x,1024),SR,nperseg=2048,noverlap=2048-480);b=bands(f,Q);n=min(a.shape[1],b.shape[1]);X=np.stack([a[:,:n],b[:,:n]]);X-=np.median(X,2,keepdims=True)
    return np.clip(X/10,-2,6).astype(np.float16)
def stands_out(X):
    """frames of 10 ms within .25 s of a sound 10 dB or more over the middle in at least 8 of 64 bands"""
    k=((X[0].astype(np.float32)>=1.).sum(0)>=8).astype(float);return np.convolve(k,np.ones(51),'same')>0
def glider_marks():
    L=[l.split('\t') for l in TAB.read_text().splitlines()];K=L[0];F={}
    for l in L[1:]:
        r=dict(zip(K,l));w=lambda q:D.datetime.strptime(re.search(r'(20\d{6}_\d{6})',q)[1],'%Y%m%d_%H%M%S');a,b=w(r['Begin File']),w(r['End File']);n=round((b-a).total_seconds()/450);o=float(r['Begin Time (s)'])%30;left=float(r['Delta Time (s)'])
        for i in range(n+1):
            s=o if i==0 else 0.;e=min(30.,s+left);left-=e-s
            if e>s:F.setdefault((a+D.timedelta(seconds=450*i)).strftime('%Y%m%d_%H%M%S'),[]).append((s,e,int(r['Species'].startswith('Physeter')),r['Signal Type']))
    return F
def jobs():
    F=glider_marks();N={m[1]:n for n in zipfile.ZipFile(ZIP).namelist() if (m:=re.search(r'CESCAB_(20\d{6}_\d{6})\.flac$',n))};rng=np.random.default_rng(3);J=[]
    miss=[s for s in F if s not in N];print('marked glider pieces',len(F),'without a plain file',len(miss))
    none=[s for s in sorted(N) if s not in F];none=[none[i] for i in rng.permutation(len(none))[:1000]]
    J+=[('glider',n,s[:8],F.get(s,[])) for s in sorted(set(F)&set(N))+none for n in [N[s]]]
    J+=[('dclde',f,re.sub(r'.*[-_](\d{6})-\d{6}.*',r'\1',Path(f).stem),None) for f in sorted(glob.glob(str(R0/'cache/three/dclde11/development/*/*.wav')))]
    for x in json.load(open(RAW/'s04.json')):
        if 'sw143' not in x['id']:J.append(('tag',str(RAW/f"s04/{x['id']}.flac"),x['id'],[(min(c),max(c)) for c in x['codas'] if len(c)>=3 and min(c)>=0]))
    J+=[('clip',f,Path(f).stem,None) for f in sorted(glob.glob(str(RAW/'ext/dswp_*'))+glob.glob(str(RAW/'ext/s07_*')))];return J
def one(j):
    import soundfile as sf
    src,p,day,m=j
    try:
        if src=='glider':x,sr=sf.read(io.BytesIO(zipfile.ZipFile(ZIP).read(p)),dtype='float32',always_2d=True)
        elif src=='dclde':i=sf.info(p);n=int(40*i.samplerate);x,sr=sf.read(p,start=max(0,(i.frames-n)//2),frames=n,dtype='float32',always_2d=True)
        else:x,sr=sf.read(p,dtype='float32',always_2d=True)
        if len(x)<sr*.5:return None
        O=[];x=x[:,0]
        for s in range(0,len(x),60*sr):
            y=x[s:s+60*sr]
            if len(y)<sr*.5:continue
            X=pic(y,sr);n=X.shape[2];Y=-np.ones((2,n),np.int8);t0=s/sr;k=stands_out(X)   # row 0 sperm whale, row 1 dolphin; -1 not taught
            if src=='glider':
                if not m:Y[:]=0
                for a,b,w,_ in m:Y[1-w,int(a*100):int(np.ceil(b*100))]=1
                for a,b,w,_ in m:q=slice(int(a*100),int(np.ceil(b*100)));Y[w,q]=np.where(Y[w,q]<0,0,Y[w,q])
            elif src=='dclde':Y[0]=0;Y[1,k]=1
            elif src=='tag':
                Y[1]=0
                for a,b in m:
                    if b>t0 and a<t0+60:Y[0,max(0,int((a-t0-.05)*100)):max(0,int((b-t0+.05)*100))]=1
            else:Y[1]=0;Y[0,k]=1
            O.append(dict(src=src,day=day,name=Path(p).stem,t0=t0,X=X,Y=Y))
        return O
    except Exception as e:return repr(e)[:150]
def pics(w):
    from multiprocessing import Pool;J=jobs();print({k:sum(j[0]==k for j in J) for k in('glider','dclde','tag','clip')},flush=True);R=[];bad=[]
    with Pool(w) as q:
        for i,o in enumerate(q.imap(one,J,chunksize=4),1):
            (bad.append(o) if isinstance(o,str) else R.extend(o or []))
            if i%400==0:print(i,'of',len(J),flush=True)
    print('errors',len(bad),bad[:3]);pickle.dump(R,open(C/'pics.pkl','wb'),4)
    for s in('glider','dclde','tag','clip'):
        q=[r for r in R if r['src']==s];print(s,len(q),'pieces, minutes yes sperm whale, dolphin',[round(sum((r['Y'][k]==1).sum() for r in q)/6000,1) for k in(0,1)],'no',[round(sum((r['Y'][k]==0).sum() for r in q)/6000,1) for k in(0,1)])
def net():
    import torch.nn as N
    def b(i,o,s,d=1):return N.Sequential(N.Conv2d(i,o,3,stride=s,padding=(1,d),dilation=(1,d),bias=False),N.BatchNorm2d(o),N.ReLU())
    return N.Sequential(b(2,24,(2,1)),b(24,32,(2,2)),b(32,48,(2,1)),b(48,64,(2,2)),b(64,96,(2,1),2),N.Conv2d(96,96,(2,1)),N.ReLU(),b(96,96,1,4),b(96,96,1,8),N.Dropout(.2),N.Conv2d(96,2,1))
L=800
def draw(R,groups,rng):
    """one training piece of 8 s: a piece, often another place laid over it"""
    def take():
        r=groups[rng.integers(len(groups))];r=R[r[rng.integers(len(r))]];X,Y=r['X'],r['Y'];n=X.shape[2]
        if n<L:
            s=rng.integers(0,L-n+1);A=np.zeros((2,64,L),np.float32);B=-np.ones((2,L),np.int8);A[:,:,s:s+n]=X;A[:,:,:s]=rng.normal(0,.35,(2,64,s));A[:,:,s+n:]=rng.normal(0,.35,(2,64,L-n-s));B[:,s:s+n]=Y;B[:,:s]=0;B[:,s+n:]=0;return A,B
        good=np.flatnonzero((Y==1).any(0));s=rng.integers(0,n-L+1)
        if len(good) and rng.random()<.8:s=int(np.clip(good[rng.integers(len(good))]-rng.integers(0,L),0,n-L))
        return X[:,:,s:s+L].astype(np.float32),Y[:,s:s+L].copy()
    A,B=take()
    if rng.random()<.6:
        A2,B2=take();g=rng.uniform(-1.2,.4);A=np.maximum(A,A2+g)   # up to 12 dB fainter or 4 dB louder
        if g<-.6:B2=np.where(B2==1,-1,B2)                            # too faint to demand it
        B=np.where((B==1)|(B2==1),1,np.where((B==0)&(B2==0),0,-1)).astype(np.int8)
    if rng.random()<.15:   # quiet stretch of the same piece as a no
        e=A[0].mean(0);c=np.convolve(e,np.ones(100)/100,'valid');s=int(c.argmin());A=np.tile(A[:,:,s:s+100],(1,1,8));B=np.zeros_like(B)
    A=A+rng.normal(0,.25)*np.linspace(-1,1,64)[None,:,None]*(A>0);A=A*rng.uniform(.7,1.3)
    if rng.random()<.5:k=rng.integers(40,64);A[:,k:]=np.minimum(A[:,k:],rng.normal(0,.35,A[:,k:].shape))   # top bands cut
    if rng.random()<.3:k=rng.integers(0,56);A[:,k:k+8]=0
    return A,B
def fold_of(R):
    d=sorted({r['day'] for r in R if r['src']=='glider'});p=np.random.default_rng(5).permutation(len(d));return {d[j]:i%5 for i,j in enumerate(p)}
def shared():
    """the pieces, their pictures read from one file on disk, so helpers do not each hold a copy"""
    f,g=C/'pics.npy',C/'pics_small.pkl'
    if not g.exists():
        Q=pickle.load(open(C/'pics.pkl','rb'));n=np.cumsum([0]+[r['X'].shape[2] for r in Q]);M=np.lib.format.open_memmap(f,'w+',np.float16,(int(n[-1]),2,64))
        for r,a in zip(Q,n):X=r.pop('X').transpose(2,0,1);M[a:a+len(X)]=X;r['at']=int(a)
        M.flush();pickle.dump(Q,open(g,'wb'),4)
    M=np.load(f,mmap_mode='r');Q=pickle.load(open(g,'rb'))
    for r in Q:r['X']=M[r['at']:r['at']+r['Y'].shape[1]].transpose(1,2,0)
    return Q
def batch(a):
    """48 training pieces and their answers, drawn by a helper; R is shared with the helpers"""
    G,seed=a;rng=np.random.default_rng(seed);P=[draw(R,G,rng) for _ in range(48)];Y=np.stack([p[1] for p in P])[:,:,:L//STEP*STEP].reshape(48,2,-1,STEP)
    return np.stack([p[0] for p in P]).astype(np.float32),np.where((Y==1).any(3),1,np.where((Y==0).all(3),0,-1)).astype(np.float32)
def fit(use,seed,steps,dev,log,pool):
    import torch;torch.manual_seed(seed);g=lambda f:[i for i in use if f(R[i])]
    G=[g(lambda r:r['src']=='glider' and (r['Y'][1]==1).any()),g(lambda r:r['src']=='glider' and (r['Y'][0]==1).any()),g(lambda r:r['src']=='glider' and (r['Y']==0).all()),g(lambda r:r['src']=='dclde'),g(lambda r:r['src']=='tag' and (r['Y'][0]==1).any()),g(lambda r:r['src']=='clip')]
    m=net().to(dev);o=torch.optim.AdamW(m.parameters(),2e-3,weight_decay=.01);S=torch.optim.lr_scheduler.OneCycleLR(o,2e-3,total_steps=steps);z=0.;wait=[pool.apply_async(batch,((G,(seed,k)),)) for k in range(12)]
    for s in range(1,steps+1):
        X,Y=wait.pop(0).get()
        if s+11<steps:wait.append(pool.apply_async(batch,((G,(seed,s+11)),)))
        X,y=torch.tensor(X,device=dev),torch.tensor(Y,device=dev)
        q=m(X)[:,:,0];n=min(q.shape[2],y.shape[2]);q,y=q[:,:,:n],y[:,:,:n];k=(y>=0).float();l=torch.nn.functional.binary_cross_entropy_with_logits(q,y.clamp(min=0),reduction='none');w=torch.stack([k[:,c]*(y[:,c]*(1/((y[:,c]*k[:,c]).sum()+1))+(1-y[:,c])*(1/(((1-y[:,c])*k[:,c]).sum()+1))) for c in(0,1)],1);loss=(l*w).sum()/4
        o.zero_grad();loss.backward();o.step();S.step();z+=loss.item()
        if s%500==0:print(log,s,round(z/500,4),flush=True);z=0.
    return m.eval().cpu()
def heard(ms,X):
    import torch
    with torch.no_grad():return np.mean([m(torch.tensor(X[None].astype(np.float32)))[0,:,0].numpy() for m in ms],0)
def train(steps=3000):
    global R;import torch,multiprocessing as mp;R=shared();F=fold_of(R);pool=mp.get_context('fork').Pool(3);dev='mps' if torch.backends.mps.is_available() else 'cpu'   # helpers start before the GPU is touched
    for f in(*range(5),'all'):
        p=C/f'net_{f}.pt'
        if p.exists():continue
        T=[i for i,r in enumerate(R) if not(r['src']=='glider' and F[r['day']]==f)];ms=[fit(T,s,steps,dev,f'net {f} start {s}',pool) for s in range(1 if f!='all' else 3)];torch.save([m.state_dict() for m in ms],p)
    pool.terminate()
def load(f):
    import torch;o=[]
    for s in torch.load(C/f'net_{f}.pt'):m=net();m.load_state_dict(s);o.append(m.eval())
    return o
def auc(a,b):
    from scipy.stats import rankdata;a,b=np.asarray(a),np.asarray(b);r=rankdata(np.r_[a,b]);return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/len(a)/len(b)
def t1():
    """stretches of 2 s of the left-out days, wholly inside a mark of one animal, or in unmarked pieces"""
    import torch;torch.set_num_threads(4);R=[r for r in shared() if r['src']=='glider'];F=fold_of(R);o=[];import pandas as pd;pg=pd.read_csv(C/'ping.csv');assert len(pg)==len(R);quiet={r['name'] for r,k in zip(R,pg.pings) if k==0}
    for f in range(5):
        ms=load(f)
        for r in R:
            if F[r['day']]!=f:continue
            z=heard(ms,r['X']);Y=r['Y'];X=r['X'].astype(np.float32)
            for s in range(0,Y.shape[1]-199,200):
                y=Y[:,s:s+200];w,d=(y[0]==1).all(),(y[1]==1).all();kind='whale' if w and not (y[1]==1).any() else 'dolphin' if d and not (y[0]==1).any() else 'none' if (Y==0).all() else None
                if kind:free=int(r['name'] in quiet);q=z[:,s//4:s//4+50].mean(1);pk=X[0][:,s:s+200];t=np.argsort(-pk.max(0))[:10];p=10**pk[:,t].mean(1);o.append((kind,free,r['day'],float(q[0]),float(q[1]),float(p[E[:-1]>=14000].sum()/p.sum())))
    import pandas as pd;d=pd.DataFrame(o,columns='kind free day sperm dolphin high'.split());d['cut']=d.dolphin-d.sperm;d.to_csv(C/'t1.csv',index=False);print(d.kind.value_counts().to_dict(),'days',d.groupby('kind').day.nunique().to_dict());g={k:v for k,v in d.groupby('kind')}
    for nm,a,b,c in(('dolphin v sperm whale, dolphin minus sperm','dolphin','whale','cut'),('dolphin v unmarked, dolphin','dolphin','none','dolphin'),('sperm whale v unmarked, sperm','whale','none','sperm'),('rival, dolphin v sperm whale, high share','dolphin','whale','high')):u,v=g[a],g[b];ds=[x for x in set(u.day)&set(v.day) if min((u.day==x).sum(),(v.day==x).sum())>=5];print(f'{nm}: AUC {auc(u[c],v[c]):.3f}, without ping {auc(u[u.free==1][c],v[v.free==1][c]):.3f}, inside days (mean of {len(ds)}) {np.mean([auc(u[u.day==x][c],v[v.day==x][c]) for x in ds]):.3f}')
    cut={k:float(np.quantile(g['whale'][k],.98)) for k in('cut','high')};json.dump(cut,open(H/'cuts.json','w'));print('cuts keeping 98% of sperm whale stretches',cut,'dolphin stretches refused',{k:round(float((g['dolphin'][k]>v).mean()),3) for k,v in cut.items()})
if __name__=='__main__':
    a=sys.argv[1:];dict(pics=lambda:pics(int(a[1])),train=train,t1=t1)[a[0]]()
