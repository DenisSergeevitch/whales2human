"""Extreme rank products for adjacent stamped seconds in the Pacific coda archive."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product

from pathlib import Path
import sys

import numpy as np
from scipy.stats import rankdata


def load(name, digest):
    raw = Path(name).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def catalogue(rows):
    # Reproduce the published statistic on catalogue adjacency, including
    # incomplete dates and the alternate ordering of alphanumeric identifiers.
    groups = defaultdict(list)
    for i,r in enumerate(rows):
        vals = [float(r[f'ICI{j}'] or '0') for j in range(1,31)]
        used = [x for x in vals if x>0]
        if not r['date'] or len(used)<2:
            continue
        try:
            order = float(r['coda_number'])
        except ValueError:
            order = i
        groups[r['date']].append((order,used[-1]))
    scores, pairs = [], 0
    for h,key in enumerate(sorted(groups)):
        if len(groups[key])<8:
            continue
        x = np.array([v for _,v in sorted(groups[key],key=lambda p:p[0])])
        rng = np.random.default_rng(202612405+h)
        p = np.stack([x]+[rng.permutation(x) for _ in range(200)])
        a = rankdata(p[:,:-1],axis=1)-len(x)/2
        b = rankdata(p[:,1:],axis=1)-len(x)/2
        den = np.sqrt((a*a).sum(axis=1)*(b*b).sum(axis=1))
        if not den[0] or not den[1:].any():
            continue
        rho = ((a*b).sum(axis=1)/np.where(den,den,np.nan))
        scores.append(rho[0]-np.nanmean(rho[1:]))
        pairs += len(x)-1
    print('Catalogue days, pairs, positive, mean',len(scores),pairs,sum(x>0 for x in scores),
          f'{np.mean(scores):.8f}')
    assert (len(scores),pairs,round(np.mean(scores),4))==(226,23772,.2639)


def clock(rows):
    times = load('experiments/pacific-clock/times.csv',
                 '8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01')
    drops, byday, labels = Counter(), defaultdict(lambda:defaultdict(list)), {}
    seen = set()
    for t in sorted(times,key=lambda t:int(t['row'])):
        i = int(t['row'])
        r = rows[i-1]
        assert r['coda_number']==t['coda_number'] and i not in seen
        seen.add(i)
        if t['step_s']!='1':
            drops['resolution'] += 1
            continue
        if t['gaps']!='same':
            drops['doubled'] += 1
            continue
        stamp = datetime.fromisoformat(t['time'])
        day = stamp.date().isoformat()
        s = 3600*stamp.hour+60*stamp.minute+stamp.second
        n = int(r['nclicks'])
        g = tuple(1000*D(r[f'ICI{j}'] or '0') for j in range(1,n))
        if t['note'] or day!=r['date'] or stamp.year!=int(r['year']):
            drops['note or date'] += 1
            byday[day][s].append(None)
        elif n<3 or r['coda_type'] in ('','#N/A') or min(g)<15:
            drops['n, type or gap'] += 1
            byday[day][s].append(None)
        elif ('1992-06-01'<=day<='1993-04-30'
              and all(abs(x-5*round(x/5))<D('.051') for x in g)):
            drops['coarse'] += 1
            byday[day][s].append(None)
        else:
            byday[day][s].append(i)
            labels[i] = (s//120,r['coda_type'],n,g)
    for day,stamps in byday.items():
        for s,ids in stamps.items():
            if None in ids:
                drops['other calls at barrier'] += len(ids)-ids.count(None)
                stamps[s] = []
                continue
            keep = []
            for i in ids:
                g = labels[i][-1]
                if any(len(g)==len(labels[j][-1]) and
                       max(abs(a-b) for a,b in zip(g,labels[j][-1]))<=1 for j in keep):
                    drops['duplicate'] += 1
                else:
                    keep.append(i)
            stamps[s] = keep
    widths = Counter(len(a) for day in byday.values() for a in day.values())
    assert sum(k*v for k,v in widths.items())+sum(drops.values())==len(times)
    print('Clocks',len(times),'excluded rows',dict(drops),'widths (0=barrier)',dict(sorted(widths.items())))
    return byday,labels


def bounds(run,pay):
    # At the current stamp, state is the last row. Extend by each
    # permissible first and last row of the following stamp.
    low = high = {i:F(0) for i in run[0]}
    avg = F(0)
    for a,b in zip(run,run[1:]):
        w = {(i,j):pay(i,j) for i,j in product(a,b)}
        avg += sum(w.values()) / len(w)
        def take(old, choose):
            return {k:choose(old[i]+v for (i,j),v in w.items() if k!=j or len(b)==1) for k in b}
        low,high = take(low,min),take(high,max)
    result = min(low.values()),avg,max(high.values())
    assert result[0]<=result[1]<=result[2]
    return result


def verify(run,pay,expected):
    # Optimize backward, retaining every permutation of each stamp as a state.
    states = {q:(F(0),F(0),F(0)) for q in permutations(run[-1])}
    for b in reversed(run[:-1]):
        new = {}
        for p in permutations(b):
            options = [(a+pay(p[-1],q[0]),m+pay(p[-1],q[0]),c+pay(p[-1],q[0]))
                       for q,(a,m,c) in states.items()]
            new[p] = min(u[0] for u in options),sum(u[1] for u in options)/len(options),max(u[2] for u in options)
        states = new
    got = (min(u[0] for u in states.values()),sum(u[1] for u in states.values())/len(states),
           max(u[2] for u in states.values()))
    assert got==expected


def synthetic():
    for run in [[[1],[2,3],[4]], [[1,2],[3,4,5],[6,7],[8]], [[1],[2],[3]]]:
        def pay(i,j):
            return F((i-3)*(j-4),11)
        values = [sum(pay(a[-1],b[0]) for a,b in zip(q,q[1:]))
                  for q in product(*(permutations(rows) for rows in run))]
        got = bounds(run,pay)
        assert got==(min(values),sum(values)/len(values),max(values))
        verify(run,pay,got)


def score(stamps,labels,mode,single):
    runs, prev = [], None
    ids = []
    for s,a in sorted(stamps.items()):
        ids += a
        if not a or (single and len(a)>1):
            prev = None
            continue
        if prev is None or s-prev>10:
            runs.append([])
        runs[-1].append(a)
        prev = s
    steps = sum(len(r)-1 for r in runs)
    if steps<20:
        return
    # Twice centered midranks give integer scores before normalization.
    ranks = 2*rankdata([float(labels[i][-1][-1]) for i in ids])-len(ids)-1
    z = {i:int(u) for i,u in zip(ids,ranks)}
    freq = Counter(labels[i][-1][-1] for i in ids)
    earlier, signed = 0, {}
    for gap,n in sorted(freq.items()):
        signed[gap] = earlier - (len(ids)-earlier-n)
        earlier += n
    assert all(signed[labels[i][-1][-1]]==z[i] for i in ids)
    var = F(sum(u*u for u in z.values()),len(ids))
    if not var:
        return
    key = {i:labels[i][mode:3] for i in ids} # 0 = local, 1 = type/count, 3 = date
    cells = defaultdict(list)
    for i in ids:
        cells[key[i]].append(z[i])
    mu = {j:F(sum(a),len(a)) for j,a in cells.items()}
    cross = {j:F(sum(a)**2-sum(u*u for u in a),len(a)*(len(a)-1))
             for j,a in cells.items() if len(a)>1}

    for j,a in cells.items():
        if 1<len(a)<=20:
            assert cross[j]==F(sum(x*y for x,y in permutations(a,2)),len(a)*(len(a)-1))

    def payoff(i,j):
        a,b = key[i],key[j]
        return z[i]*z[j] - (cross[a] if a==b else mu[a]*mu[b])

    totals = [F(0)]*3
    choices = 0
    movable = 0
    for r in runs:
        if len(r)==1:
            continue
        for a,b in zip(r,r[1:]):
            choices += int(len(a)>1 or len(b)>1)
            movable += int(any(len(cells[key[i]])>1 for i in a+b))
        val = bounds(r,payoff)
        verify(r,payoff,val)
        totals = [x+y for x,y in zip(totals,val)]
    return steps,choices,movable,[float(v/(var*steps)) for v in totals]


def report(byday,labels,mode,single):
    print({0:'LOCAL',1:'TYPE AND COUNT',3:'DATE'}[mode], 'singleton endpoints' if single else 'all')
    daily = []
    counts = np.zeros(3,dtype=int)
    for day,stamps in sorted(byday.items()):
        out = score(stamps,labels,mode,single)
        if out is None:
            continue
        n,tied,movable,values = out
        counts += [n,tied,movable]
        daily.append(values)
        if mode==0 and not single:
            print(day,n,tied,movable,*(f'{x:+.6f}' for x in values))
    print('Days, steps, steps touching a tie, steps touching a nonsingleton cell',len(daily),*counts)
    if len(daily)<2:
        return
    a = np.array(daily)
    print('Mean of min, uniform order, max',*(f'{v:+.8f}' for v in a.mean(axis=0)))
    print('Positive date counts',*(a>0).sum(axis=0))
    rng = np.random.Generator(np.random.PCG64(4162))
    low = a[:,0]
    lo,hi = np.quantile(rng.choice(low,(10000,len(a))).mean(axis=1),[.025,.975])
    omit = (low.sum()-low)/(len(a)-1)
    print(f'Minimum bootstrap [{lo:+.8f},{hi:+.8f}] omit [{min(omit):+.8f},{max(omit):+.8f}]')
    ok = len(a)>=10 and min(omit)>0 and lo>0 and low.mean()>0
    print('Decision','robust' if ok else 'opposite' if a[:,2].mean()<=0 else 'unresolved')


if __name__=='__main__':
    synthetic()
    data = load(sys.argv[1],'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf')
    catalogue(data)
    byday,labels = clock(data)
    for single in [False,True]:
        for mode in [0,1,3]:
            report(byday,labels,mode,single)
