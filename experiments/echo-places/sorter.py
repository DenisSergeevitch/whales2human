"""Cleaner two-microphone click lists? Share of clicks that four buoys confirm, and how many are left. Development, used sound."""
from whale2 import *
L=pickle.load(open(CD+'jan11_pairs.pkl','rb'));R={w:O for w,_,O in pickle.load(open(CD+'jan11_truth.pkl','rb'))['R']};J=dict(pickle.load(open(CD+'jan11_truth.pkl','rb'))['J'])
def line(t,d):
    c=np.array([0,np.median(d)])
    for _ in range(4):
        w=1/(1+((d-c[0]*(t-t.mean())-c[1])/3e-4)**2);A=np.stack([t-t.mean(),np.ones(len(t))],1);c=np.linalg.lstsq(A*w[:,None]**.5,d*w**.5,rcond=None)[0];c[0]=np.clip(c[0],-1e-4,1e-4)
    return np.abs(d-c[0]*(t-t.mean())-c[1])
def loud(t,h,k=5):
    """how far a click's loudness is from its neighbours in the list, dB"""
    l=20*np.log10(h);return np.abs(l-np.array([np.median(l[max(0,i-k):i+k+1]) for i in range(len(l))]))
S={}
for l in L:
    a,b=l['a'],l['b'];T=l['T'];o=R[l['w']][l['k']];X=J[l['w']];ok=np.abs(T[:,a][:,None]-o['T'][:,a][None]).min(1)<5e-4
    ha=np.array([X[a][np.abs(X[a][:,1]-t).argmin(),2] for t in T[:,a]]);hb=np.array([X[b][np.abs(X[b][:,1]-t).argmin(),2] for t in T[:,b]]);e=line(T[:,a],T[:,b]-T[:,a]);s=np.minimum(ha,hb)
    for n,k in(('all, 2 ms',e<9),('line 1 ms',e<1e-3),('line .5 ms',e<5e-4),('line .3 ms',e<3e-4),('.5 ms, loudness 6 dB both',(e<5e-4)&(loud(T[:,a],ha)<6)&(loud(T[:,b],hb)<6)),('.5 ms, louder half',(e<5e-4)&(s>=np.median(s)))):S.setdefault(n,[]).append((ok[k].mean() if k.any() else 0,k.sum(),ok[k].sum()/max(ok.sum(),1)))
for n,v in S.items():v=np.array(v);print(f'{n:28} right {np.mean(v[:,0]):.2f} clicks left {np.median(v[:,1]):.0f}, under 8 in {(v[:,1]<8).sum()} of {len(v)}, right ones kept {v[:,2].mean():.2f}')
