"""How much #5808 same-rhythm persistence depends on local order."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np

PINS = {'gulf':'d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d',
        'pacific':'f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944'}


def read(sea, original):
    path = Path(f'experiments/coda-catalogue/codas-{sea}.csv')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=PINS[sea]:
        raise ValueError(path)
    rows = defaultdict(list)
    repeated = 0
    for line,r in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines()),2):
        n = int(r['nClicks'])
        if r['grade']!='clear' or not 3<=n<=10:
            continue
        g = np.array([float(r[f'ICI{i}']) for i in range(1,n)])
        if min(g)<=0:
            continue
        rec, file = r['recorder'], r['recording']
        if not original and rec=='dep04_s9' and file[:8]>='20200402':
            repeated += 1
            continue
        date = r['utc'][:10].replace('-','') or file[:8]
        rows[n].append((date,rec,file,float(r['start_s']),line,g))
    print(sea,'original' if original else 'primary','eligible',sum(map(len,rows.values())),
          'repeated excluded',repeated)
    return rows


def cells(rows):
    out = defaultdict(list)
    assigned = 0
    for n in range(4,11):
        r = rows[n]
        if not r:
            continue
        x = np.array([np.log(g)-np.log(g).mean() for *_,g in r])
        near = np.array([np.max(np.abs(x-row),axis=1)<.2 for row in x])
        left = np.ones(len(x),dtype=bool)
        for q in range(60):
            count = (near & left).sum(1)*left
            center = np.argmax(count)
            if count[center]<8:
                break
            group = near[center] & left
            for i in np.flatnonzero(group):
                day,rec,file,time,line,g = r[i]
                out[day,rec,file,n,q].append((time,line,np.log(g.sum())))
                assigned += 1
            left[group] = False
    print('Assigned to rhythm',assigned,'candidate cells',len(out))
    for key, members in sorted(out.items()):
        ordered = sorted(members)
        z = np.array([v for _,_,v in ordered])
        if len(z)>=8 and z.std()>=1e-9:
            yield key,z-z.mean(),sum(a[0]==b[0] for a,b in zip(ordered,ordered[1:]))


def edge(v):
    return v[:-1]@v[1:]


def extreme(pairs, select):
    # States remember the orientation of the last pair and the entire witness.
    states = [(edge(v),v) for v in pairs[0]]
    for options in pairs[1:]:
        new = []
        for v in options:
            candidates = [(total+row[-1]*v[0]+edge(v),np.r_[row,v]) for total,row in states]
            new.append(select(candidates,key=lambda x:x[0]))
        states = new
    total,row = select(states,key=lambda x:x[0])
    assert np.isclose(total,edge(row),rtol=1e-11,atol=1e-12)
    assert sorted(row)==sorted(np.concatenate([p[0] for p in pairs]))
    return total


def switches(z,offset):
    pieces = ([z[:1]] if offset else [])+[z[i:i+2] for i in range(offset,len(z),2)]
    options = [[v,v[::-1]] if len(v)==2 else [v] for v in pieces]
    mean = sum(edge(v) for v in pieces)+edge(np.array([v.mean() for v in pieces]))
    lo,hi = extreme(options,min),extreme(options,max)
    if len(z)<=20:
        trials = [edge(np.concatenate(t)) for t in product(*options)]
        np.testing.assert_allclose([min(trials),np.mean(trials),max(trials)],[lo,mean,hi],atol=1e-12)
    assert lo-1e-10<=edge(z)<=hi+1e-10
    return mean,lo,hi


def one(z):
    return np.array([edge(z),*switches(z,0),*switches(z,1)])/(z@z)+1/len(z)


def fmt(x):
    return ' '.join('%.6f'%v for v in x)


def effect(x):
    return x[0]-x[[1,4]]


def summarize(sea,original):
    scores,lengths = defaultdict(list),defaultdict(list)
    ties, exhaustive = 0,0
    for (day,rec,*_),z,n_ties in cells(read(sea,original)):
        ties += n_ties
        exhaustive += len(z)<=20
        scores[day,rec].append(one(z))
        lengths[day,rec].append(len(z))
    summary = {key:np.mean(values,0) for key,values in scores.items()}
    avg = np.mean(list(summary.values()),0)
    print('Days cells calls ties exhaustive cells',len(summary),sum(map(len,lengths.values())),
          sum(map(sum,lengths.values())),ties,exhaustive)
    print('Actual, first offset mean min max, second offset mean min max')
    print('Full',fmt(avg),'differences',fmt(effect(avg)))
    if original:
        return
    for key,x in summary.items():
        print(*key,len(lengths[key]),sum(lengths[key]),fmt(x))
    for calendar in [False,True]:
        unit = (lambda k:k[0]) if calendar else (lambda k:k)
        results = []
        for drop in sorted(set(map(unit,summary))):
            other = [v for k,v in summary.items() if unit(k)!=drop]
            if other:
                results.append(np.mean(other,0))
        if not results:
            print('Insufficient days')
            continue
        effects = np.array([effect(row) for row in results])
        label = 'calendar' if calendar else 'recorder-day'
        print('Drop one',label,'number',len(results),'excess range',
              fmt(effects.min(0)),'to',fmt(effects.max(0)))
        print('Full and all drops pass',len(results)>=5 and min(effects.min(),min(effect(avg)))>=.05)


def main():
    for z in (np.arange(9.),np.tile([1.,-1.],5),np.array([2.,0.,2.,0.,4.,4.,0.,0.])):
        one(z-z.mean())
    for sea in PINS:
        summarize(sea,True)
        summarize(sea,False)


if __name__=='__main__':
    main()
