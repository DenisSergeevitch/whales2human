"""PLAN3: detector finds, pattern judges. python judge.py"""
import sys,pickle;from fp import *
d,C,S=tags();y=(d.vertical_ms>.2).to_numpy();w=d.whale.to_numpy();day=d.tag.str.extract(r'(sw\d+)')[0].to_numpy();win=.8;hop=round(win/32/HOP);raw=R/'one-detector-high/raw';U,_=prints(np.stack([draw(c,s,win) for c,s in zip(C,S)]),200);f5=np.array([c[4] if len(c)>4 else np.nan for c in C])
grp=lambda v:np.where(np.isnan(v),2,np.where(v<.5,1,0));g0=grp(f5)
def chance(v,k):r=k[np.argsort(-jac(v,U[k]),1)[:,:15]];return (y[r].sum(1)+.4)/16
def rule(t,k):
    a=grp(np.array([x[4]-x[0] if len(x)>4 else np.nan for x in t]));return np.array([(y[k][g0[k]==z].sum()+.4)/((g0[k]==z).sum()+1) for z in a])
N1={o['file']:o for p in glob.glob(str(H.parent/'dominica-remine/parts/*.json')) for o in json.load(open(p))};c=pd.read_csv(H.parent/'dominica-remine/clean_calls.csv');c['t']=[np.array([float(v) for v in s.split()]) for s in c.clicks_s]
L=pd.read_csv(H/'tags2018.csv');L=L[L.state.isin(['deeper','not deeper'])];lab={(r.clip+'.flac',round(r.t,2)):r.state=='deeper' for r in L.itertuples()}
by={}
for i,x in enumerate(C):by.setdefault(len(x),[]).append(i)
def copy(t):
    k=by.get(len(t),[]);e=[np.abs(np.diff(C[i])-np.diff(t)).max() for i in k];return k[int(np.argmin(e))] if k and min(e)<.0005 else None
A=[];B_=[]
for f,g in c.groupby('file'):
    x,sr=sf.read(next(raw/q/f for q in('ext','s04','remote') if (raw/q/f).exists()),dtype='float32',always_2d=True);x=np.ascontiguousarray(x[:,0]);E=levels(x,sr);D=[np.array(t) for t in N1.get(f,{}).get('calls',[]) if len(t)>=3]
    def pics(T):
        at=np.array([max(0,round((t[0]-1.3*win/32)/HOP)) for t in T],np.int64);im=np.empty((len(T),1024),np.float32);G.images(ptr(E),N(len(E)),ptr(at),N(len(at)),I(hop),I(1),ptr(im));a,_=prints(im,200)
        q=[]
        for t in T:j=np.clip(np.round(t/HOP).astype(int),1,len(E)-2);q.append(draw(t-t[0],np.maximum(np.maximum(E[j-1],E[j]),E[j+1]),win))
        b,_=prints(np.stack(q),200);return a,b
    M=list(g.t);src=g.set.iloc[0];cp=[copy(t) if src=='clips' else None for t in M];k=np.arange(len(C))
    if any(i is not None for i in cp):i=next(i for i in cp if i is not None);k=np.flatnonzero((w!=w[i])&(day!=day[i]))
    pm=pics(M);em,e2,er=chance(pm[0],k),chance(pm[1],k),rule(M,k)
    if D:pd_=pics(D);dm,d2,dr=chance(pd_[0],k),chance(pd_[1],k),rule(D,k)
    used=set()
    for n,t in enumerate(M):
        best=None
        for j,q in enumerate(D):
            z=np.abs(t[:,None]-q[None])<=.02;a,b=z.any(1).mean(),z.any(0).mean()
            if a>=.6 and b>=.5 and (best is None or a+b>best[0]):best=(a+b,j)
        v=lab.get((f,round(t[0],2)));v=bool(y[cp[n]]) if cp[n] is not None else v;j=best[1] if best else None
        if best:used.add(j)
        A.append(dict(set=src,file=f,rec=g.rec.iloc[n],t=t[0],n=len(t),truth='clips' if cp[n] is not None else 'tags 2018' if v is not None else '',down=v,expert=em[n],expert2=e2[n],expert_rule=er[n],found=best is not None,exact=best is not None and best[0]==2 and len(D[j])==len(t),first_ms=(D[j][0]-t[0])*1000 if best else np.nan,det=dm[j] if best else np.nan,det2=d2[j] if best else np.nan,det_rule=dr[j] if best else np.nan))
    for j,q in enumerate(D):
        if j not in used:B_.append(dict(set=src,file=f,t=q[0],n=len(q),det=dm[j],det2=d2[j]))
A=pd.DataFrame(A);B_=pd.DataFrame(B_);A.to_csv(H/'judge_calls.csv',index=False);B_.to_csv(H/'judge_unmarked.csv',index=False)
T=A[A.truth!=''].copy();T['down']=T.down.astype(bool);print('with direction',len(T),'down',T.down.sum())
def show(nm,q):
    f=q[q.found];br=lambda k:((f[k]-f.down)**2).mean()
    print(f'\n{nm}: {len(q)} calls, {q.down.sum()} down | found {len(f)} ({f.exact.sum()} exactly), down found {f.down.sum()}, first click off by >20 ms {(f.first_ms.abs()>20).sum()}');print('  error on found calls: '+', '.join(f'{k} {br(k):.3f}' for k in('expert','det','expert2','det2','expert_rule','det_rule')),'| one guess',round(f.down.mean()*(1-f.down.mean()),3))
    for k in('expert','det','expert2','det2'):s=q if k.startswith('exp') else f;h=s[s[k]>=.9];print(f'  {k:8s} said 90%+: {len(h)}, down {h.down.sum()} ; share of all down calls {h.down.sum()/max(1,q.down.sum()):.0%}')
    print('  chances from detector times:',f.assign(said=pd.cut(f.det,[0,.1,.3,.7,.9-1e-9,1.01])).groupby('said',observed=False).agg(calls=('down','size'),said_mean=('det','mean'),down=('down','sum')).round(2).to_dict('index'))
show('ALL',T);show('clips, one whale',T[T.truth=='clips']);show('tags 2018',T[T.truth=='tags 2018']);show('23 May 2018 only',T[T.file.str.startswith('sw143')])
f=T[T.found];h=f[f.det>=.9];b=lambda k:((f[k]-f.down)**2).mean();r1=len(h)>=20 and h.down.mean()>=.9;r2=b('det')-b('expert')<=.03;r3=b('det')<b('det_rule');print('\nRULE 1',r1,f'({h.down.sum()} of {len(h)})','| 2',r2,round(b('det')-b('expert'),3),'| 3',r3,round(b('det')-b('det_rule'),3),'=> ','PASS' if r1 and r2 and r3 else 'FAIL')
print('\nall marked calls',len(A),'found',A.found.sum());h=A[A.expert>=.9];print('said 90%+ with expert times',len(h),'; found',h.found.sum(),'; still 90%+',(h.det>=.9).sum());q=A[A.found&(A.det>=.9)];print('said 90%+ with detector times',len(q),'; expert times said 90%+',(q.expert>=.9).sum(),', .5 to .9',((q.expert>=.5)&(q.expert<.9)).sum(),', under .5',(q.expert<.5).sum())
print(A.groupby('set').agg(calls=('n','size'),found=('found','mean'),exact=('exact','mean')).round(2));print('detections with no marked call',len(B_),'; said 90%+',(B_.det>=.9).sum(),B_[B_.det>=.9].set.value_counts().to_dict())
