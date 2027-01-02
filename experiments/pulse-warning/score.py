"""Evaluate every frozen decision, including refusals. The only external package is NumPy."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import HERE, read, roster, locked

METHODS = ('forecast','median','last','previous','reflection')


def key(r):
    return r['day'],r['target'],int(r['anchor'])


def event(r):
    return key(r)[:2]+(r['top'],)


def readout(path):
    first,second = {},{}
    for row in read(HERE/'warnings.csv'):
        mode = {'positions':first,'time':second}[row['mode']]
        k = key(row)
        if k in mode:
            raise ValueError('Duplicate forecast')
        mode[k]=row
    if set(first)!=set(second):
        raise ValueError('Unequal query lists')
    out = {}
    for r in read(path):
        k = key(r)
        if k in out or k not in first:
            raise ValueError('Unknown or repeated outcome')
        gap = int(r['four'])-k[-1] if r['four'] else None
        code = ('missing' if gap is None else 'early' if gap<5600 else
                'confirmed' if r['top'] else 'unconfirmed')
        if (r['state']!=code or gap is not None and not 2400<=gap<=19200
                or r['top'] and (code!='confirmed' or abs(int(r['top'])-int(r['four']))>16)):
            raise ValueError('Invalid outcome')
        out[k]=dict(four=r['four'],top=r['top'],outcome=code)
    if out.keys()!=first.keys():
        raise ValueError('Incomplete outcome list')
    return [[dict(q,**out[k]) for k,q in panel.items()] for panel in (first,second)]


def hit(r,method='forecast',latency=160,four=False):
    """The target and the predicted time must both be at least 50 ms ahead."""
    actual = r['four'] if four and r['outcome'] in ('confirmed','unconfirmed') else r['top']
    if r['state']=='unlinked':
        method='median'
    if not actual or not r.get(method):
        return 0
    a,b = int(actual),int(r[method])
    issue = int(r['issue'])-160 if method in ('forecast','reflection') else int(r['anchor'])
    return int(min(a,b)-issue-latency>=800 and abs(a-b)<=64)


def scores(rows,four=False):
    return np.array([[hit(x,m,four=four) for m in METHODS] for x in rows],int)


def difference(v):
    return v[...,0]-v[...,1:4].max(axis=-1)


def fmt(v):
    return ' '.join(f'{x:.6f}' for x in v)


def panel(name,rows,four=False,details=False):
    if not rows:
        print(name,'no support')
        return
    days = sorted({r['day'] for r in rows})
    data = scores(rows,four)
    a = np.array([days.index(r['day']) for r in rows])
    rates = np.stack([data[a==j].mean(axis=0) for j in range(len(days))])
    means = rates.mean(axis=0)
    print(name,'n / dates',len(rows),len(days),'hits',*data.sum(axis=0))
    print('  equal dates',fmt(means),'gain',f'{difference(means):+.6f}')
    if details:
        print('  date, linked, issued, confirmed, distinct confirmed, hits')
        for j,d in enumerate(days):
            q = [r for r in rows if r['day']==d]
            print(d,len(q),sum(r['state']=='issued' for r in q),sum(bool(r['top']) for r in q),
                  len({event(r) for r in q if r['top']}),*data[a==j].sum(axis=0))
    return data,rates


def primary(rows):
    if not rows:
        print('decision inconclusive, no links')
        return
    data,rates = panel('primary',rows,details=True)
    n = len(rates)
    means = rates.mean(axis=0)
    best = 1+int(np.argmax(means[1:4]))
    other = data[:,best]
    distinct = len({event(r) for r in rows if r['top']})
    changes = [r for r,u,v in zip(rows,data[:,0],other,strict=True) if u!=v]
    groups = len({r['day'] for r in changes})
    print('outcomes',sorted(Counter(x['outcome'] for x in rows).items()),'distinct',distinct)
    print('offers and refusals',sorted(Counter(x['state'] for x in rows).items()))
    print('best',METHODS[best],'changes / days',len(changes),groups,
          'wins / losses',sum(data[:,0]>other),sum(data[:,0]<other))
    omit = [difference(np.delete(rates,i,axis=0).mean(axis=0)) for i in range(n)] if n>1 else []
    draw = np.random.default_rng(471050).integers(0,n,size=(10000,n))
    lower,upper = np.quantile(difference(rates[draw].mean(axis=1)),[.025,.975],method='linear')
    print('gain after each date deletion',fmt(omit))
    print('95 percent resampling range',fmt((lower,upper)))
    support = n>=5 and len(rows)>=50 and distinct>=30 and len(changes)>=10 and groups>=3
    passes = difference(means)>=.05 and omit and min(omit)>0 and lower>0 and means[0]>means[4]
    print('decision','inconclusive' if not support else 'passed' if passes else 'failed')


def timing(rows):
    found = [x for x in rows if hit(x)]
    delays = [int(r['top'])-int(r['issue']) for r in found]
    reason = Counter()
    for x in rows:
        if x['state']!='issued':
            reason['not issued']+=1
        elif not x['top']:
            reason['no confirmed target']+=1
        elif int(x['top'])-int(x['issue'])<800:
            reason['insufficient lead']+=1
        elif not hit(x):
            reason['timing error']+=1
        else:
            reason['hit']+=1
    print('exclusive outcomes',sorted(reason.items()))
    if delays:
        print('successful lead min / median / max ms',
              fmt(np.array([min(delays),np.median(delays),max(delays)])/16))
    print('warning hits issued by t + 250 ms',
          sum(int(r['issue'])<=int(r['anchor'])+4000 for r in found))
    for budget in (10,50,100):
        groups=defaultdict(list)
        for r in rows:
            groups[r['day']].append(hit(r,latency=16*budget))
        if groups:
            print(budget,'ms budget / hits / rate',sum(map(sum,groups.values())),
                  f'{np.mean([np.mean(v) for v in groups.values()]):.6f}')


def report(first,second):
    linked = [x for x in first if x['state']!='unlinked']
    possible = {r['file'][:10] for r in roster()}
    print('order',*METHODS)
    print('histories / links',len(first),len(linked))
    print('no links',sorted(possible-{r['day'] for r in linked}))
    primary(linked)
    timing(linked)
    print('supplementary comparisons')
    panel('four channels without Top-only condition',linked,True)
    unique,bins = {},{}
    for r in sorted(linked,key=key):
        k = key(r)
        unique.setdefault(event(r) if r['top'] else (*k,'miss'),r)
        bins.setdefault((*k[:2],k[2]//160000),r)
    panel('distinct confirmed targets with all other attempts',list(unique.values()))
    panel('first per 10 s',list(bins.values()))
    panel('without positions',[x for x in second if x['state']!='unlinked'])
    panel('omit D links on December 11',[x for x in linked if
          x['day']!='2023-12-11' or 'D' not in (x['target'],x['station'])])
    panel('all histories, median if no link',first)


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('outcomes',type=Path,nargs='?',default=HERE/'outcomes.csv')
    args=p.parse_args()
    locked()
    report(*readout(args.outcomes))
