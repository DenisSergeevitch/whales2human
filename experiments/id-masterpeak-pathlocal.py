"""Local windows for all A rows. Catalogue loaded after candidate decisions."""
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
PAIRS = ('078ab','078ac','078bc','090ab','091ab','119ab','133ab')


def read(path,digest):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(path)
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def date(s):
    return datetime.strptime(s.replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date().isoformat()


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


def start(row):
    if not row['TagOnTime'] or not row['TsTo']:
        return None
    h,m,s = map(int,row['TagOnTime'].split(':'))
    t = D(row['TsTo'])
    return h*3600+m*60+s+t if t.is_finite() else None


def offsets(row,hide):
    n = int(row['nClicks'])-hide
    if n<2:
        return ()
    seq = [D(0)]
    for k in range(1,n):
        gap = D(row.get(f'ICI{k}') or 'NaN')
        if not gap.is_finite() or gap<=0:
            return ()
        seq.append(seq[-1]+gap)
    return tuple(seq)


def nearest(i,pool):
    if not pool:
        return None
    dist = {j:abs(clock[j]-clock[i]) for j in pool}
    least = min(dist.values())
    winners = [j for j in pool if dist[j]==least]
    return winners[0] if len(winners)==1 else None


def decide(i,pool):
    out = dict(near=nearest(i,pool),usable_near=None,prefix=None,confirmed=None,
               usable=(),suffix='none')
    if clock[i] is None:
        return dict(out,status='missing_start')
    if not pool:
        return dict(out,status='empty')
    if not prefix[i]:
        return dict(out,status='bad_a')
    eligible = tuple(j for j in pool if prefix[j])
    if not eligible:
        return dict(out,status='bad_b')
    out.update(usable=eligible,usable_near=nearest(i,eligible))
    paths = {j:solve(prefix[i],prefix[j]) for j in eligible}
    scores = {j:len(next(iter(paths[j]))) for j in eligible}
    high = max(scores.values())
    if high<2:
        return dict(out,status='weak')
    choices = [j for j in eligible if scores[j]==high]
    if len(choices)>1:
        return dict(out,status='row_tie')
    j, = choices
    if len(paths[j])>1:
        return dict(out,status='alignment_tie')
    seq, = paths[j]
    lags = [prefix[j][b]-prefix[i][a] for a,b in seq]
    lag = (max(lags)+min(lags))/2
    out.update(prefix=j,status='issued')
    x,y = offsets(rows[i],0),offsets(rows[j],0)
    if not x or not y:
        return dict(out,suffix='missing')
    assert prefix[i]==x[:-2] and prefix[j]==y[:-2]
    if all(abs(y[k]-x[k]-lag)<=EPS for k in (-2,-1)):
        return dict(out,suffix='pass',confirmed=j)
    return dict(out,suffix='veto')


rows = dict(enumerate(read(sys.argv[1],'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2))
clock = {i:start(r) for i,r in rows.items()}
prefix = {i:offsets(r,2) for i,r in rows.items()}
tags = defaultdict(list)
for i,r in rows.items():
    tags[r['Tag']].append(i)
decisions = []
for pair in PAIRS:
    a,b = ['sw'+pair[:3]+s for s in pair[-2:]]
    assert tags[a] and tags[b]
    for i in tags[a]:
        day = date(rows[i]['Date'])
        pool = tuple(j for j in tags[b] if clock[i] is not None and clock[j] is not None
                     and abs(clock[i]-clock[j])<=10 and day==date(rows[j]['Date']))
        decisions.append(dict(i=i,pair=(a,b),day=day,pool=pool,**decide(i,pool)))

# No catalogue-derived roster, alignment or timing correction above this line.
catalogue = read(sys.argv[2],'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
refs = defaultdict(list)
freq = Counter()
for r in catalogue:
    if r['table']!='S19A':
        continue
    (a,i),(b,j) = sorted([(r['tag'],int(r['line'])),(r['other_tag'],int(r['other_line']))])
    assert (a,b)==(rows[i]['Tag'],rows[j]['Tag'])
    refs[(a,b),i].append(j)
    freq[(a,b),j]+=1
for d in decisions:
    key = d['pair'],d['i']
    ids = refs[key]
    if not ids:
        label = 'unlisted'
    elif len(ids)>1 or freq[d['pair'],ids[0]]>1:
        label = 'ambiguous'
    else:
        label = 'unique'
    d.update(label=label,ref=ids[0] if label=='unique' else None)
assert sum(d['label']=='unique' for d in decisions)==455
assert sum(len(refs[d['pair'],d['i']]) for d in decisions)==461


def summarize(panel,items):
    c = Counter(r['status'] for r in items)
    result = dict(panel=panel,queries=len(items),unique_a=len({r['i'] for r in items}),
                  candidates=sum(len(r['pool']) for r in items),
                  singleton=sum(len(r['pool'])==1 for r in items),
                  multiple=sum(len(r['pool'])>1 for r in items),
                  near_tie=sum(bool(r['pool']) and r['near'] is None for r in items))
    for k in ('missing_start','empty','bad_a','bad_b','weak','row_tie','alignment_tie','issued'):
        result[k]=c[k]
    result.update(missing_suffix=sum(r['suffix']=='missing' for r in items),
                  failed_suffix=sum(r['suffix']=='veto' for r in items))
    unique = [r for r in items if r['label']=='unique']
    for label in ('unique','unlisted','ambiguous'):
        result[label] = sum(r['label']==label for r in items)
    result['ref_missing_start'] = sum(clock[r['i']] is None or clock[r['ref']] is None for r in unique)
    result['ref_inside'] = sum(r['ref'] in r['pool'] for r in unique)
    result['ref_outside'] = len(unique)-result['ref_inside']-result['ref_missing_start']
    result['ref_usable'] = sum(r['ref'] in r['usable'] for r in unique)
    for k in ('near','usable_near','prefix','confirmed'):
        calls = [r for r in items if r[k] is not None]
        result[k+'_calls'] = len(calls)
        for label in ('unlisted','ambiguous'):
            result[k+'_'+label] = sum(r['label']==label for r in calls)
        result[k+'_agree'] = sum(r[k]==r['ref'] for r in calls)
        result[k+'_disagree'] = sum(r['label']=='unique' and r[k]!=r['ref'] for r in calls)
        assert len(calls)==sum(result[k+'_'+s] for s in ('agree','disagree','unlisted','ambiguous'))
    for method,baseline in product(('prefix','confirmed'),('near','usable_near')):
        both = [r for r in unique if r[method] is not None and r[baseline] is not None]
        key = method+'_vs_'+baseline
        result[key+'_n'] = len(both)
        result[key+'_both_right'] = sum(r[method]==r['ref']==r[baseline] for r in both)
        result[key+'_gain'] = sum(r[method]==r['ref']!=r[baseline] for r in both)
        result[key+'_loss'] = sum(r[method]!=r['ref']==r[baseline] for r in both)
    return result


out = []
for day in ['all','omit_March31']+sorted({r['day'] for r in decisions}):
    panel = [r for r in decisions if day in ('all',r['day']) or
             (day=='omit_March31' and r['day']!='2015-03-31')]
    out.append(summarize(day,panel))
    for name,pred in [('singleton',lambda n:n==1),('multiple',lambda n:n>1)]:
        out.append(summarize(day+'_'+name,[r for r in panel if pred(len(r['pool']))]))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
