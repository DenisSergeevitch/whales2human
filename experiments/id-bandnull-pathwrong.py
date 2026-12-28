"""Displaced-clock control. Prefix and suffix checks adapted from id-centre-pathabsent."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import csv
import sys

getcontext().prec = 60
MS = D('0.001')
MARCH = '31-03-2015'


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected input {path}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def times(r, held_out=2):
    n = int(r['nClicks'])-held_out
    if n<2:
        return ()
    out = [D(0)]
    for j in range(1,n):
        gap = D(r.get('ICI'+str(j)) or 'NaN')
        if not gap.is_finite() or gap<=0:
            return ()
        out.append(out[-1]+gap)
    return tuple(out)


def best_prefix(x,y):
    # Every feasible pairing has a minimum observed lag. In each window
    # find all longest chains ending at each compatible index pair.
    lags = [(i,j,v-u) for i,u in enumerate(x) for j,v in enumerate(y)]
    best = {()}
    for low in {lag for i,j,lag in lags}:
        endings = {}
        for i,j,lag in lags:
            if not low<=lag<=low+2*MS:
                continue
            options = {()}
            for (p,q),chains in endings.items():
                if p<i and q<j:
                    options.update(chains)
            length = max(map(len,options))
            extensions = {chain+((i,j),) for chain in options if len(chain)==length}
            endings[i,j] = extensions
            if length+1>len(next(iter(best))):
                best.clear()
            if not best or length+1==len(next(iter(best))):
                best.update(extensions)
    return best


def issue(a,pool,alignments,scores):
    top = max(scores[j] for j in pool)
    winners = [j for j in pool if scores[j]==top]
    if top<2:
        return 'weak',None,None
    if len(winners)>1:
        return 'candidate_tie',None,None
    winner, = winners
    if len(alignments[winner])>1:
        return 'alignment_tie',None,None
    path, = alignments[winner]
    lags = [prefix[winner][j]-prefix[a][i] for i,j in path]
    lag = (min(lags)+max(lags))/2
    x,y = times(rows[a],0),times(rows[winner],0)
    if not x or not y:
        return 'issued',winner,'missing'
    assert x[:-2]==prefix[a] and y[:-2]==prefix[winner]
    passed = all(abs(y[i]-x[i]-lag)<=MS for i in (-2,-1))
    return 'issued',winner,'confirmed' if passed else 'veto'


def clock(row):
    try:
        h = datetime.strptime(row['TagOnTime'],'%H:%M:%S')
        start = D(row['TsTo'])
        if start.is_finite() and start>=0:
            return h.hour*3600+h.minute*60+h.second+start
    except (ValueError,ArithmeticError):
        pass
    return None


def predict(a,tag,shift):
    c = Counter(queries=1)
    if start[a] is None:
        c['unknown_A'] = 1
        return c,None
    target = start[a]+shift
    raw = [b for b in bytag[tag] if start[b] is not None and
           rows[b]['Date']==rows[a]['Date'] and abs(start[b]-target)<=10]
    pool = [b for b in raw if prefix[b]]
    c.update(raw_B=len(raw),has_raw=int(bool(raw)),usable_B=len(pool),has_usable=int(bool(pool)))
    if not prefix[a]:
        c['bad_A'] = 1
        return c,None
    if not pool:
        c['no_B'] = 1
        return c,None
    c.update(supported=1,singleton=int(len(pool)==1))
    alignments = {j:best_prefix(prefix[a],prefix[j]) for j in pool}
    scores = {j:len(next(iter(paths))) for j,paths in alignments.items()}
    status,b,decision = issue(a,pool,alignments,scores)
    c[status]+=1
    if b is not None:
        c[decision]+=1
        if len(pool)==1:
            c['issued_singleton']+=1
            c['confirmed_singleton']+=int(decision=='confirmed')
    return c,b


def catalogue():
    pairs = read(root/'coda-pairs-62225543.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    listed = defaultdict(list)
    for p in pairs:
        if p['table']=='S19A':
            a,b = int(p['line']),int(p['other_line'])
            tags = p['tag'],p['other_tag']
            assert tags==(rows[a]['Tag'],rows[b]['Tag'])
            listed[tags].append((a,b))
    assert set(listed)==set(tags_list)
    unique = set()
    for links in listed.values():
        freq = Counter(k for link in links for k in link)
        unique.update((a,b) for a,b in links if freq[a]==freq[b]==1)
    all_links = set().union(*listed.values())
    assert len(all_links)==461 and len(unique)==455
    return all_links,unique


root = Path(sys.argv[1])
rows = dict(enumerate(read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
bytag = defaultdict(list)
for i,r in rows.items():
    bytag[r['Tag']].append(i)
    r['Date'] = r['Date'].replace('מרץ','03').replace('מאי','05')
    assert datetime.strptime(r['Date'],'%d-%m-%Y').timetuple().tm_yday==int(r['Tag'][2:5])
prefix = {i:times(r) for i,r in rows.items()}
start = {i:clock(r) for i,r in rows.items()}
tags_list = list(combinations(('sw078a','sw078b','sw078c'),2))+[(t+'a',t+'b') for t in ('sw090','sw091','sw119','sw133')]
shifts = (0,-60,-30,30,60)
predictions = {(a,tb):{s:predict(a,tb,s) for s in shifts} for ta,tb in tags_list for a in bytag[ta]}
all_links,unique = catalogue()
for (a,tb),arms in predictions.items():
    for s,(c,b) in arms.items():
        if start[a] is not None:
            c['listed_in_window'] = sum((a,j) in all_links and start[j] is not None and
                                        abs(start[j]-start[a]-s)<=10 for j in bytag[tb])
        for label,links in [('listed',all_links),('unique',unique)]:
            if (a,b) in links:
                c['issued_'+label]+=1
                c['confirmed_'+label]+=c['confirmed']

fields = ('queries unknown_A bad_A no_B raw_B has_raw usable_B has_usable supported singleton '
          'weak candidate_tie alignment_tie issued issued_singleton issued_listed issued_unique '
          'missing veto confirmed confirmed_singleton confirmed_listed confirmed_unique listed_in_window').split()
out = []
for day in sorted({rows[a]['Date'] for a,tb in predictions})+['all','without_Mar31']:
    keys = [(a,tb) for a,tb in predictions if day in ('all',rows[a]['Date']) or
            (day=='without_Mar31' and rows[a]['Date']!=MARCH)]
    for name,panel in [('all',()),('common',shifts)]+[(f'paired_{s}',(0,s)) for s in shifts[1:]]:
        eligible = [k for k in keys if all(predictions[k][s][0]['supported'] for s in panel)]
        for s in panel or shifts:
            c = Counter()
            for k in eligible:
                c.update(predictions[k][s][0])
            assert c['queries']==c['unknown_A']+c['bad_A']+c['no_B']+c['supported']
            assert c['supported']==c['weak']+c['candidate_tie']+c['alignment_tie']+c['issued']
            assert c['issued']==c['confirmed']+c['veto']+c['missing']
            out.append(dict(date=day,panel=name,shift=s,distinct_A=len({a for a,tb in eligible}),
                            unknown_B=len({b for a,tb in keys for b in bytag[tb] if start[b] is None}),
                            **{f:c[f] for f in fields}))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
