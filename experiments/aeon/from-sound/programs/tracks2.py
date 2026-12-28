"""second version, after looking up far.py: the rules that the text leaves open, one at a time and together. my own clicks, array and vertical.
A steady interval: consecutive arrivals in the beam (closer than 0.12 s count once), 0.35 to 2 s, less than a fifth from the one before; ten a window, twelve clicks; link less than 3 degrees, one window may be missing; five windows.
usage: tracks2.py out files.csv dst steady(0/1) link(3/6)"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth']
import numpy as np,pandas as pd,calib,track,beams
T_=lambda a:(np.asarray(a)+180)%360-180
def nsteady(t):
    t=np.sort(t); t=t[np.r_[True,np.diff(t)>.12]]; i=np.diff(t)
    if len(i)<2: return 0
    ok=(i>.35)&(i<2); return int((ok[1:]&ok[:-1]&(np.abs(np.diff(i))<.2*i[1:])).sum())
def whales(t,az,u,dur,strict,link):
    if not strict: ok=beams.steady(t,u,.35,2.,.15,np.cos(np.radians(4.))); t,az=t[ok],az[ok]
    G=np.arange(-180.,180.); S=[]
    for a in np.arange(0,dur-60+1,30.):
        m=(t>=a)&(t<a+60); x,tt=az[m],t[m]
        if m.sum()<12: continue
        n=(np.abs(T_(x[:,None]-G))<3).sum(0)
        while n.max()>=12:
            g=G[n.argmax()]; k=np.abs(T_(x-g))<3
            if not strict or nsteady(tt[k])>=10: S.append((a+30,g+np.median(T_(x[k]-g)),int(k.sum())))
            n[np.abs(T_(G-g))<6]=0
    O=[]
    for s,b,n in S:
        for w in O:
            if 0<s-w[-1][0]<=60 and abs(T_(b-w[-1][1]))<link: w.append((s,w[-1][1]+float(T_(b-w[-1][1])),n)); break
        else: O.append([(s,b,n)])
    return [w for w in O if len(w)>=5]
if __name__=='__main__':
    out,files,dst,strict,link=sys.argv[1:6]; D=pd.read_csv(files); R=[]
    for dep,h in D.groupby('deployment'):
        L=[(r.file,r.recording,np.load(f'{out}/{dep}-{r.file}.npz')) for r in h.itertuples()]; S,_,_=calib.shape([(a,z) for a,_,z in L]); U=[]
        for _,_,z in L: g=(z['res']<25e-6)&(z['cen']<4600)&(z['snr']>15); u,nn=track.direc(z['d'][g],S); u=u[np.abs(nn-1)<.1]; U.append(u[np.random.default_rng(0).permutation(len(u))[:2000]])
        up=beams.ring(np.concatenate(U))
        for f,rec,z in L:
            g=(z['res']<25e-6)&(z['cen']<4600)&(z['snr']>15.1); u,nn=track.direc(z['d'][g],S); k=np.abs(nn-1)<.12; t,u=z['t'][g][k],u[k]; az,el=track.angles(u,up)
            for w,q in enumerate(whales(t,az,u,float(z['dur']),int(strict),float(link))): R+=[(dep,rec,w,int(c),float(T_(b)),n) for c,b,n in q]
    T=pd.DataFrame(R,columns='deployment recording whale second bearing n'.split()); T.to_csv(dst,index=False); print(dst,len(T),'steps',T.groupby(['recording','whale']).ngroups,'whales in',T.recording.nunique(),'recordings')
