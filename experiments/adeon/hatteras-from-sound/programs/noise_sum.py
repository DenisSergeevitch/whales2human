import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,glob
A=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(sys.argv[1]+'-na-?.csv'))]); 
def f(x,y,w): c=np.arange(-3,3.01,.05); return c[np.argmin([np.abs(y-k*x-np.median(y-k*x)).sum() for k in c])]
def boot(B,n=1000):
    x,y,d=B.kw.values,B.kn.values,B.day.values; u=np.unique(d); I={k:np.flatnonzero(d==k) for k in u}; r=np.random.default_rng(1); q=[f(x[i],y[i],0) for i in (np.concatenate([I[k] for k in r.choice(u,len(u))]) for _ in range(n))]; return np.percentile(q,[2.5,97.5])
for emax in (.25,.5):
    B=A[(A.en<emax)&(A.ew<.4)]; one=B.sort_values('ew').drop_duplicates(['recording','band'])       # the best-measured whale of a recording
    for band in ('low','mid','high','best'):
        b=one[one.band==band] if band!='best' else one.sort_values('en').drop_duplicates('recording')
        if len(b)<8: continue
        print(f'noise error under {emax}, band {band}: {len(b)} recordings, {b.day.nunique()} days; slope %.2f (%.2f to %.2f)'%(f(b.kw.values,b.kn.values,0),*boot(b)),f'spread of drifts: whales {b.kw.std():.2f}, noise {b.kn.std():.2f}, middle |noise| {b.kn.abs().median():.2f}')
q=A[(A.ew<.3)&(A.kw.abs()>.4)]; g=q.sort_values('ew').drop_duplicates('recording').recording; Z=A[A.recording.isin(g)&(A.ew<.3)&(A.kw.abs()>.4)]
st=Z[(Z.kn.abs()+2*Z.en<.5*Z.kw.abs())]; print('recordings where a whale moves over 0.4 deg/min:',len(g),'; in which some band of the noise surely moves less than half as fast:',st.recording.nunique(),'on',st.day.nunique(),'days'); print(st.sort_values('strength',ascending=False).drop_duplicates('recording').round(2).to_string())
