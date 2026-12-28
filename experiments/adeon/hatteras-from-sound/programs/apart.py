"""after the first score. (1) the frozen turn slope again, for noise that comes from elsewhere than the whales of the pairs; (2) the score without tracks that lie on a source of noise (a ship can beat steadily): ours, the page's, the common pairs. usage: apart.py stem"""
import sys,glob; sys.path.insert(0,'work'); import numpy as np,pandas as pd,score,noise_sum_f as f
s=sys.argv[1]; A=pd.concat([pd.read_csv(x) for x in sorted(glob.glob(s+'-na-?.csv'))]); P=pd.read_csv(s+'-pairs.csv'); N=pd.read_csv(s+'-noise.csv'); H=pd.read_csv(s+'-match.csv')
inp=set(zip(P.recording,P.a))|set(zip(P.recording,P.b)); B=A[[(r,w) in inp for r,w in zip(A.recording,A.whale)]]; m=B.groupby(['recording','band']).off.min(); N=N.assign(off=[m.get((r,b),np.nan) for r,b in zip(N.recording,N.band)])
for lo,hi in ((0,181),(0,15),(15,181),(30,181)):
    q=N[(N.error<.5)&(N.off>=lo)&(N.off<hi)].sort_values('error').drop_duplicates('recording'); g=q.assign(kw=q.whales,kn=q.noise)
    if len(g)<6: print(lo,hi,len(g),'recordings: too few'); continue
    st=(g.kw.abs()>.4)&(g.kn.abs()+2*g.error<.5*g.kw.abs()); b=f.boot(g); print(f'noise {lo} to {hi} degrees from the nearest whale of a pair: {len(g)} recordings, {g.day.nunique()} days, slope {f.f(g.kw.values,g.kn.values):+.2f} ({b[0]:+.2f} to {b[1]:+.2f}); surely less than half as fast in {st.sum()} of {(g.kw.abs()>.4).sum()} on {g[st].day.nunique()} days')
for bands,name in ((['low','mid'],'40 to 400 Hz'),(['low','mid','high'],'40 to 900 Hz')):
    on=A[A.band.isin(bands)&(A.off<15)]; on=set(zip(on.recording,on.whale)); al=A[A.band.isin(bands)]; print(f'{name}: {len(on)} of {al.groupby(["recording","whale"]).ngroups} tracks with a noise direction lie within 15 degrees of it (8% by chance)')
    bad=lambda D:np.array([(r,a) in on or (r,b) in on for r,a,b in zip(D.recording,D.a,D.b)]); score.line('  ours, without them',P[~bad(P)],True); score.line('  ours, with one of them',P[bad(P)])
    M={(r,w):x for r,w,x,k in zip(H.recording,H.whale,H.mine,H.found) if k}; T=pd.read_csv(s+'-theirs.csv'); b=np.array([(r,M.get((r,x))) in on or (r,M.get((r,y))) in on for r,x,y in zip(T.recording,T.a,T.b)]); score.line("  the page's, without them",T[~b],True); score.line("  the page's, with one of them",T[b])
    C=pd.read_csv(s+'-common.csv'); score.line('  common pairs, our bearings, without them',C[~bad(C)],True)
