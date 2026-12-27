"""PLAN3 part two, scored by the locked rule. python gulf_judge.py WORKERS"""
import sys,re;from multiprocessing import Pool;from fp import *
win=.8;hop=round(win/32/HOP)
def init():
    global y,U
    d,C,S=tags();y=(d.vertical_ms>.2).to_numpy();U,_=prints(np.stack([draw(c,s,win) for c,s in zip(C,S)]),200)
def one(z):
    T=[np.array(t) for t in z['calls']];b=os.path.basename(z['path'])
    m=re.search(r'(20\d{6})T\d{6}',b) or re.search(r'(?<!\d)(\d{6})[-_]?\d{6}(?!\d)',b) or re.search(r'-(\d{6})-',b);day=m[1][-6:] if m else {'22apr2007':'070422','17apr2007':'070417'}[re.search(r's(\d\dapr2007)',b)[1]]
    if not T:return dict(day=day,rows=[])
    i=sf.info(z['path']);t0=3600 if z['kind']=='reef' else 0;x,sr=sf.read(z['path'],start=int(t0*i.samplerate),frames=int((z['s']+4)*i.samplerate),dtype='float32',always_2d=True);x=np.ascontiguousarray(x[:,0]);E=levels(x,sr)
    at=np.array([min(len(E)-32*hop-1,max(0,round((t[0]-t0-1.3*win/32)/HOP))) for t in T],np.int64);im=np.empty((len(T),1024),np.float32);G.images(ptr(E),N(len(E)),ptr(at),N(len(at)),I(hop),I(1),ptr(im));a,_=prints(im,200)
    r=np.argsort(-jac(a,U),1)[:,:15];p=(y[r].sum(1)+.4)/16
    return dict(day=day,rows=[dict(kind=z['kind'],path=z['path'],day=day,t=float(t[0]),n=len(t),five=float(t[4]-t[0]) if len(t)>4 else np.nan,chance=float(q),clicks=' '.join(f'{v:.4f}' for v in t)) for t,q in zip(T,p)])
if __name__=='__main__':
    S=[json.loads(l) for l in open(H/'gulf_found.jsonl')]
    with Pool(int(sys.argv[1]),init,maxtasksperchild=40) as q:R_=q.map(one,S,chunksize=4)
    A=pd.DataFrame([r for o in R_ for r in o['rows']]);A['use']=A.n.between(4,12);A['fast']=A.five<.5;A['high']=A.chance>=.9;A['said']=A.use&A.high&A.fast;A.to_csv(H/'gulf_calls.csv',index=False)
    F=pd.DataFrame([dict(kind=z['kind'],path=z['path'],day=o['day'],s=z['s']) for z,o in zip(S,R_)]);F.to_csv(H/'gulf_files.csv',index=False);hrs=F.groupby('kind').s.sum()/3600
    A=A[A.use];K=('gulf','dolphins','reef');print(pd.DataFrame({k:dict(files=(F.kind==k).sum(),days=F[F.kind==k].day.nunique(),hours=hrs[k],calls=len(g),fast=g.fast.sum(),chance90=g.high.sum(),said=g.said.sum(),share=g.said.mean(),per_hour=g.said.sum()/hrs[k],files_said=g[g.said].path.nunique(),days_said=g[g.said].day.nunique(),said_of_fast=g.said.sum()/max(1,g.fast.sum())) for k in K for g in [A[A.kind==k]]}).round(4).to_string())
    rng=np.random.default_rng(0);D={}
    for k in K:
        g=A[A.kind==k].groupby('day').said.agg(['sum','size']).reindex(sorted(F[F.kind==k].day.unique()),fill_value=0).to_numpy();i=rng.integers(0,len(g),(10000,len(g)));D[k]=g[i,0].sum(1)/np.maximum(1,g[i,1].sum(1))
    ok=[]
    for k in K[1:]:
        q=np.percentile(D['gulf']-D[k],[2.5,97.5]);v=A[A.kind=='gulf'].said.mean()-A[A.kind==k].said.mean();ok.append(q[0]>0);print('gulf minus',k,round(v,4),'95%',q.round(4))
    print('RULE','PASS' if all(ok) else 'FAIL')
    rng=np.random.default_rng(0);P=[]
    for grp in(['gulf'],['dolphins','reef']):
        g=A[A.said&A.kind.isin(grp)];g=g.iloc[rng.permutation(len(g))].drop_duplicates('path').head(40);P.append(g)
    P=pd.concat(P);P=P.iloc[rng.permutation(len(P))].reset_index(drop=True);P.to_csv(H/'look_key.csv',index=False);print('for the look by eye',len(P))
