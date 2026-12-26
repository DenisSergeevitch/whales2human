"""recount.py FOLDER : the main numbers from the tables of evidence/output alone (pandas, numpy, scipy). Written by the critic, shares no code with score3.py"""
import sys,numpy as np,pandas as pd
O=sys.argv[1]; S=dict(dtype=dict(recorder=str)); M=pd.read_csv(O+'/mixes.csv.gz',**S); T=pd.read_csv(O+'/tracks.csv.gz',**S); W=pd.read_csv(O+'/whales.csv'); pc=lambda b:100*np.expm1(b)
print(len(M),'mixes',M.lone.nunique(),'lone',M.host.nunique(),'hosts',len(T),'tracks',W.interval.notna().sum(),'whales in',W.recording.nunique(),'recordings; sum by recorder',W[W.interval.notna()].recording.str[:7].value_counts().to_dict())
W=W[W.interval.notna()]; W['y']=np.log(W.interval); known=W.groupby('recording').y.first(); T['y']=np.log(T.interval); T['o']=T.which.str.replace(r'\d+$','',regex=True); T['even']=T.uneven<.10; W['even']=W.uneven<.10
M['w']=1/M.groupby(['lone','group']).host.transform('size'); M['known']=M.lone.map(known)
def slope(r,x,y,w):
    d=pd.DataFrame(dict(r=r,x=x,y=y,w=w),dtype=object).astype(dict(x=float,y=float,w=float)); s=d.groupby('r').w.transform('sum'); x=d.x-(d.x*d.w).groupby(d.r).transform('sum')/s; y=d.y-(d.y*d.w).groupby(d.r).transform('sum')/s; return (d.w*x*y).sum()/(d.w*x*x).sum()
def run(even,recs=('384','705')):
    m=M[M.recorder.isin(recs)].set_index(['recorder','mix']); t=T[T.recorder.isin(recs)&(T.even if even else True)]; w=W[W.even] if even else W; n=t.groupby(['recorder','mix']).size(); npl=t[t.o=='planted'].groupby(['recorder','mix']).size(); m['others']=n.sub(npl,fill_value=0).reindex(m.index).fillna(0); m['before']=m.host.map(w.groupby('recording').size()).fillna(0); m['hm']=m.host.map(w.groupby('recording').y.mean())
    t=t.join(m[['w','known','hm','before']],on=['recorder','mix']); t['x']=np.log2(t.groupby(['recorder','mix']).y.transform('size')); q=t[t.o!='host']; p=t[t.o=='planted']; f=slope(m.index.get_level_values(0).values,np.log2(1+m.others.values),m.known.values,m.w.values); s=lambda d,y,w=None:slope(d.recorder.values,d.x.values,y.values,(d.w if w is None else w).values)
    allq=s(q,q.y); a1=s(p,p.y); a0=s(p,p.known); no=q.o=='none'; o=q.y.where(~no|q.hm.isna(),q.y-q.hm+q.known); h=q.y.where(~no|q.hm.isna(),q.hm); wt=q.w.where(~no,q.w/(1+q.before)); f2=slope(m.index.get_level_values(0).values,np.log2(1+m.before.values),m.known.values,m.w.values)
    ev=s(t,t.y); hw=m.reset_index().merge(w[['recording','y']],left_on='host',right_on='recording'); mm=m.reset_index(); R=np.r_[hw.recorder,mm.recorder]; b=slope(R,np.log2(1+np.r_[hw.before,mm.before]),np.r_[hw.y,mm.known],np.r_[hw.w,mm.w])
    x0=np.log2(1+q.before); bm=slope(q.recorder.values,x0.values,q.y.values,q.w.values)-f2
    print('even' if even else 'all',recs,'planned %+.2f | a %+.2f | which %+.2f | no whale %+.2f | against own host %+.2f | mean of host %+.2f | weight %+.2f | every %+.2f before %+.2f difference %+.2f | count before %+.2f | finder/before %+.2f | only planted %+.2f'%tuple(map(pc,(allq-f,a1-a0,a0-f,allq-a1,s(q,o)-f,s(q,h)-f,s(q,q.y,wt)-f,ev,b,ev-b,bm,allq-f2,a1-f))))
run(False); run(True); run(False,('384',)); run(False,('705',))
C=pd.read_csv(O+'/crowds.csv.gz',**S); K=pd.read_csv(O+'/crowd-tracks.csv.gz',**S); K['y']=np.log(K.interval); from scipy.stats import t as tt
print(len(C),'crowds',len({n for m in C.members for n in m.split()}),'whales')
for arm in ('lot','close'):
    c=C[C.companions==arm]
    for even in (False,True):
        v=[]
        for _,g in c.groupby(['recorder','fold']):
            k=[np.log([float(z) for z in s.split()]) for s in g.intervals_alone]; w=np.where(g.others.astype(str)=='0',12.,1.); P=(np.concatenate([np.full(len(q),np.log2(len(q))) for q in k]),np.concatenate(k),np.concatenate([np.full(len(q),u) for q,u in zip(k,w)])); q=K[(K.uneven<.10)|(not even)].merge(g[['recorder','crowd']].assign(w=w),on=['recorder','crowd']); q['x']=np.log2(q.groupby(['recorder','crowd']).y.transform('size')); one=lambda x:np.zeros(len(x))
            v.append(pc(slope(one(q),q.x.values,q.y.values,q.w.values)-slope(one(P[0]),*P)))
        v=np.array(v); h=tt.ppf(.5+.9833/2,len(v)-1)*v.std(ddof=1)/len(v)**.5; print(arm,'even' if even else 'all','%+.2f (%+.2f to %+.2f)'%(v.mean(),v.mean()-h,v.mean()+h))
E=pd.read_csv(O+'/empty.csv.gz',**S); Z=pd.read_csv(O+'/empty-tracks.csv.gz',**S); e=E.merge(Z[Z.which=='none'].groupby(['recorder','mix']).size().rename('n'),how='left',on=['recorder','mix']).fillna(dict(n=0)); p=M.merge(T[T.which=='none'].groupby(['recorder','mix']).size().rename('n'),how='left',on=['recorder','mix']).fillna(dict(n=0)); a=e.groupby('host').n.mean(); b=p.groupby('host').n.mean().reindex(a.index); print('whale-free %.3f planted %.3f ratio %.2f, %d hosts'%(a.mean(),b.mean(),a.mean()/b.mean(),len(a)))
