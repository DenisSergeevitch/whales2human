"""Additional two-path stress cases away from the original grid."""
from pathlib import Path
import sys
import numpy as np
from detector import extract, detect
from echo import review
from echo_study import clips, switch, score, report
from study import write


def splice(x,k,samples):
    if samples < 0:
        return np.concatenate([x[:k],x[k-samples:]])
    return np.concatenate([x[:k],np.zeros(samples,dtype=x.dtype),x[k:]])


def challenge(root, version="track"):
    for i,pair,lag,a,b in clips(root):
        ap,na = extract(a)
        cut = (max(0,-lag)+min(len(b)//60,na-lag))//2
        for delay in (83.5,137.25):
            d = round(delay*60)
            y = np.zeros_like(b)
            y[d:] = -b[:-d]
            early, late = (b+.22*y)/1.22, (y+.22*b)/1.22
            # A smoothly lengthening delay with polarity inversion.
            t = np.arange(len(b))
            moving = -np.interp(t-d-np.linspace(0,120,len(b)),t,b,left=0).astype(np.float32)
            e,l = (b+.22*moving)/1.22, (moving+.22*b)/1.22
            for sign in (1,-1):
                z = switch(early,late,cut,3) if sign==1 else switch(late,early,cut,3)
                change = switch(e,l,cut,3) if sign==1 else switch(l,e,cut,3)
                for name,signal,net,delta in [
                    ('inverted',z,sign*delay,0),
                    ('opposite',z,sign*delay,-sign*300),
                    ('cancel',z,sign*delay,-sign*delay),
                    ('stable',early,0,sign*delay),
                    ('moving',change,None,0)]:
                    x = splice(signal,cut*60,round(delta*60)) if delta else signal
                    bp,nb = extract(x)
                    base = detect(ap,bp,na,nb)
                    result = review(a,x,base,version)
                    yield score(pair,name,cut+lag,delay,.22,net,delta,base,result)


if __name__=="__main__":
    rows = list(challenge(Path(sys.argv[1]), *sys.argv[3:]))
    write(rows, Path(sys.argv[2]))
    report(rows)
