"""A constant-speed source, no pauses, and no missed observations."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import argparse
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from direction import windows, vectors, retained, C3

PIN = 'b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec'
STARTS = (120.,103.,87.,71.)


def signal(radius, phase):
    e = phase + .5*np.arange(-180,180)
    x,y = radius-1.5*e,2*e
    t = 120 + e + (np.hypot(x,y)-radius)/1500
    return t,np.degrees(np.arctan2(y,x))


def study(ns,t,bearing):
    key = 'toy'
    z = {'t/toy':t, 'b/toy':bearing, 'h/toy':np.zeros(len(t)),
         'w/toy':np.full(len(t),-1), 'l/toy':np.full(len(t),16.)}
    row = dict(out='', seconds=540, first=250, last=251, bearing=90., height=0.)
    r = ns['Recording']('synthetic',key,z,[row])
    assert r.sealed
    out=[]
    for early,a in enumerate(STARTS):
        starts,fit = r.starts(410.,early)
        assert fit[0] and starts[0]==a
        values = r.steady(410.,early)[0]
        out.append((int(values[0]),int(values[1]),int(values[8])))
        assert values[7] == 0.
    return out


def evaluate(t,bearing,ns=None,verbose=False):
    estimates = []
    for a in STARTS:
        choices = list(windows(t,vectors(bearing,np.zeros(len(t))),a,caller=True))
        if len(choices)!=1:
            estimates.append((len(choices),0,0))
            continue
        w = choices[0]
        fixed = w.gap('fixed')
        assert w.gap('all') is None and t.max() > a+18
        n = []
        for lo in [a-10,a+2]:
            k = retained(w.t,(w.u@w.g > C3)&(w.t>=lo)&(w.t<lo+10))
            n.append(len(k))
        estimates.append((1,int(fixed is not None),int(min(n)>=4)))
        if verbose:
            angle = np.degrees(np.arctan2(w.g[1],w.g[0]))
            q = w.t[w.marks('fixed')]
            print(f'{a:3.0f} {angle:+.5f} {w.m:.6f} {q[-1]-a:+.5f}',
                  '-' if fixed is None else f'{fixed:+.5f}', *n)
    if ns:
        original = study(ns,t,bearing)
        if estimates != original:
            raise ValueError((estimates,original))
    return estimates


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,help='optional reviewed and hash-checked answer.py')
    args=p.parse_args()
    ns=None
    if args.source:
        if sha256(args.source.read_bytes()).hexdigest()!=PIN:
            raise ValueError('Wrong version')
        ns=run_path(str(args.source))
    t,b=signal(450,.25)
    print('360 arrivals, minimum and maximum gap',*(f'{x:.6f}' for x in (np.diff(t).min(),np.diff(t).max())))
    print('start / centre deg / pace / last in cone / gap starts / level counts before and after')
    base=evaluate(t,b,ns,True)
    fixed=evaluate(t,np.zeros_like(b),ns)
    print('central then earlier (eligible, gap, level)',base)
    print('stationary directions',fixed)
    if not (np.diff(t).max()<4. and base==[(1,1,1)]+[(1,0,1)]*3 and fixed==[(1,0,1)]*4):
        raise ValueError('Example failed')
    print('example passed')
    widest=0.
    for phase in [.05,.15,.25,.35,.45]:
        counts=Counter()
        for radius in range(300,701):
            t,b=signal(radius,phase)
            widest=max(widest,np.diff(t).max())
            results=evaluate(t,b,ns)
            if all(q[0]==1 for q in results):
                counts['eligible']+=1
                counts['only']+= [q[1] for q in results]==[1,0,0,0]
                counts['any']+=any(q[1] for q in results)
            counts['stationary']+=any(q[1] for q in evaluate(t,np.zeros_like(b),ns))
        print('phase',phase,'trials',401,'all eligible',counts['eligible'],'central only',counts['only'],
              'any flag',counts['any'],'stationary flags',counts['stationary'])
    print('grid maximum gap',f'{widest:.6f}')


if __name__ == '__main__':
    main()
