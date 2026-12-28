"""Beams of the four hydrophones on the sound after the click. beams.py power|real PART PARTS. power never reads sound later than 225 ms after a click."""
import sys, json, numpy as np
from energy import *; from testd import load, dbl
ARM={'VAC2018-510':(.494,.485,.493),'VAC2019-510':(.472,.502,.497)}; CS=1500.
def phones(n): x,y,u=ARM[n]; return np.array([[0,0,u],[x,0,0],[0,0,0],[0,y,0]])
def unit(az,el): az,el=np.radians(az),np.radians(el); return np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
RING=[unit(a,0) for a in range(0,360,15)]; MAP=[(e,a) for e in range(-75,90,15) if e for a in range(0,360,15)]
def beam(Y,f,r,u):      # Y (clicks,4,freq): advance of hydrophone h by r.u/c is taken back
    return (Y*np.exp(-2j*np.pi*f*(r@u)[:,None]/CS)[None]).mean(1)
def energy(z):          # 2 ms sums every 0.5 ms along the last axis
    cs=np.cumsum(np.pad(z.astype('f8')**2,((0,0),(17,16))),1); return ((cs[:,32:]-cs[:,:-32])/32)[:,::STEP]
def work(r,y,step,m0,g2,rng):
    lo=int(.208*FS); hi=int((.225 if step=='power' else .42)*FS); k=np.array(r['k']); k=k[(k>lo+100)&(k<y.shape[1]-hi-200)]; w=np.stack([y[:,i-lo:i+hi] for i in k]); n=w.shape[2]; nf=next_fast_len(n+64); f=np.fft.rfftfreq(nf,1/FS)[:]; ph=phones(r['recorder']); b,h=r['bearing'],r['height']; toward=unit(b,h)
    dirs=[unit(0,90)]+RING+[unit(0,-90),toward]; out={}
    def run(Y,dirs,base=None):
        res=[np.median((energy(irfft(Y[:,j],nf,axis=1)[:,:n]) if j<4 else 0) ,0) for j in range(4)]; omni=np.median(sum(energy(irfft(Y[:,j],nf,axis=1)[:,:n]) for j in range(4))/4,0)
        return np.array([omni]+[np.median(energy(irfft(beam(Y,f,ph,u),nf,axis=1)[:,:n]),0) for u in dirs])
    Y=rfft(w,nf,axis=2)
    if step=='real': return dict(real=run(Y,dirs+[unit(a,e) for e,a in MAP]))
    out['none']=run(Y,dirs)
    P=np.zeros(nf); q=m0; P[:len(q)]=q; P=rfft(P); off=rng.uniform(-.007,.007); jit=rng.uniform(-.0005,.0005,len(k)); az=rng.uniform(0,360)
    amp=np.sqrt(g2)*np.sqrt((w[:,2,lo-20:lo+100]**2).sum(1)/(q**2).sum())                       # strength of each click's own energy on hydrophone 3
    for name,u in dict(up=unit(0,90),up80=unit(az,80),caller=toward,below=unit(0,-90)).items():
        d=(lo/FS+.150-24/FS+off+jit)[:,None,None]-(ph@u)[None,:,None]/CS                          # hydrophone h hears it r.u/c earlier
        out[name]=run(Y+amp[:,None,None]*P[None,None]*np.exp(-2j*np.pi*f[None,None]*d),dirs)
    return out
if __name__=='__main__':
    step,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R,E,Q,M=load('fresh'); G2={'VAC2018-510':2.89e-5*26/3.89,'VAC2019-510':6.20e-5*26/3.66}
    use=[i for i,r in enumerate(R) if dbl(r)][part::parts]; res={}
    for i in use:
        r=R[i]; y=sound(r); d=work(r,y,step,M[i][2],G2[r['recorder']],np.random.default_rng(100+i))
        for a,v in d.items(): res[f'{i}.{a}']=v
    np.savez(T/f'beams-{step}-{part}.npz',**res); print(step,part,len(use))
