"""Estimate a moving echo delay from opposite folds of transient seconds."""
import numpy as np
from noise_core import HIGH,LOW,crosscheck,decide,events,vote


def profile(frame, h):
    # All dot products with a centred template, both directions.
    energy = np.sum(h*h)
    dot = np.correlate(frame,h,'valid')
    def sums(x):
        s=np.cumsum(np.r_[0.,x])
        return s[len(h):]-s[:-len(h)]
    den = np.maximum(0.,sums(frame*frame)-sums(frame)**2/len(h))
    gain=dot/energy
    strength=np.minimum(1.,dot**2/(energy*np.maximum(den,1e-24)))
    curves=[]
    for polarity in (1,-1):
        keep = (polarity*gain>=.05)&(polarity*gain<=.90)
        z = np.where(keep,strength,0.)
        curves.append(np.maximum(z[HIGH+LOW:],z[HIGH-LOW::-1]))
    return np.array(curves,dtype=np.float32)


def fit(curves,times):
    best=0.
    model=None
    for p in (0,1):
        for slope in range(-240,241,4):
            scores = np.zeros(curves.shape[-1])
            for row,shift in zip(curves[:,p],np.rint(times*slope).astype(int)):
                if shift>0:
                    scores[:-shift] += row[shift:]
                else:
                    scores[-shift:] += row[:len(row)+shift]
            k=int(scores.argmax())
            if scores[k]>best:
                best=float(scores[k])
                model=p,slope,k
    return model if best>=.08*len(times) else None


def moving(x):
    first=crosscheck(x)
    if first['state'] in ('switch','stable') or first['checked']<6:
        return first
    samples=list(events(x))
    times=np.array([(t+.5)*60000/len(x)-.5 for t,f,h in samples])
    curves=np.stack([profile(f,h) for t,f,h in samples])
    fits=[fit(curves[p::2],times[p::2]) for p in (0,1)]
    if None in fits:
        return first
    (p,s,k),(q,u,j)=fits
    if p!=q or abs(s-u)>12 or abs(k-j)>4:
        return first
    votes=[]
    for n,(t,f,h) in enumerate(samples):
        _,slope,center=fits[1-n%2]
        pred=center+round(slope*times[n])
        low,high=max(0,pred-3),min(curves.shape[-1],pred+4)
        if low>=high:
            continue
        peak=low+int(curves[n,p,low:high].argmax())
        v=vote(f,h,LOW+peak,1 if p==0 else -1)
        if v:
            votes.append((t,v))
    result=decide(votes,len(samples))
    if result['state']!='switch':
        return first
    mid=(result['last_pre_s']+result['first_post_end_s'])/2
    delay=LOW+(k+j)/2+(s+u)/2*(mid*60000/len(x)-.5)
    return dict(result,train=first['train'],checked=len(samples),votes=len(votes),
                effect_ms=result['direction']*delay/60,method='track',
                centre_samples=LOW+(k+j)/2,change_samples=(s+u)/2)
