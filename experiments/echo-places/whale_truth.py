"""TEST part (600 s to the end): places from direct arrivals at four buoys only. No echo is looked at. Links places into tracks."""
import sys,pickle;from whale_look import clicks;from whale_place import *
from concurrent.futures import ProcessPoolExecutor
SP=__import__('os').environ.get('ECHO_DATA','data')+'/'
def job(a):
    w,x=a;B=buoys(w+15);G,D=grid(B);return w,0,fix(x,B,G,D)
def tracks(R,gap=60,vmax=4.):
    """nearest earlier fix within gap s and vmax m/s plus its own error; returns list of lists of (w,k)"""
    T=[]
    for w,s,O in R:
        for k,o in enumerate(O):
            if np.hypot(*o['sd'][:2])>=100:continue
            best=None
            for t in T:
                w0,k0,q0,s0=t[-1]
                if w0==w or w-w0>gap:continue
                d=np.hypot(*(o['q'][:2]-q0[:2]))
                if d<vmax*(w-w0)+60+s0 and(best is None or d<best[0]):best=(d,t)
            e=(w,k,o['q'],float(np.hypot(*o['sd'][:2])))
            if best:best[1].append(e)
            else:T.append([e])
    return T
if __name__=='__main__':
    with h5py.File(F,'r') as f:N={r:f['recorders'][r]['channels'][next(iter(f['recorders'][r]['channels']))].shape[0]/FS if 0 else next(iter(f['recorders'][r]['channels'].values())).shape[0]/1e5 for r in RR}
    end=int(min(N.values()));print('seconds per buoy',N)
    with ProcessPoolExecutor(8) as p:
        K=list(p.map(clicks,[(r,s) for r in RR for s in range(600,end-20,20)]));X=np.array([(int('ABCD'.index(q[0][-1])),t,h) for q in K for t,h in zip(q[3],q[4]) if h>9])
        J=[(w,[X[(X[:,0]==k)&(X[:,1]>=w)&(X[:,1]<w+31)].copy() for k in range(4)]) for w in range(600,end-31,15)];R=list(p.map(job,J))
    pickle.dump(R,open(SP+'truth.pkl','wb'));m=buoys(900).mean(0);T=tracks(R)
    print('windows',len(R),'fixes',sum(len(o) for _,_,o in R),'tracks',len(T))
    for t in T:
        if len(t)>=2:print(len(t),f'{t[0][0]}-{t[-1][0]}s',(t[0][2][:2]-m).round().tolist(),'->',(t[-1][2][:2]-m).round().tolist(),'z',round(np.median([e[2][2] for e in t])),'usable (n>=15, on 30 s grid)',sum(1 for e in t if e[0]%30==0 and dict((a,c) for a,b,c in R)[e[0]][e[1]]['n']>=15))
    P=pickle.load(open(SP+'fix.pkl','rb'));print('practice tracks',[len(t) for t in tracks([x for x in P if not x[1]])])
