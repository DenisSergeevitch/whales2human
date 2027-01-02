"""Shared timing offsets versus independent offsets. See offset-plan.md."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import lcm
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import phase
import numpy as np


MS = panel.T//1000


@dataclass
class Curve:
    day: int
    step: int
    knots: np.ndarray
    gain: np.ndarray

    def value(self,d):
        return self.gain[np.searchsorted(self.knots,d%self.step,side='right')-1]

    def bounded(self,b):
        permitted = (self.knots<=b)|(self.knots>=self.step-b)
        return min(self.value(-b),self.gain[permitted].min())


def curve(matrices,f,step,day):
    """For increasing offset, transfer events from the lower to the upper side."""
    n,m = f.shape
    order = np.argsort(f,kind='stable')
    rows = np.arange(n)
    c = matrices[rows[:,None,None],order[:,:,None],order[:,None,:]]
    gains = []
    for k in range(m+1):
        listed = np.trace(c,axis1=-2,axis2=-1)
        if k:
            listed -= c[:,:k,:k].sum(axis=(1,2))/k
        if k<m:
            listed -= c[:,k:,k:].sum(axis=(1,2))/(m-k)
        gains.append(listed/(n*m))
    gains = np.asarray(gains).T
    initial = gains[rows,(f < step//2).sum(axis=1)].sum()
    ticks = ((step//2-np.sort(f,axis=1))%step).ravel()
    changes = -np.diff(gains,axis=1).ravel()
    dates,group = np.unique(ticks,return_inverse=True)
    total = np.bincount(group,weights=changes)
    assert abs(total.sum())<1e-10
    # The value at zero already includes all ties there.
    knots = np.r_[0,dates[dates>0]]
    levels = initial+np.r_[0,np.cumsum(total[dates>0])]
    return Curve(day,step,knots,levels)


def family(curves):
    span = lcm(*(c.step for c in curves))
    events = np.unique(np.concatenate([c.knots+block for c in curves
                                       for block in range(0,span,c.step)]))
    days = sorted({c.day for c in curves})
    frequency = Counter(c.day for c in curves)
    dates = {d:i for i,d in enumerate(days)}
    by_rate = {h:np.zeros((len(days),len(events))) for h in {c.step for c in curves}}
    separate = np.zeros(len(days))
    for c in curves:
        i = dates[c.day]
        by_rate[c.step][i] += c.value(events)/frequency[c.day]
        separate[i] += c.gain.min()/frequency[c.day]
    joint = sum(by_rate.values())
    def evaluate(matrix):
        total = matrix.sum(axis=0)
        return np.r_[total.min()/len(days),
                     [(total-row).min()/(len(days)-1) for row in matrix]]
    return np.array([evaluate(joint),sum(evaluate(x) for x in by_rate.values()),
                     evaluate(separate[:,None])])


def artificial():
    rng = np.random.default_rng(4282)
    functions,direct = [],[]
    for day,step in enumerate((8,10,10)):
        f = rng.integers(step,size=(3,5))
        f[0,0] = f[0,1] = step//2
        c = rng.normal(size=(3,5,5))
        fitted = curve(c,f,step,day)
        observed = []
        for tick in range(40):
            # Directly group actual rounded integers, independent of phase formula.
            near = (f+tick+step//2)//step
            value = 0
            for z,label in zip(c,near):
                for key in set(label):
                    index = np.flatnonzero(label==key)
                    value += phase.brute(z[np.ix_(index,index)])[0]
            observed.append(value/f.size)
            assert abs(observed[-1]-fitted.value(tick)) < 1e-11
        for b in range(6):
            expected = min(observed[i%40] for i in range(-b,b+1))
            assert abs(fitted.bounded(b)-expected) < 1e-11
        functions.append(fitted)
        direct.append(np.array(observed))
    x,y,z = direct
    expected = ((x+y+z).min(),x.min()+(y+z).min(),x.min()+y.min()+z.min())
    assert np.allclose(family(functions)[:,0],np.array(expected)/3,atol=1e-11,rtol=0)
    print('integer offset checks',3*40,'including ties, rate groups and common phases')


def report(name,curves):
    scores = family(curves)
    assert np.all(scores[0] >= scores[1]-1e-10)
    assert np.all(scores[1] >= scores[2]-1e-10)
    days = Counter(c.day for c in curves)
    budgets = np.array([sum(c.bounded(b*MS)/days[c.day] for c in curves)/len(days)
                        for b in range(51)])
    assert abs(budgets[-1]-scores[2,0])<1e-9 and np.diff(budgets).max()<1e-10
    print(name,'common, by rate, by view',*(f'{v:.7f}' for v in scores[:,0]))
    print('date deletion ranges',*(f'{v:.7f}' for a in scores[:,1:] for v in (a.min(),a.max())))
    print('bounded',*(f'{budgets[b]:.7f}' for b in (0,1,2,5,10,20,50)),
          'first nonpositive',next((i for i,f in enumerate(budgets) if f<=0),'none'))


def main():
    args = panel.arguments()
    artificial()
    dataset,_ = panel.panels(args)
    curves = defaultdict(list)
    for p in dataset:
        cell,f = phase.retained(p)
        records = panel.readings(p,args.folder) if args.folder else phase.extra(p)
        for key,data in records:
            c = phase.matrices(p,data,cell,f)
            function = curve(c,f,p.step,p.day)
            earlier = phase.sweep(c,f,p.step)
            assert np.allclose([function.value(0),function.gain.min(),function.gain.max()],
                               earlier[2:5],atol=1e-9,rtol=0)
            curves[key].append(function)
    print('bounds in ms 0 1 2 5 10 20 50')
    for key,items in curves.items():
        report(key,items)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
