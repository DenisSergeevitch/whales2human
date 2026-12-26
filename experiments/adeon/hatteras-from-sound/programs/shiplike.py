"""after the first score: do the tracks that lie on a source of noise beat like a machine? A propeller keeps its interval for minutes, a whale does not. For each track the median interval of each window of 60 s; its relative change from window to window. usage: shiplike.py stem"""
import sys,glob; sys.path.insert(0,'work'); import numpy as np,pandas as pd
s=sys.argv[1]; Z=np.load(s+'-trains.npz'); T=pd.read_csv(s+'-tracks.csv.gz'); A=pd.concat([pd.read_csv(x) for x in sorted(glob.glob(s+'-na-?.csv'))]); A=A[A.band!='high']; on=set(zip(A[A.off<15].recording,A[A.off<15].whale)); has=set(zip(A.recording,A.whale)); H=pd.read_csv(s+'-match.csv'); sc=set(zip(H[H.found&H.scored].recording,H[H.found&H.scored].mine)); R=[]
for (r,w),g in T.groupby(['recording','whale']):
    t=np.sort(Z[f'{r}|{w}'][:,0]); M=[];U=[]
    for c in g.second[::2]:
        x=t[(t>=c-30)&(t<c+30)]; x=x[np.r_[True,np.diff(x)>.12]] if len(x) else x; d=np.diff(x); k=(d[1:]>.3)&(d[1:]<2)&(np.abs(d[1:]-d[:-1])<.2*d[:-1])
        if k.sum()>=8: M.append(np.median(d[1:][k])); U.append(np.median(np.abs(d[1:][k]/M[-1]-1)))
    if len(M)>=2: M=np.array(M); R.append((r,w,np.median(M),M.std()/M.mean(),np.median(U),len(t)/((g.second.max()-g.second.min()+60)/60),'on noise' if (r,w) in on else 'elsewhere' if (r,w) in has else 'no direction',(r,w) in sc))
R=pd.DataFrame(R,columns='recording whale interval slow fast rate group scored'.split()); R.to_csv(s+'-shiplike.csv',index=False)
for n,g in list(R.groupby('group'))+[('scored, '+n,g) for n,g in R[R.scored].groupby('group')]: print(f'{n}: {len(g)} tracks; interval {g.interval.median():.2f} s; it changes by (standard deviation of windows) {g.slow.median():.1%} in the middle, under 1% in {(g.slow<.01).sum()}, under 2% in {(g.slow<.02).sum()}; within a window {g.fast.median():.1%}')
