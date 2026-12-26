"""What can an ideal decision learn from a specified odds change?"""
from hashlib import sha256
from itertools import product
from math import exp, fsum, log, pi, sqrt
from pathlib import Path
import runpy
from statistics import NormalDist
import sys

import numpy as np


source = Path(__file__).with_name('listener_cycle.py')
digest = 'b3ab601da08136cbd0405ed74a8dc684dc67f43024e127afb9d06eff305b682f'
if not __debug__ or source.is_symlink() or sha256(source.read_bytes()).hexdigest()!=digest:
    raise ValueError('Check flags and script version')
api = runpy.run_path(str(source))
expit, train, make = (api[k] for k in ('expit','train','make'))


def reject(p,q):
    # Bins in descending order of the test statistic, randomize in the last bin.
    k = np.searchsorted(np.cumsum(p),.05)
    fraction = (.05-fsum(p[:k]))/p[k]
    assert -1e-10<=fraction<=1+1e-10
    return fsum(q[:k])+fraction*q[k],k


def optimum(z,d,m,step=.0001):
    w = d*log(m)
    p,q = expit(z),expit(z+w)
    rounded = np.rint(w/step).astype(int)
    # Integrate the two distributions at the original probabilities.
    mass = np.ones((2,1))
    first = 0
    for a,b,n in zip(p,q,rounded):
        k = mass.shape[1]
        updated = np.zeros((2,k+abs(n)))
        j = max(-n,0)
        updated[:,j:j+k] += mass*np.array([[1-a],[1-b]])
        updated[:,j+n:j+n+k] += mass*np.array([[a],[b]])
        first -= j
        mass = updated
    assert np.max(abs(mass.sum(axis=1)-1))<1e-12
    attained,i = reject(*mass[:,::-1])
    center = (first+mass.shape[1]-1-i)*step-(np.logaddexp(0,z+w)-np.logaddexp(0,z)).sum()
    delta = w-step*rounded
    # Any replaced mass has null probability at most .05. All rejected
    # outcomes have LR at least low and all accepted outcomes at most high.
    low = exp(center+np.minimum(delta,0.).sum())
    high = exp(center+np.maximum(delta,0.).sum())
    upper = min(1.,attained+.05*(high-low))
    if len(d)<=15:
        out = np.array(list(product([0,1],repeat=len(d))))
        order = np.argsort(-(out@w))
        dist = [np.where(out[order],v,1-v).prod(axis=1) for v in (p,q)]
        exact,_ = reject(*dist)
        assert attained-1e-11<=exact<=upper+1e-11
        return float(exact),float(exact)
    return float(attained),float(upper)


def fixed(panels,mode,which):
    x,y,a = make(panels,api['TRAIN'],mode)
    u,v,(day,bout,c,e,d,_) = make(panels,api[which],mode)
    beta = train(x,y)
    slope = train(a[4,:,None],y,x@beta,False)[0]
    z = u@beta
    active = c*e>0
    delta = 1000*(api['loss'](z,v)-api['loss'](z+slope*d,v))
    derivative = d*(v-expit(z))
    print(mode,which,'fit',len(y),sum(y),int(a[2]@a[3]),'slope',round(float(slope),8))
    print('eval',len(v),sum(v),'active',sum(active),sum(v[active]),'squared d',round(float(d@d),6))
    for label,groups in [('date',day),('bout',bout),('tick',np.zeros(len(v)))]:
        print(label,'gain per 1000, derivative per tick',
              *(round(float(api['means'](vec,groups).mean()),9) for vec in (delta,derivative)))
    if mode=='clean' and which=='TEST':
        api['describe'](api['TRAIN'],(x,y,a))
        api['describe'](api[which],make(panels,api[which],mode))
        print('date gains',api['means'](delta,day).round(8))
        print('largest bout hit count',max(sum(v[active & (bout==k)]) for k in set(bout)))
    pick = []
    for group in np.unique(bout[active]):
        ix = np.flatnonzero(active & (bout==group))
        pick.append(ix[np.argmax(abs(d[ix]))])
    for ix in [np.flatnonzero(active),np.array(pick)]:
        for m in (2,4,10):
            lo,hi = optimum(z[ix],d[ix],m)
            print('fixed clocks, multiplier, power bracket',len(ix),m,'%.8f %.8f'%(lo,hi))


def coverage(root,panels,mode):
    """Retrospective labelling stress. Change targets, never rebuild histories."""
    from csv import DictReader
    from collections import defaultdict
    from bisect import bisect_left
    rows,bad,_ = api['inputs'](root)
    raw = api['checked'](root/'S19A/retagged.csv',api['TABLE'])
    rec = {i:r['REC'] for i,r in enumerate(DictReader(raw.decode().splitlines()),2)}
    s,step = api['S'],api['STEP']
    edge, ongoing = [],[]
    for tag in api['TEST']:
        by_rec = defaultdict(list)
        previous = {}
        for t,line,wearer,marks in sorted(rows[tag]):
            if mode=='clean' and line in bad:
                continue
            by_rec[rec[line]].append(t)
            if wearer:
                assert t not in previous
                previous[t] = rec[line]
        for tick,*_ in panels[tag,mode]:
            series = by_rec[previous[tick.previous]]
            j = bisect_left(series,tick.now+step)
            edge.append(j==len(series) or series[j]>tick.now+10*s)
            ongoing.append(tick.history[20]>0)
    x,y,a = make(panels,api['TRAIN'],mode)
    u,v,(day,bout,c,e,d,_) = make(panels,api['TEST'],mode)
    beta = train(x,y)
    slope = train(a[4,:,None],y,x@beta,False)[0]
    z = u@beta
    delta = api['loss'](z,v)-api['loss'](z+slope*d,v)
    active = c*e>0
    edge = np.array(edge)
    free = edge & (v==0)
    if mode=='main':
        assert sum(edge)==948 and sum(free)==926 and sum(ongoing)==186
    print(mode,'edge rows, active, active hits, recent own click rows, active with recent click',
          sum(edge),sum(edge & active),sum(v[edge & active]),sum(ongoing),sum(ongoing & active))
    change = np.where(free,slope*d,0.)
    def gain(x):
        return round(float(1000*api['means'](x,day).mean()),9)
    print('fixed-prediction range per 1000',gain(delta+np.minimum(change,0.)),
          gain(delta+np.maximum(change,0.)))
    for subset in (~edge,~np.array(ongoing)):
        print('in subset, active, hits, equal-date gain on represented clocks',
              sum(subset),sum(subset & active),sum(v[subset & active]),
              round(float(1000*api['means'](delta[subset],day[subset]).mean()),9))


def prospective():
    normal = NormalDist()
    c = sqrt(2*pi)/4
    def limit(m,budget):
        return normal.cdf(normal.inv_cdf(.05)+c*log(m)*sqrt(budget))
    def kl(a,b):
        return a*log(a/b)+(1-a)*log((1-a)/(1-b))
    for m in (2,4,10):
        need = ((normal.inv_cdf(.8)-normal.inv_cdf(.05))/(c*log(m)))**2
        print('multiplier, cap 10, minimum cap for 80%, required mean under alt and null',
              m,'%.7f %.7f %.7f %.7f'%(limit(m,10),need,8*kl(.8,.05)/log(m)**2,
                                         8*kl(.05,.8)/log(m)**2))
    assert 1/6>limit(2,1)
    assert 128/147>limit(2,7)
    print('counterexamples, limits at cap 1 and 7',limit(2,1),limit(2,7))


if __name__=='__main__':
    rng = np.random.default_rng(411)
    for n in (4,8,11):
        for j in range(10):
            optimum(rng.normal(size=n),rng.normal(size=n),2,.002)
    print('30 small cases checked by enumeration')
    prospective()
    data = api['prepare'](Path(sys.argv[1]))
    for mode in ('clean','main'):
        coverage(Path(sys.argv[1]),data,mode)
        for panel in ('TEST','OTHER'):
            fixed(data,mode,panel)
