"""bearing differences by recorder, what my extra whales are, and correlations across the two programs. usage: extras.py whales-2.csv"""
import sys,os,io,contextlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,itertools,score
f=sys.argv[1]; M=pd.read_csv(f.replace('.csv','-match.csv')); W=pd.read_csv(f); D=lambda a,b:(np.asarray(a,float)-np.asarray(b,float)+180)%360-180
smp=pd.read_csv('sample.csv'); q=M.md.notna(); M['db']=D(M.mb,M.bearing)
for d,g in M[q].groupby('deployment'): m=g.db.median(); print(d,'bearing difference: middle %+.1f, after taking it off within 3 deg %.0f%%, within 5 %.0f%%'%(m,100*np.mean(np.abs(g.db-m)<3),100*np.mean(np.abs(g.db-m)<5)))
x=M[q]; r=x.db-x.groupby('deployment').db.transform('median'); print('all: within 3 deg after the turn is set to the middle: %.0f%%, within 5: %.0f%%'%(100*np.mean(np.abs(r)<3),100*np.mean(np.abs(r)<5))); far=x.range>1500; print('  whales farther than 1.5 km %.0f%% (n %d), nearer %.0f%% (n %d)'%(100*np.mean(np.abs(r[far])<3),far.sum(),100*np.mean(np.abs(r[~far])<3),(~far).sum()))
# extra whales
import re
W['b']=np.nan
for l in open('second-run.txt'):
    a=re.match(r'(\w+) turn: mirror (-?1), ([+-]\d+) deg',l)
    if a: i=W.deployment==a[1]; W.loc[i,'b']=(int(a[2])*W.bearing[i]+int(a[3])+180)%360-180
got=set(M.mi.dropna().astype(int)); E=W[W.enter].copy(); E['known']=E.index.isin(got); E=E.merge(smp[['deployment','file','group']],on=['deployment','file']).assign(idx=E.index); T={k:g for k,g in M.groupby(['deployment','file'])}; G={k:g for k,g in E.groupby(['deployment','file'])}; kind=[]
for r in E.itertuples():
    if r.known: kind.append('in table'); continue
    k=(r.deployment,r.file); t=T.get(k); o=G[k]; o=o[(o.idx!=r.idx)&(np.abs(D(o.b,r.b))<8)]
    if t is not None and (np.abs(D(t.bearing,r.b))<8).any(): kind.append('table whale within 8 deg')
    elif len(o): kind.append('another of mine within 8 deg')
    else: kind.append('new direction')
E['kind']=kind; print(pd.crosstab(E.group,E.kind)); print(E.groupby('kind')[['n','range','depth','misfit','elev']].median().round(1)); print(E.groupby('kind').apply(lambda g:pd.Series(dict(minutes=((g.t1-g.t0)/60).median(),misfit_abs=g.misfit.abs().median(),rate=(g.n/(g.t1-g.t0)).median()))).round(2))
E.to_csv('extras-2.csv',index=False)
print('table whales in the 70 recordings',(M.group=='pairs').sum(),'; my full whales a recording',len(E[E.group=='pairs'])/70)
# across programs
A=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv'); mine=E.assign(bearing=E.b)[['deployment','file','depth','range','bearing']].reset_index(drop=True)
S=M[q&(M.group=='pairs')].reset_index(drop=True); S['rt']=score.usual(S[['deployment','file','depth','range','bearing']],A); S['rm']=score.usual(S.assign(depth=S.md,range=S.mr,bearing=S.mb)[['deployment','file','depth','range','bearing']],mine); S['day']=S.deployment.str[:3]+S.file.str[:8]
P=[(S.day[i],i,j) for _,g in S.groupby(['deployment','file']) for i,j in itertools.combinations(g.index,2) if abs(D(S.bearing[i],S.bearing[j]))>=15]; d,I,J=map(np.array,zip(*P)); I=I.astype(int);J=J.astype(int); u,k=np.unique(d,return_inverse=True); rng=np.random.default_rng(1)
def c(a,b,w):
    i,j=np.r_[I,J],np.r_[J,I]; w=np.r_[w,w]; x,y=S[a].values[i],S[b].values[j]; x=x-np.average(x,weights=w); y=y-np.average(y,weights=w); return np.average(x*y,weights=w),np.average(x*x,weights=w),np.average(y*y,weights=w)
def st(w): tt=c('rt','rt',w); mm=c('rm','rm',w); tm=c('rt','rm',w); i=np.r_[I,J]; ww=np.r_[w,w]; x,y=S.rt.values[i],S.rm.values[i]; same=np.average((x-np.average(x,weights=ww))*(y-np.average(y,weights=ww)),weights=ww); return tt[0]/tt[1],mm[0]/mm[1],tm[0]/np.sqrt(tm[1]*tm[2]),tm[0]/same,tt[0]**.5*np.sign(tt[0]),tm[0]/tt[0]
o=np.array(st(np.ones(len(I)))); bs=np.array([st(np.bincount(rng.integers(len(u),size=len(u)),minlength=len(u))[k]+1e-9) for _ in range(1500)]); lo,hi=np.nanpercentile(bs,[2.5,97.5],axis=0)
for n,a,b,e in zip(('both depths from the table','both depths mine','one from the table, the other mine','the same, free of independent errors (cov across / cov of the same whale)','shared spread in m','covariance across programs / inside the table'),o,lo,hi): print(f'{n}: {a:+.2f} ({b:+.2f} to {e:+.2f})')
print(len(I),'pairs',len(u),'days; the same whale in the two programs, r of what is left',round(np.corrcoef(S.rt,S.rm)[0,1],2),'spread table %.0f mine %.0f difference %.0f m'%(S.rt.std(),S.rm.std(),(S.rm-S.rt).std()))
