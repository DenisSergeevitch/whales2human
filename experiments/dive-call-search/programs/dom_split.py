"""Dominica split by source: hits of the full scan, and several decoy draws. python dom_split.py DRAWS WORKERS"""
import sys,pickle;from multiprocessing import Pool;from seascan import *
SRC=lambda p:'CETI remote' if '/remote/' in p else 'May 2018 tags' if '/s04/' in p else 'S07 clips' if '/s07_' in p else 'mono clips' if re.search(r'/dswp_\d',p) else 'stereo clips'
def bank_seed(seed):
    d,C,S=tags();k,B0=bank();A,_=prints(np.stack([draw(c,z,WIN) for c,z in zip(C,S)]),KEEP);rg=np.random.default_rng(seed);o=[]
    for i in k:
        u,_=prints(np.stack([draw(c,S[i],WIN) for c in decoys(C[i],60,rg)]),KEEP);m=jac(u,A).max(1);ok=np.flatnonzero(m<=.45);o.append(u[ok[0] if len(ok) else int(m.argmin())])
    return np.concatenate([A[k],np.stack(o)])
def job(a):
    import seascan;seascan.BK=np.ascontiguousarray(BANK[a[0]]);z=seascan.one(('dominica',a[1]));return a[0],a[1],z.get('s',0),[h for h in z.get('hits',[]) if max(h[1],h[2])>=.55]
def init(b):
    global BANK;BANK=b
if __name__=='__main__':
    n,w=int(sys.argv[1]),int(sys.argv[2]);BANK=[bank_seed(s) for s in range(n)];assert (BANK[0]==bank()[1]).all(),'seed 0 must be the scan'
    F=[p for k,p in files() if k=='dominica'];print(pd.Series([SRC(p) for p in F]).value_counts().to_dict())
    with Pool(w,init,(BANK,)) as q:r=q.map(job,[(s,p) for s in range(n) for p in F],chunksize=8)
    J=pd.read_csv(H/'judge_calls.csv');own=set(J[(J.truth=='clips')&(J.down.astype(str)=='True')].file);c=pd.read_csv(H.parent/'dominica-remine/clean_calls.csv');mk={f:np.array([float(v.split()[0]) for v in g]) for f,g in c.groupby('file').clicks_s};o=[]
    for s,p,d,h in r:
        b=os.path.basename(p);src='S07 clips that patterns came from' if b in own else SRC(p);at=[b in mk and np.abs(mk[b]-(q[0]+1.3*WIN/32)).min()<=.05 for q in h]
        for f in(.55,.6,.65,.7):o.append((src,s,f,b,d,sum(q[1]>q[2] and q[1]>=f for q in h),sum(q[1]<=q[2] and q[2]>=f for q in h),sum(q[1]>q[2] and q[1]>=f and z for q,z in zip(h,at)),sum(q[1]<=q[2] and q[2]>=f and z for q,z in zip(h,at))))
    T=pd.DataFrame(o,columns='source draw similarity_from file s diving_call_wins decoy_wins wins_at_marked_call decoy_at_marked_call'.split());T.to_csv(H/'dom_split.csv',index=False)
    g=T.groupby(['source','draw','similarity_from']).agg(recordings=('file','nunique'),hours=('s',lambda v:round(v.sum()/3600,3)),**{k:(k,'sum') for k in T.columns[5:]}).reset_index();g.to_csv(H/'dominica.csv',index=False)
    for f in(.55,.6,.65,.7):
        print('similarity',f)
        for k,q in g[g.similarity_from==f].groupby('source'):
            w,e=q.diving_call_wins.to_numpy(),q.decoy_wins.to_numpy();print(f'  {k:34s} {q.hours.iloc[0]:.2f} h wins {w.min()}-{w.max()} decoys {e.min()}-{e.max()} real by draw',[round(1-b/a,2) if a else None for a,b in zip(w,e)],'at marked call',q.wins_at_marked_call.tolist(),'decoy',q.decoy_at_marked_call.tolist())
    X=T[(T.source=='CETI remote')&(T.similarity_from==.55)].copy();X['day']=X.file.str.extract(r'(CETI\d\d-\d+)')[0];X=X.groupby('day')[['diving_call_wins','decoy_wins']].sum()/n;rg=np.random.default_rng(0);v=X.to_numpy();z=v[rg.integers(0,len(v),(5000,len(v)))].sum(1);print('CETI days',len(v),'ratio, mean of draws',round(v[:,0].sum()/v[:,1].sum(),2),'days redrawn',np.percentile(z[:,0]/z[:,1],[2.5,97.5]).round(2))
