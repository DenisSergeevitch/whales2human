"""Prefix lag transfer to held-out suffixes in #3342 and duration-matched decoys."""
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


def times(r):
    t = D(r['TsTo'])
    if not t.is_finite():
        return []
    out = [t]
    for j in range(1, int(r['nClicks'])):
        gap = D(r.get('ICI'+str(j)) or 'NaN')
        if not gap.is_finite() or gap <= 0:
            break
        out.append(out[-1]+gap)
    return out


def reconstruct(root):
    data = read(root/'S19A/retagged.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read(root/'coda-pairs-62225543.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = dict(enumerate(data, 2))
    for r in rows.values():
        day = r['Date'].replace('מרץ','03').replace('מאי','05')
        assert datetime.strptime(day,'%d-%m-%Y').timetuple().tm_yday == int(r['Tag'][2:5])
        r['Date'] = day
    seq = {i:times(r) for i,r in rows.items()}
    by_tag = defaultdict(list)
    for i,r in rows.items():
        by_tag[r['Tag']].append(i)
        r['Duration'] = D(r['Duration'])
    raw = defaultdict(list)
    for p in pairs:
        if p['table']=='S19A':
            a,b = int(p['line']),int(p['other_line'])
            tags = p['tag'],p['other_tag']
            assert tags==tuple(sorted(tags))==(rows[a]['Tag'],rows[b]['Tag'])
            assert rows[a]['Date']==rows[b]['Date']
            raw[tags].append((a,b))
    out = []
    for links in raw.values():
        freq = Counter(i for link in links for i in link)
        for a,b in links:
            if freq[a]!=1 or freq[b]!=1:
                continue
            target = rows[b]
            candidates = []
            for j in by_tag[target['Tag']]:
                other = rows[j]
                if not other['REC'] or target['REC']==other['REC'] or target['nClicks']!=other['nClicks']:
                    continue
                gap = abs(target['Duration']-other['Duration'])
                if other['Duration']>0 and 20*gap<=target['Duration']:
                    candidates.append((gap,j))
            c = min(candidates)[1] if candidates else None
            out.append((a,b,c))
    assert len(out)==455
    return rows,seq,out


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


def score(a,b,rows,seq):
    if b is None:
        return 'missing',None
    x,y = seq[a],seq[b]
    if len(x)!=int(rows[a]['nClicks']) or len(y)!=int(rows[b]['nClicks']):
        return 'incomplete',None
    choices = best_prefix(x[:-2],y[:-2])
    if len(next(iter(choices)))<2:
        return 'short',None
    if len(choices)>1:
        return 'tie',None
    lags = [y[j]-x[i] for i,j in next(iter(choices))]
    lag = (min(lags)+max(lags))/2
    assert all(abs(q-lag)<=MS for q in lags)
    ok = {(i,j) for i,j in product((-2,-1),repeat=2) if abs(y[j]-x[i]-lag)<=MS}
    hits = 2 if {(-2,-2),(-1,-1)}<=ok else int(bool(ok))
    return 'issued',hits


def summary(label,records):
    r = dict(scope=label,links=len(records))
    for k,index in [('catalogue',3),('decoy',4)]:
        counts = Counter(rec[index][0] for rec in records)
        for status in ('missing','incomplete','short','tie','issued'):
            r[k+'_'+status] = counts[status]
        r[k+'_abstained'] = len(records)-counts['issued']
        for t,name in [(1,'any'),(2,'both')]:
            r[k+'_'+name] = sum((rec[index][1] or 0)>=t for rec in records)
    common = [rec for rec in records if rec[3][0]==rec[4][0]=='issued']
    r['common'] = len(common)
    for key,subset in [('selected',records),('common',common)]:
        cnt = Counter(rec[2] for rec in subset if rec[2] is not None)
        r[key+'_distinct_decoys'] = len(cnt)
        r[key+'_reused_decoys'] = sum(v>1 for v in cnt.values())
        r[key+'_max_uses'] = max(cnt.values(),default=0)
        r[key+'_distinct_B'] = len({rec[1] for rec in subset})
    for t,name in [(1,'any'),(2,'both')]:
        table = Counter((rec[3][1]>=t,rec[4][1]>=t) for rec in common)
        for key,pair in [('both_sides',(1,1)),('catalogue_only',(1,0)),('decoy_only',(0,1)),('neither',(0,0))]:
            r[name+'_'+key] = table[pair]
        assert sum(table.values())==len(common)
    return r


rows,seq,links = reconstruct(Path(sys.argv[1]))
records = [(a,b,c,score(a,b,rows,seq),score(a,c,rows,seq)) for a,b,c in links]
output = [summary('all',records)]
for date in sorted({rows[a]['Date'] for a,b,c in links}):
    output.append(summary(date,[rec for rec in records if rows[rec[0]]['Date']==date]))
special = [rec for rec in records if rec[:2]==(2678,2748)]
assert len(special)==1
output.append(summary('2678/2748',special))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)
