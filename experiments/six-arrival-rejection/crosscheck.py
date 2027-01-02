"""Independent audit of #3061. Inclusive interval sweep and increasing subsequences."""
import bisect
import csv
import gzip
import hashlib
import itertools as it
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path

inputs = Path(sys.argv[1])
checksums = {
    'who-clicks/voices.csv.gz': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'who-clicks/delays.csv.gz': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'who-clicks/decisive-A.csv.gz': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'who-clicks/decisive-B.csv.gz': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
    'who-clicks/development.csv.gz': '18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5',
    'pace-on-new-nights/arrivals.csv': '5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57',
}

def data(name):
    with gzip.open(inputs/'who-clicks'/(name + '.csv.gz'), 'rt', encoding='ascii') as f:
        return dict(enumerate(csv.DictReader(f), 2))


def makekey(r):
    return r['time'], r['site'], r['way']


def scales(vals, scale):
    out = set()
    for val in vals.split():
        scaled = D(val) * scale
        assert scaled == int(scaled)
        out.add(int(scaled))
    return frozenset(out)


def valid(t):
    return D(t['share']) < D('.300')


def arc(t, u):
    return 180 - abs(180 - abs(D(t['way']) - D(u['way'])))


def pair(t,u):
    assert t['site']==u['site'] and t['time']==u['time']
    site = t['site']
    x,y = (D(r['voice'+site]) for r in (t,u))
    return (x.is_finite() and y.is_finite() and x > D('5.750') and y > D('5.750')
            and abs(x-y) >= D('.1') and arc(t,u)>=3
            and all(D(r['quality'+site]) >=2 for r in (t,u)))


def panel1():
    ts = data('voices')
    delays = data('delays')
    assert list(map(makekey, ts.values())) == list(map(makekey, delays.values()))
    bykey = {makekey(r): r for r in ts.values()}
    assert len(ts)==len(bykey)
    for site in 'AB':
        for r in data('decisive-'+site).values():
            t = bykey[makekey(r)]
            h = r['hydrophone']
            assert h not in t and site == t['site']
            t[h] = scales(r['clicks'],10)
    return ts


def panel2():
    ts = data('development')
    minutes = defaultdict(list)
    for r in ts.values():
        if valid(r) and int(r['channels'])>=4:
            minutes[r['time']].append(r)
    accepted = {m for m,rs in minutes.items() if {r['site'] for r in rs}==set('AB')
                and any(pair(a,b) for a,b in it.combinations(rs,2) if a['site']==b['site'])}
    assert len(accepted)==30
    rows = {k:r for k,r in ts.items() if r['time'] in accepted}
    pending = set(rows)
    with (inputs/'pace-on-new-nights/arrivals.csv').open() as f:
        for r in csv.DictReader(f):
            k = int(r['line'])
            pending.remove(k)
            for h in ('C','A1','B1'):
                rows[k][h] = scales(r[h],1)
    assert not pending
    return rows


def roster(ts):
    minutes = defaultdict(lambda: {'A':[], 'B':[]})
    for k,r in ts.items():
        if valid(r) and r.get('C'):
            minutes[r['time']][r['site']].append(k)
    for minute,side in minutes.items():
        overlap = {(i,j):len(ts[i]['C'] & ts[j]['C']) for i,j in it.product(*side.values())}
        all_connections = Counter(k for ij,n in overlap.items() if n>=3 for k in ij)
        date = datetime.fromtimestamp(int(minute), timezone.utc)
        assert date.hour >= 20 or date.hour<4
        evening = (date-timedelta(hours=4)).date().isoformat()
        for (i,j),n in overlap.items():
            if n<8 or any(2*n<len(ts[k]['C']) or all_connections[k]!=1 for k in (i,j)):
                continue
            for q,a in [(i,j),(j,i)]:
                ref = ts[a]
                candidates = [b for b in side[ref['site']] if b!=a and
                              len(ts[b]['C'] & ref['C']) < 3 and pair(ref, ts[b])]
                if candidates:
                    near = min(candidates,key=lambda b:(arc(ts[b], ref), b))
                    yield evening,q,a,near,sorted(candidates+[a])


def best(q,r,t):
    # A match gives an interval of valid lags. Sweep the upper ends in
    # descending order. At each lag find a maximum increasing subsequence
    # of reference indices when ordered by query index, reversing reference
    # indices inside each query mark so at most one pair per mark survives.
    opening,closing = defaultdict(list),defaultdict(list)
    for i,x in enumerate(q):
        for j,y in enumerate(r):
            left,right = max(-30000, x-y-t), min(30000, x-y+t)
            if left <= right:
                opening[right].append((i,-j))
                closing[left].append((i,-j))
    best_count = 0
    active = set()
    for lag in sorted(opening.keys() | closing.keys(), reverse=True):
        if lag in opening:
            active.update(opening[lag])
            if len(active)>best_count:
                tails=[]
                for _,j in sorted(active):
                    k=bisect.bisect_left(tails,-j)
                    if k==len(tails):
                        tails.append(-j)
                    else:
                        tails[k] = -j
                best_count = max(best_count,len(tails))
        active.difference_update(closing.get(lag,()))
    return best_count


def local(t):
    return sorted(t.get(t['site']+'1',()))


def pick(scores,required):
    if not scores or None in scores.values():
        return None
    h = max(scores.values())
    top = [k for k in scores if scores[k]==h]
    return top[0] if h>=required and len(top)==1 else None


def code(choice,a):
    return "-" if choice==None else "C" if choice==a else "W"


specs=[(40,5),(40,4),(40,6),(20,5),(80,5)]


def score(ts, example):
    evening,q,a,near,ids = example
    r = {k:local(ts[k]) for k in ids}
    x = local(ts[q])
    full_scores = {k: Fraction(best(x,r[k],400),max(len(x),len(r[k]))) if x and r[k] else None
                   for k in (a,near)}
    s = dict(evening=evening,query=q,answer=a,nearest=near,site=ts[q]['site'],refs=ids,
             minute=int(ts[q]['time']),lengths=[len(x)]+[len(r[k]) for k in ids],
             baseline=code(pick(full_scores,0),a),
             full=[str(v) for v in full_scores.values()])
    hits = {ms:{k:best(x[:6],r[k],ms*10) if len(x)>=6 and r[k] else None for k in ids}
            for ms in (20,40,80)}
    s['scores']=hits
    for ms,n in specs:
        scores = hits[ms]
        hidden = {k:v for k,v in scores.items() if k!=a}
        s[f'{ms}/{n}'] = code(pick(scores,n),a) + code(pick(hidden,n),a)
    return s


def report(rows):
    n = len(rows)
    def outcomes(key):
        orig = Counter(row[key][0] for row in rows)
        hide = Counter(row[key][1] for row in rows)
        return dict(right=orig['C'],wrong=orig['W'],skip=orig['-'],accept=hide['W'],reject=hide['-'],
                    accuracy=round(100*orig['C']/n,3),false=round(100*hide['W']/n,3))
    return dict(n=n, links=len({tuple(sorted((row['query'],row['answer']))) for row in rows}),
                counts=dict(Counter(len(row['refs']) for row in rows)),
                refs=sum(len(row['refs']) for row in rows),
                baseline=dict(Counter(row['baseline'] for row in rows)),
                **{f'{ms}/{k}':outcomes(f'{ms}/{k}') for ms,k in specs})


if __name__ == '__main__':
    for name,sha in checksums.items():
        assert hashlib.sha256((inputs/name).read_bytes()).hexdigest()==sha
    for label,load,size in [('2942',panel1,80),('2956',panel2,8)]:
        ts=load()
        cases = sorted(roster(ts))
        assert len(cases)==size
        rows=[score(ts,c) for c in cases]
        evenings=sorted({r['evening'] for r in rows})
        out={'total':report(rows), 'evenings':{}, 'omitting':{}}
        print(label,out['total'])
        for day in evenings:
            for omit in (False,True):
                part=report([r for r in rows if (r['evening']==day)!=omit])
                out['omitting' if omit else 'evenings'][day]=part
                print('-' if omit else '+',day,part['n'],part['links'],part['40/5'])
