"""table of the page against my whales. usage: compare.py whales.csv [mirror]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,score
from scipy.optimize import linear_sum_assignment
T=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv'); smp=pd.read_csv('sample.csv'); W=pd.concat([pd.read_csv(f) for f in sys.argv[1].split(',')],ignore_index=True)
D=lambda a,b:(np.asarray(a)-np.asarray(b)+180)%360-180
key=set(zip(smp.deployment,smp.file)); T=T[[k in key for k in zip(T.deployment,T.file)]].reset_index(drop=True); T['group']=T.merge(smp,on=['deployment','file'])['group'].values
W['b']=np.nan; turn={}
for dep,g in T.groupby('deployment'):
    best=None
    for m in (-1,1):
        for rot in np.arange(-180,180,1.):
            s=0
            for f,h in g.groupby('file'):
                w=W[(W.deployment==dep)&(W.file==f)]
                if len(w):
                    x=np.abs(D(h.bearing.values[:,None],m*w.bearing.values[None]+rot)); y=np.abs(np.log(h.range.values[:,None].clip(50)/w.range.values[None].clip(50))); s+=np.where((x<8)&(y<.5),1-x/8,0).max(1).sum()
            if best is None or s>best[0]: best=(s,m,rot)
        if m==-1: first=best
    turn[dep]=best; q=W.deployment==dep; W.loc[q,'b']=(best[1]*W.bearing[q]+best[2]+180)%360-180; print(dep,'turn: mirror %d, %+.0f deg, score %.1f of %d (mirror -1 alone %.1f)'%(best[1],best[2],best[0],len(g),first[0]))
def match(T,W,tol=6.,shift=False):
    T=T.copy()
    for c in ('mb','mr','md','mis','ment','mi'): T[c]=np.nan
    files={d:sorted(g.file.unique()) for d,g in T.groupby('deployment')}
    for (dep,f),h in T.groupby(['deployment','file']):
        f2=f
        if shift: L=files[dep]; f2=L[(L.index(f)+1)%len(L)]
        if shift and f2==f: continue
        w=W[(W.deployment==dep)&(W.file==f2)]
        if not len(w): continue
        x=np.abs(D(h.bearing.values[:,None],w.b.values[None])); y=np.abs(np.log(h.range.values[:,None].clip(50)/w.range.values[None].clip(50))); near=np.minimum(h.range.values[:,None],w.range.values[None])<300
        c=np.where(x<np.where(near,40,tol),y+x/60+.3*(~w.enter.values[None])*0,99.); i,j=linear_sum_assignment(c)
        for a,b in zip(i,j):
            if c[a,b]<99: q=h.index[a]; r=w.iloc[b]; T.loc[q,['mb','mr','md','mis','ment','mi']]=[r.b,r.range,r.depth,r.misfit,float(r.enter),float(w.index[b])]
    return T
def report(T,name):
    f=T.md.notna(); db=np.abs(D(T.mb,T.bearing))[f]; rr=(T.mr/T.range)[f]; dd=(T.md-T.depth)[f]
    print(f'{name}: table whales {len(T)}, found {f.sum()} ({f.mean():.0%}), of these as full whales {T.ment.sum():.0f}; bearing within 3 deg {np.mean(db<3):.0%}; range ratio {rr.median():.2f}, within 20% {np.mean(np.abs(rr-1)<.2):.0%}; depth diff middle {dd.median():+.0f}, |middle| {dd.abs().median():.0f} m, within 100 m {np.mean(dd.abs()<=100):.0%}, r {np.corrcoef(T.md[f],T.depth[f])[0,1]:.2f}')
if __name__=='__main__':
    M=match(T,W); report(M,'ALL')
    for k,g in M.groupby('group'): report(g,k)
    for k,g in M.groupby('deployment'): report(g,k)
    C=match(T,W,shift=True); report(C,'CHANCE (my whales of the next recording)')
    M.to_csv(sys.argv[1].split(',')[0].replace('.csv','-match.csv'),index=False)
    E=W[W.enter]; got=set(M.mi.dropna().astype(int)); extra=E[~E.index.isin(got)]
    G=E.merge(smp[['deployment','file','group']],on=['deployment','file']); X=extra.merge(smp[['deployment','file','group']],on=['deployment','file'])
    print('my full whales by group',G.groupby('group').size().to_dict(),'not in the table',X.groupby('group').size().to_dict())
    print('--- published table, sampled pair recordings, usual from whole table'); 
    A=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv'); P=set(zip(*smp[smp.group=='pairs'][['deployment','file']].values.T)); pk=lambda q:q[[k in P for k in zip(q.deployment,q.file)]]
    score.score(pk(A),ref=A)
    print('--- the same, only whales I found'); score.score(pk(M[M.md.notna()])[['deployment','file','depth','range','bearing']],ref=A)
    mine=E.assign(bearing=E.b)[['deployment','file','depth','range','bearing']].reset_index(drop=True)
    print('--- my whales alone, usual from my whales'); score.score(pk(mine),ref=mine)
    print('--- my whales, usual from the table'); score.score(pk(mine),ref=A)
    F=M[M.md.notna()]; F=F.assign(depth=F.md,range=F.mr,bearing=F.mb)[['deployment','file','depth','range','bearing']]; print('--- table whales with my depth and place, usual from my whales'); score.score(pk(F),ref=mine)
