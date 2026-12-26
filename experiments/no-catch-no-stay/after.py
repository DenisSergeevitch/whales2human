"""After the score, exploratory: why ascents are not at risk, the row one minute earlier taken apart,
power at the real spread, both seas together, and the forecast gain that a real link would give."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import sys, numpy as np
from multiprocessing import Pool
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import score
from score import load, fit, forecast, H, show
import gate, model
def gain(z,ok):
    f=io.StringIO()
    with contextlib.redirect_stdout(f): forecast(z,ok)
    return float(f.getvalue().split('gain of the cue ')[1].split()[0])
def one(a):
    sea,hr,s=a; rng=np.random.default_rng(5*10**6+s); S=gate.SEA[sea]; u,A,G,R=model.world(S,rng,hr=hr)
    j=np.array([rng.choice(np.flatnonzero(S['u']==x)) for x in u]); d=gate.PA[sea][j]; pad=lambda x,v:np.pad(x,((0,0),(0,max(0,H-x.shape[1]))),constant_values=v)[:,:H]
    z=dict(u=u,A=A,G=pad(G,-1),R=pad(R,0),d=pad(d,0)); z['F']=gate.feats(z['d']); return gain(z,(z['G']>=0)&(z['d']>=100))
if __name__=='__main__':
    from scipy import stats
    r=[]
    for sea in 'ND':
        z=load(sea); ok=z['ok']&(z['rc']>0); n=len(z['A']); t=np.maximum(z['A']-2,0); I=np.arange(n)
        nob=z['G'][I,t]<0; sh=~nob&(z['d'][I,t]<100); si=~nob&~sh&~ok[I,t]
        print(sea,f'{n} ascents: {nob.sum()} before any buzz, {sh.sum()} from above 100 m, {si.sum()} already silent, {n-(nob|sh|si).sum()} at risk')
        b,se,p,df=fit(z,ok=ok); r.append((b,se)); q=stats.t.ppf(.975,df)
        print(f'  standard error {se:.3f}; at this spread a link is found in: '+', '.join(f'x{h} {stats.t.sf(q-np.log(h)/se,df):.0%}' for h in (1.5,2,3)))
        rise=np.array([z['F'][3][i,t[i]]*100 for i in I if ok[i,t[i]]]); print(f'  had risen 10 m or more in the three minutes before the forecast: {(rise<=-10).mean():.0%} of the ascents at risk')
        dm=np.array([z['d'][i,:z['A'][i]+1].max() for i in I]); f=z['d'][I,z['A']]/dm; k=ok[I,t]; print(f'  last climb starts from less than 80% of the deepest point: {(f[k]<.8).sum()} of {k.sum()}, less than 60%: {(f[k]<.6).sum()}')
        for new in ((None,0,1) if sea=='N' else (None,)):
            y=load(sea,new) if new is not None else z; o=y['ok']&(y['rc']>0); G=y['G']; lab={None:'all',0:'old dates',1:'new dates'}[new]
            # cue known at A-3, everything else at A-2
            G1=np.c_[np.full(len(G),-1),G[:,:-1]]
            show(f'{lab}: only the buzzes read one minute earlier',fit(y,cue=(G1>=3)*1.,ok=o&(G1>=0)))
            X=((G>=3)*1.)[...,None]; from model import wide
            show(f'{lab}: one minute earlier, cue and clock only',wide(y['u'],y['A'],X,o,3)[:4])
    for lab,kw in (('without new dives after a sonar experiment',dict(before=True)),('  the same, new dates alone',dict(before=True,new=1)),('nor after other sonar or killer or pilot whales',dict(before=True,quiet=True))):
        y=load('N',**kw); o=y['ok']&(y['rc']>0); show(lab,fit(y,ok=o)); print(f"      {len(y['A'])} dives, {(o[np.arange(len(y['A'])),np.maximum(y['A']-2,0)]).sum()} at risk")
        if lab[0]=='w': show('  the same, one minute earlier',fit(y,ok=o,guard=3))
    b,se=np.array(r).T; w=1/se**2; m=(b*w).sum()/w.sum(); s=w.sum()**-.5
    print(f'both seas, weighted by precision: hazard x{np.exp(m):.2f} ({np.exp(m-1.96*s):.2f} to {np.exp(m+1.96*s):.2f})')
    with Pool(4) as P:
        for sea in 'ND':
            z=load(sea); g0=gain(z,z['ok']&(z['rc']>0))
            for hr in (1,2):
                g=np.array(P.map(one,[(sea,hr,s) for s in range(300)],chunksize=10)); print(f'{sea} made-up link x{hr}: forecast gain, middle {np.median(g):+.5f}, 90% of worlds {np.quantile(g,.05):+.5f} to {np.quantile(g,.95):+.5f}, at or below the real one ({g0:+.5f}) {np.mean(g<=g0):.0%}',flush=True)
