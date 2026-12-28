"""is one whale of a pair an echo or the second half of the other? From my own click times of both tracks.
echo: in windows of 30 s (five clicks or more in each) the largest share of the sparser train that follows the other at one lag, within 5 ms, |lag| up to 3 s, drifting up to 6 ms a second. A pair is told by the median of its windows.
half: number of steady intervals of both trains together over the number in the two apart.
Both are also taken with one train moved by 7, 11, 17, 23, 31 and 37 s, which breaks any tie but keeps both rhythms. echo if the share is 0.4 or more and 1.5 times the largest of the moved ones; half if together they have at least 1.0 times the steady intervals apart and 1.5 times the largest of the moved ones.
usage: twins.py test trains.npz [match.csv] | twins.py run trains.npz pairs.csv dst.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,pace
from numba import njit
@njit(cache=True)
def best(d,x,n):
    """largest number of lags d at times x on one line of width 5 ms; each click of the sparser train counts once"""
    m=0
    for k in range(-40,41):
        s=np.sort(d-k*.00015*x); j=0
        for i in range(len(s)):
            while s[i]-s[j]>.005: j+=1
            if i-j+1>m: m=i-j+1
    return min(m,n)
def share(a,b):
    o=[]; lo,hi=max(a[0],b[0]),min(a[-1],b[-1])
    for s in np.arange(lo,hi-29,30.):
        p=a[(a>=s-3)&(a<s+33)]; q=b[(b>=s)&(b<s+30)]; r=b[(b>=s-3)&(b<s+33)]; p0=a[(a>=s)&(a<s+30)]
        if len(p0)<5 or len(q)<5: continue
        if len(p0)<len(q): p,q=r,p0
        D=q[:,None]-p[None,:]; k=np.abs(D)<=3; x=np.broadcast_to(q[:,None]-s-15,D.shape)[k]; o.append(best(D[k],x,len(q))/len(q))
    return np.median(o) if o else np.nan
def half(a,b): n=lambda t:len(pace.intervals(t)[1]); return n(np.concatenate([a,b]))/max(n(a)+n(b),1)
def tie(a,b):
    a,b=pace.once(a),pace.once(b); lo,hi=max(a[0],b[0]),min(a[-1],b[-1]); a,b=a[(a>=lo)&(a<=hi)],b[(b>=lo)&(b<=hi)]
    if len(a)<10 or len(b)<10: return np.nan,np.nan,np.nan,np.nan
    mv=[np.sort(lo+(b-lo+m)%(hi-lo)) for m in (7,11,17,23,31,37)]; return share(a,b),max(share(a,m) for m in mv),half(a,b),max(half(a,m) for m in mv)
def told(e,em,h,hm): return 'echo' if e>=.4 and e>=1.5*em else 'half' if h>=1. and h>=1.5*hm else ''
if __name__=='__main__':
    K=np.load(sys.argv[2])
    if sys.argv[1]=='test':
        rng=np.random.default_rng(1); names=[k for k in K.files if len(K[k])>150]; names=[names[i] for i in rng.permutation(len(names))[:60]]; R=[]
        for i,k in enumerate(names):
            t=np.sort(K[k][:,0]); lag=rng.uniform(.15,2.5); e=t+lag+rng.uniform(-.004,.004)*(t-t[0])+rng.normal(0,.0007,len(t)); e=e[rng.random(len(e))<.6]; R.append(('planted echo',told(*tie(t,e))))
            o=pace.once(t); s=np.arange(len(o))%2==0; f=rng.random(len(o))<.1; R.append(('planted split, every second click',told(*tie(o[s^f],o[~(s^f)])))); s=rng.random(len(o))<.5; R.append(('planted split, by chance',told(*tie(o[s],o[~s])))); j=names[(i+1)%len(names)]
            R.append(('whales of two recordings',told(*tie(t,np.sort(K[j][:,0]))) if min(t[-1],K[j][:,0].max())-max(t[0],K[j][:,0].min())>60 else 'none'))
        print(pd.crosstab(*pd.DataFrame(R).T.values))
    else:
        P=pd.read_csv(sys.argv[3]); R=[(r.recording,r.a,r.b,*tie(np.sort(K[f'{r.recording}|{int(r.a)}'][:,0]),np.sort(K[f'{r.recording}|{int(r.b)}'][:,0]))) for r in P.itertuples()]; R=pd.DataFrame(R,columns='recording a b echo echo_moved half half_moved'.split()); R['told']=[told(*x) for x in R[['echo','echo_moved','half','half_moved']].values]; P.merge(R,on=['recording','a','b']).to_csv(sys.argv[4],index=False); print(sys.argv[4],len(R),'pairs',R.told.value_counts().to_dict(),'cannot be told',int(R.echo.isna().sum()))
