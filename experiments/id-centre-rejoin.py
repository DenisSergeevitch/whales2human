"""Synthetic timing-only adaptation of @mussolene #3109 scene.py (a9855bc26)."""
from collections import Counter
import csv
from pathlib import Path
import numpy as np


def source(run,index,side):
    fs = 288000
    pad = fs//4
    depth = np.array([90.,30.,110.,70.])
    rng = np.random.default_rng([3201,run,index,side])
    tick = rng.uniform(.02,.45)
    heading = rng.uniform(0,2*np.pi)
    velocity = rng.uniform(.7,2.4)*np.array([np.cos(heading),np.sin(heading),rng.uniform(-.24,.24)])
    rng.random(2)
    rng.choice(np.arange(5))  # Every selection group has at least five entries.
    start = np.array([rng.uniform(90,300),0.,rng.uniform(110,235)])
    period = rng.uniform(.39,.64)
    turns = rng.uniform(-.03,.03)
    out = []
    while tick<10:
        pos = start+velocity*tick+np.array([-velocity[1],velocity[0],0])*turns*tick**2/2
        ranges = np.sqrt(pos[0]**2+pos[1]**2+(pos[2]-depth)**2)
        center = pad+(tick-np.sqrt(start[0]**2+(start[2]-depth[0])**2)/1500.)*fs
        rng.lognormal(0,.35)  # amplitude draw before next inter-click interval
        out.append(((center+ranges*fs/1500.-pad)/288)/1000)
        tick += period*rng.lognormal(0,.055)
    return np.array(out)


def scenes():
    """Yield run, index, {side: direct arrival seconds [click,receiver]}."""
    for run,total in enumerate((9370,9397,9257,9372)):
        nested = 0
        for index in range(31):
            arrivals = {s:source(run,index,s) for s in range(5)}
            nested += sum((5-s)*len(v) for s,v in arrivals.items())
            yield run,index,arrivals
        assert nested==total


def fragments(arrivals):
    before,after = {},{}
    for s,x in arrivals.items():
        assert np.all(np.diff(x[:,0])>0)
        pre,post = x[x[:,0]<4],x[x[:,0]>=6]
        if len(pre)>=4:
            before[s] = pre
        if len(post)>=4:
            after[s] = post
    return before,after


def features(x):
    return x[:,0],x[:,1:]-x[:,0,None]


def costs(pre,post):
    """Last and linear Euclidean residuals in seconds at first post arrival."""
    t,y = features(pre)
    u,z = features(post)
    dt = t-t.mean()
    slope = (dt @ (y-y.mean(axis=0)))/(dt@dt)
    estimate = y.mean(axis=0)+(u[0]-t.mean())*slope
    return np.linalg.norm(y[-1]-z[0]),np.linalg.norm(estimate-z[0])


def choose(pre,x):
    scores = np.array([costs(v,x) for v in pre.values()])
    if not len(scores):
        return None,None
    out = []
    for col in scores.T:
        winner = np.flatnonzero(col==col.min())
        out.append(list(pre)[winner[0]] if len(winner)==1 else None)
    return tuple(out)


def evaluate(arrivals):
    before,after = fragments(arrivals)
    c = Counter(scenes=1,sources=len(arrivals),clicks=sum(map(len,arrivals.values())),
                nested=sum((5-s)*len(x) for s,x in arrivals.items()),
                pre=len(before),post=len(after),missing=len(after.keys()-before.keys()),
                last=0,linear=0,last_ties=0,linear_ties=0,gain=0,loss=0)
    for k,x in after.items():
        a,b = choose(before,x)
        assert (a,b)==choose(dict(reversed(list(before.items()))),x)
        c.update(last=int(a==k),linear=int(b==k),last_ties=int(a is None),linear_ties=int(b is None),
                 gain=int(a!=k and b==k),loss=int(a==k and b!=k))
    c.update(last_full=int(c['last']==5),linear_full=int(c['linear']==5))
    assert c['linear']-c['last']==c['gain']-c['loss']
    return c


def main():
    stats = [Counter() for _ in range(4)]
    for run,index,arrivals in scenes():
        stats[run].update(evaluate(arrivals))
    out = []
    for name,panel in ([(str(i),[i]) for i in range(4)]+[('all',range(4))]+
                       [(f'without_{i}',[j for j in range(4) if j!=i]) for i in range(4)]):
        total = Counter()
        for i in panel:
            total.update(stats[i])
        out.append(dict(run=name,**total))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__=='__main__':
    main()
