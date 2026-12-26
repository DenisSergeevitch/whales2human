import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,glob,score,noise_sum_f as f
A=pd.concat([pd.read_csv(x) for x in sorted(glob.glob(sys.argv[1]+'-na-?.csv'))]); X=pd.read_csv(sys.argv[1]+'-match.csv'); got=set(zip(X[X.found].recording,X[X.found].mine))
A['theirs']=[(r,w) in got for r,w in zip(A.recording,A.whale)]
for b,g in A[A.en<.5].groupby('band'): print(b,'distance between noise and track (deg): share of tracks per 20 degrees',np.round(np.histogram(g.off,np.arange(0,181,20))[0]/len(g),2),len(g))
A['near']=A.off<15; B=A[A.en<.5].sort_values('en').drop_duplicates(['recording','whale'])
for n,g in (('noise within 15 degrees of the track',B[B.near]),('noise 30 degrees or more away',B[B.off>=30])):
    h=g[g.ew<.4].sort_values('ew').drop_duplicates('recording'); print(n,len(g),'tracks; slope of noise on track',round(f.f(h.kw.values,h.kn.values),2),f.boot(h),len(h),'recordings;',h.day.nunique(),'days; in their table',round(g.theirs.mean(),2))
