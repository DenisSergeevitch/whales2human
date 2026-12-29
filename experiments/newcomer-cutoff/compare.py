"""T-3175 paired course audit. No tracking or recordings needed."""
from collections import Counter
import csv
from datetime import datetime
from hashlib import sha256
from itertools import groupby
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "newcomer-course"
INPUTS = {"whales.csv":"64e8500100623e70b4159d69671172af22b68cccdb6cd3f719c33e9e25dbd25f",
          "newcomer_course.py":"63b07ea66b3dd5f345d0e5f515b2731eab9ed2bf9a6a63f77845553f6bba0101"}


def reader():
    for name, digest in INPUTS.items():
        assert sha256((PARENT / name).read_bytes()).hexdigest() == digest
    split = {"test":[], "development":[]}
    keys = set()
    with (PARENT / "whales.csv").open(newline="") as f:
        for key, block in groupby(csv.DictReader(f), lambda x: tuple(
                x[k] for k in ("deployment", "day", "hour", "newcomer"))):
            assert key not in keys
            keys.add(key)
            dep, day, hour, who = key
            new, *rows = block
            assert new['role']=='new' and new['whale']==who and rows
            assert all(x['role']=='hunter' and x['whale']!=who for x in rows)
            by_id = {}
            for j, hunters in groupby(rows,lambda x:x['whale']):
                h = list(hunters)
                assert j not in by_id and len(h) in (1,2) and len({x['heard_on'] for x in h})==1
                by_id[j] = h
            def passes(x):
                return (float(x['heard_on']) >= 30 and
                        abs((float(x['bearing'])-float(new['bearing'])+180)%360-180)>=12)
            all_rows = [x for x in rows if passes(x)]
            assert all_rows
            pairs = [h for h in by_id.values() if len(h)==2 and all(map(passes,h))]
            # A single row has an unknown time. Never repartition after filtering.
            split['development' if dep=='ble384' else 'test'].append(dict(
                key='/'.join(key), day=dep[:3]+day, new=new, pooled=all_rows,
                double=[x for p in pairs for x in p],
                near=[h[0] for h in pairs], early=[h[1] for h in pairs],
                single=sum(len(h)==1 for h in by_id.values()),
                rejected=len(rows)-len(all_rows)))
    for data in split.values():
        runs = {}
        for day in sorted({x['day'] for x in data}):
            d = datetime.strptime(day[3:], '%Y%m%d')
            if not runs or day[:3]!=first[:3] or (d-last).days>2:
                first = day
            runs[day], last = first,d
        for x in data:
            x['run'] = runs[x['day']]
    return split


def axes(row):
    b = np.deg2rad(float(row['bearing']))
    c, s = np.cos(b), np.sin(b)
    U = np.array([[c,s],[-s,c]])
    v = np.array([float(row[k]) for k in ('along','across')])
    e2 = np.square([float(row[k]) for k in ('error_along','error_across')])
    e2 += np.square([.05+.0001*float(row['range']), .05])
    if abs(v[0])>4:
        v[0], e2[0] = 0.,81.
    W = 1/(e2+.4)
    return (U.T*W)@U, (U.T*W)@v, (v*W)@v


def prediction(rows):
    A,h,_ = map(sum,zip(*(axes(x) for x in rows)))
    return np.linalg.solve(np.eye(2)*4+A,h)


def components(data, which):
    m = np.array([prediction(x[which]) for x in data])
    A,h,z = map(np.array,zip(*(axes(x['new']) for x in data)))
    g = (m*h).sum(1)
    a = np.einsum('ni,nij,nj->n',m,A,m)
    return m,A,h,np.column_stack((g,a,z))


def summary(items, s):
    g,a,z = np.moveaxis(items,-1,0)
    assert (a>0).all() and (z>0).all()
    return np.stack([g/a,100*(2*s*g-s*s*a)/z],axis=-1)


def report(data, s, label):
    common = [x for x in data if x['double']]
    count = lambda k:sum(len(x[k]) for x in data)
    print(label, 'B', len(data), 'retained',len(common),'recordings',
          len({x['key'].rsplit('/',1)[0] for x in common}), 'rows',count('pooled'),
          'singleton hunters',sum(x['single'] for x in data),'paired hunters',count('near'),
          'screened rows',sum(x['rejected'] for x in data))
    print('sample  slope  saved %')
    for sub, arm in [(data,'pooled'),(common,'pooled'),(common,'double')]:
        stat = components(sub,arm)[-1].sum(0)
        print(len(sub),arm,*[f'{y:+.8f}' for y in summary(stat,s)])
    runs, idx = np.unique([x['run'] for x in common],return_inverse=True)
    n = len(runs)
    print(len({x['day'] for x in common}), 'paired days', n,'paired runs')
    picks = np.random.default_rng(3175).integers(n,size=(10000,n))
    theta = np.random.default_rng(0).uniform(0,2*np.pi,size=(10000,n))[:,idx]
    co,si = np.cos(theta),np.sin(theta)
    stats, scores, tails, run_sums = [], [], [], []
    for arm in ['early','near']:
        m,A,h,items = components(common,arm)
        chunks = np.array([items[idx==j].sum(0) for j in range(n)])
        run_sums.append(chunks)
        stats.append(items)
        scores.append(summary(chunks.sum(0),s))
        M = np.stack((co*m[:,0]-si*m[:,1],si*m[:,0]+co*m[:,1]),axis=-1)
        den = np.einsum('rni,nij,rnj->r',M,A,M)
        assert den.min()>0
        rot = np.einsum('rni,ni->r',M,h)/den
        tails.append((1+np.sum(rot>=scores[-1][0]))/10001)
    def paired(a,b):
        return np.concatenate((a,b,b-a),axis=-1)
    def fmt(x):
        return ' '.join(f'{v:+.6f}' for v in x)
    obs = paired(*scores)
    boot = paired(*(summary(k[picks].sum(1),s) for k in run_sums))
    deleted = paired(*(summary(k.sum(0)-k,s) for k in run_sums))
    lo,hi = np.percentile(boot,[2.5,97.5],axis=0)
    print('slope and saving % for early, near, near minus early')
    print('point',fmt(obs))
    print('lower',fmt(lo))
    print('upper',fmt(hi))
    print('rotation p early near', *[f'{x:.8f}' for x in tails])
    print('min delete',fmt(deleted.min(0)))
    print('max delete',fmt(deleted.max(0)))
    print('detectable',obs[0]>0 and obs[1]>0 and tails[0]<.025 and deleted[:,0].min()>0)
    print('advantage', 'near' if lo[-1]>0 and min(deleted[:,-1])>0 else
          'early' if hi[-1]<0 and max(deleted[:,-1])<0 else 'unresolved')
    def losses(stat):
        g,a,z = stat.T
        return z, z-2*s*g+s*s*a
    z, early = losses(stats[0])
    _, near = losses(stats[1])
    print('weighted loss zero early near',fmt([z.sum(),early.sum(),near.sum()]))
    for i in [np.argmax(early-near),np.argmin(early-near)]:
        print('case, early loss, near loss',common[i]['key'],fmt([early[i],near[i]]))
    print('run omitted, count, weights(early near), remaining scores')
    for j,run in enumerate(runs):
        weights = [k[j,1]/k[:,1].sum() for k in run_sums]
        print(run,(idx==j).sum(),fmt(weights),fmt(deleted[j]))
    print('date, total B, retained B, paired hunters, losses zero early near')
    for day,total in sorted(Counter(x['day'] for x in data).items()):
        w = np.array([x['day']==day for x in common])
        print(day,total,w.sum(),sum(len(x['near']) for x in common if x['day']==day),
              fmt([v[w].sum() for v in (z,early,near)]) if w.any() else 'NA')


if __name__ == '__main__':
    groups = reader()
    test = groups['test']
    g,a,_ = components(test,'pooled')[-1].sum(0)
    assert (len(test),len({x['day'] for x in test}), round(g/a,2)) == (120,24,.94)
    g,a,_ = components(groups['development'],'pooled')[-1].sum(0)
    print('fixed slope from pooled development fit',g/a)
    for label,data in groups.items():
        report(data,g/a,label)
