"""click pace of every track, from the words of the plans: the middle of the steady intervals, 0.35 to 2 s long and within a fifth of the one before, at least 60 of them.
A whale is my own track (tracks.py or tracks2.py). Its clicks are those that lie within 3 degrees of its bearing, drawn as a straight line between its steps, from 30 s before the first step to 30 s after the last.
Clicks less than GAP seconds after a kept one belong to the same arrival. What GAP is and whether the earlier or the later interval is the measure is settled on recordings of the older recorders (dev_pace.py).
usage: pace.py out files.csv tracks.csv dst.csv [trains.npz]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../depth']
import numpy as np,pandas as pd,calib,track,beams
turn=lambda a:(np.asarray(a,float)+180)%360-180
GAP=.12; REL=.2; NEED=60; HALF=3.
def once(t,gap=GAP):
    """arrivals: a click that follows a kept one by less than gap is dropped"""
    o=[]
    for x in np.sort(t):
        if not o or x-o[-1]>=gap: o.append(x)
    return np.array(o)
def intervals(t,gap=GAP,rel=REL,by='before'):
    """steady intervals: (time of the closing click, length)"""
    t=once(t,gap); i=np.diff(t)
    if len(i)<2: return np.zeros(0),np.zeros(0)
    a,b=i[:-1],i[1:]; m=(a>.35)&(a<2)&(b>.35)&(b<2)&(np.abs(b-a)<rel*(a if by=='before' else b)); return t[2:][m],b[m]
def clicks(z,S,up,fit=.15,snr=0.):
    g=(z['res']<25e-6)&(z['cen']<4600)&(z['snr']>snr); u,nn=track.direc(z['d'][g],S); k=np.abs(nn-1)<fit; az,_=track.angles(u[k],up); return z['t'][g][k],az,z['snr'][g][k]
def train(t,az,s,b,half=HALF):
    """clicks of one track with steps at seconds s and bearings b"""
    b=np.degrees(np.unwrap(np.radians(b))); m=(t>=s[0]-30)&(t<=s[-1]+30); m[m]&=np.abs(turn(az[m]-np.interp(t[m],s,b)))<half; return m
def shape(out,h):
    L=[(r.file,r.recording,np.load(f'{out}/{r.deployment}-{r.file}.npz')) for r in h.itertuples() if os.path.exists(f'{out}/{r.deployment}-{r.file}.npz')]; S,sh,n=calib.shape([(a,z) for a,_,z in L]); U=[]
    for _,_,z in L: g=(z['res']<25e-6)&(z['cen']<4600)&(z['snr']>15); u,nn=track.direc(z['d'][g],S); u=u[np.abs(nn-1)<.1]; U.append(u[np.random.default_rng(0).permutation(len(u))[:2000]])
    return L,S,beams.ring(np.concatenate(U))
def run(out,files,tracks,fit=.15,snr=0.,each=None):
    D=pd.read_csv(files); M=pd.read_csv(tracks); R=[]; K={}
    for dep,h in D.groupby('deployment'):
        L,S,up=shape(out,h); m=M[M.deployment==dep]
        for f,rec,z in L:
            t,az,q=clicks(z,S,up,fit,snr)
            for w,g in m[m.recording==rec].groupby('whale'):
                g=g.sort_values('second'); c=train(t,az,g.second.values.astype(float),g.bearing.values); K[f'{rec}|{w}']=np.c_[t[c],q[c]]; when,iv=intervals(t[c]); half=(g.second.min()+g.second.max())/2
                R.append((dep,rec,w,g.second.min(),g.second.max(),float(turn(np.degrees(np.angle(np.exp(1j*np.radians(g.bearing)).mean())))),int(c.sum()),len(iv),np.median(iv) if len(iv)>=NEED else np.nan,np.median(iv[when<half]) if (when<half).sum()>=NEED/2 else np.nan,np.median(iv[when>=half]) if (when>=half).sum()>=NEED/2 else np.nan))
    return pd.DataFrame(R,columns='deployment recording whale start end bearing clicks steady pace early late'.split()),K
if __name__=='__main__':
    a=sys.argv; strict='strict' in os.path.basename(a[3]); P,K=run(a[1],a[2],a[3],*((.12,15.1) if strict else (.15,0.))); P.to_csv(a[4],index=False)
    if len(a)>5: np.savez_compressed(a[5],**K)
    print(a[4],len(P),'tracks,',P.pace.notna().sum(),'with a pace, middle',round(P.pace.median(),3))
