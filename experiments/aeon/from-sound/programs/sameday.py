"""partner replaced by a whale of the same recorder and day from another recording (@siriusfreak's check on the table), on my tracks and on the table cut to the same recordings. usage: sameday.py mine.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,course
g1=set(pd.read_csv('pairs-table.csv').recording); T=pd.read_csv('../../repo/experiments/aeon/inner-tracks.csv.gz'); T=T[T.tilt==0]; M=pd.read_csv(sys.argv[1]); M['station_day']=M.deployment+M.recording.str.extract(r'(\d{8})')[0]
def run(X,n):
    S=[]
    for (d,r,w),h in X.groupby(['station_day','recording','whale']): h=h.sort_values('second'); s,e,m=course.drift(h.second.values,h.bearing.values); S.append((d,r,w,np.clip(s/max(e,1e-6),-3,3),m%360))
    S=pd.DataFrame(S,columns='day rec w c m'.split()); ix={(a,b):i for i,(a,b) in enumerate(zip(S.rec,S.w))}; P=course.pairs(X[X.recording.isin(g1)]); a=np.array([ix[k] for k in zip(P.recording,P.a)]); b=np.array([ix[k] for k in zip(P.recording,P.b)]); c,m,day,rec=S.c.values,S.m.values,S.day.values,S.rec.values
    sw=lambda i,j:np.where((day==day[i])&(rec!=rec[i])&(np.abs((m-m[j]+180)%360-180)>=12))[0]; C=[(sw(i,j),sw(j,i)) for i,j in zip(a,b)]; ok=np.array([len(x)+len(y)>0 for x,y in C]); a,b=a[ok],b[ok]; C=[q for q,o in zip(C,ok) if o]; v=lambda i,j:np.cos(np.radians(m[i]-m[j]))*c[i]*c[j]; q=v(a,b); rng=np.random.default_rng(6); R=[]
    for _ in range(2000):
        A,B=a.copy(),b.copy()
        for k,(x,y) in enumerate(C):
            if len(x) and (rng.random()<.5 or not len(y)): A[k]=rng.choice(x)
            else: B[k]=rng.choice(y)
        z=v(A,B); R.append(z.sum()/np.abs(z).sum())
    print(f'{n}: whole tracks {q.sum()/np.abs(q).sum():+.3f} on {ok.sum()} of {len(ok)} pairs; same day, other recording: middle {np.median(R):+.3f}, 95% of draws below {np.percentile(R,95):+.3f}, as high {np.mean(np.array(R)>=q.sum()/np.abs(q).sum()):.1%}',flush=True)
run(M,'my tracks'); run(T[T.recording.isin(M.recording)],'table, the same recordings'); run(T,'table, all recordings')
