"""Prefix-only timing diagnostic on catalogue-selected S19A links."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D, getcontext
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import sys

getcontext().prec = 60
EPS = D('.001')
EXAMPLES = [(2678,2748),(2679,2749),(2686,2756),(2696,2766)]


def read(path,digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(path)
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def date(s):
    return datetime.strptime(s.replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date().isoformat()


def clocks(r):
    t = [D(r['TsTo'])]
    for j in range(1,int(r['nClicks'])):
        g = D(r.get(f'ICI{j}') or 0)
        if not g.is_finite() or g<=0:
            return []
        t.append(t[-1]+g)
    return t


def best(chains):
    n = max(map(len,chains))
    return {p for p in chains if len(p)==n}


def solve(x,y):
    lag = {(i,j):b-a for i,a in enumerate(x) for j,b in enumerate(y)}
    global_best = {()}
    for lower in sorted(set(lag.values())):
        allowed = {p for p,v in lag.items() if lower<=v<=lower+2*EPS}

        @lru_cache(None)
        def chains(i,j):
            options = {()}
            for u,v in allowed:
                if u>=i and v>=j:
                    options.update(((u,v),)+tail for tail in chains(u+1,v+1))
            return best(options)

        global_best = best(global_best | chains(0,0))
    # Independent DP. Sweep possible maximum lags instead of minima.
    verify = {()}
    for upper in set(lag.values()):
        dp = [[{()} for _ in range(len(y)+1)] for _ in range(len(x)+1)]
        for i,j in product(range(len(x)),range(len(y))):
            pool = dp[i+1][j] | dp[i][j+1]
            if upper-2*EPS<=lag[i,j]<=upper:
                pool.update(p+((i,j),) for p in dp[i][j])
            dp[i+1][j+1] = best(pool)
        verify = best(verify | dp[-1][-1])
    assert global_best==verify
    return global_best


def held(x,y,lag):
    edges = {(i,j) for i,j in product(range(2),repeat=2) if abs(y[j]-x[i]-lag)<=EPS}
    score = 2 if {(0,0),(1,1)}<=edges else int(bool(edges))
    j = count = 0
    for a in x:
        while j<2 and y[j]<a+lag-EPS:
            j+=1
        if j<2 and y[j]<=a+lag+EPS:
            j+=1
            count+=1
    assert count==score
    return score


def evaluate(i,j):
    x,y = clocks(rows[i]),clocks(rows[j])
    r = dict(status='incomplete')
    if not x or not y:
        return r
    if min(len(x),len(y))<4:
        return dict(status='short')
    opts = solve(x[:-2],y[:-2])
    seq = min(opts)
    r.update(support=len(seq),maxima=len(opts))
    if len(seq)<2:
        return dict(r,status='low')
    if len(opts)>1:
        return dict(r,status='tie')
    vals = [y[b]-x[a] for a,b in seq]
    lag = (min(vals)+max(vals))/2
    first = y[0]-x[0]
    return dict(r,status='issued',shift=any(a!=b for a,b in seq),start=(0,0) in seq,
                far=abs(lag-first)>EPS,prefix=held(x[-2:],y[-2:],lag),
                first=held(x[-2:],y[-2:],first),
                positions=' '.join(f'{a+1}:{b+1}' for a,b in seq))


rows = dict(enumerate(read(sys.argv[1],'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
pairs = read(sys.argv[2],'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
catalogue = defaultdict(list)
for r in pairs:
    if r['table']=='S19A':
        (a,i),(b,j) = sorted([(r['tag'],int(r['line'])),(r['other_tag'],int(r['other_line']))])
        assert a!=b and rows[i]['Tag']==a and rows[j]['Tag']==b
        assert date(rows[i]['Date'])==date(rows[j]['Date'])
        catalogue[a,b].append((i,j))
records = []
for links in catalogue.values():
    used = Counter(i for link in links for i in link)
    for i,j in links:
        status = evaluate(i,j) if used[i]==used[j]==1 else dict(status='reuse')
        records.append(dict(status,date=date(rows[i]['Date']),link=(i,j)))
dates = sorted({r['date'] for r in records})
assert len(dates)==5 and len(records)==461 and sum(r['status']!='reuse' for r in records)==455
out = []


def emit(panel,seq,example=False):
    c = Counter(r['status'] for r in seq)
    issued = [r for r in seq if r['status']=='issued']
    n = len(seq)-c['reuse']
    stats = dict(panel=panel,excluded_reuse=c['reuse'],unique=n,incomplete=c['incomplete'],
                 short=c['short'],low=c['low'],tie=c['tie'],issued=len(issued),
                 coverage=len(issued)/n if n else '')
    for k in ('prefix','first'):
        stats[k+'_marks'] = sum(r[k] for r in issued)
    for label,cut in [('both',2),('any',1)]:
        for k in ('prefix','first'):
            stats[k+'_'+label] = sum(r[k]>=cut for r in issued)
        stats[label+'_gain'] = sum(r['prefix']>=cut>r['first'] for r in issued)
        stats[label+'_loss'] = sum(r['first']>=cut>r['prefix'] for r in issued)
        assert stats['prefix_'+label]-stats['first_'+label]==stats[label+'_gain']-stats[label+'_loss']
    for k in ('support','maxima','positions'):
        stats[k] = seq[0].get(k,'') if example else ''
    out.append(stats)


emit('all',records)
issued = [r for r in records if r['status']=='issued']
for d in dates:
    emit('only_'+d,[r for r in records if r['date']==d])
    emit('omit_'+d,[r for r in records if r['date']!=d])
for flag in ('shift','start','far'):
    for val in (True,False):
        subset = [r for r in issued if r[flag]==val]
        label = f'{flag}_{int(val)}'
        emit(label,subset)
        for d in dates:
            emit(label+'_'+d,[r for r in subset if r['date']==d])
for i,j in EXAMPLES:
    emit(f'example_{i}_{j}',[r for r in records if r['link']==(i,j)],True)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
