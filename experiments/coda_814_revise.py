"""22 December 2026. After scoring, check order, interference and possible H4 gain."""
import csv
import math
import runpy
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

import numpy as np

here = Path(__file__).resolve()
public = here.stem.startswith("coda_")
source = runpy.run_path(str(here.with_name("coda_814.py" if public else "main.py")))
other = runpy.run_path(str(here.with_name("coda_814_check.py" if public else "check.py")))
table = Path(sys.argv[1])
source["verify"](table,source["TABLE"])


def marks(tag):
    with table.open(newline='') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if r['Tag']=='sw'+tag:
                t = F(r['TsTo'])
                g = [F(r.get('ICI'+str(j)) or 0) for j in range(1,int(r['nClicks']))]
                yield i,t,t+sum(g)


def vote(x):
    return float(x>0)+0.5*float(x==0)


def compute(tag):
    fs,a,m = source["sensors"](tag)
    rows = source["calls"](table,tag)
    check = other['calls'](table,tag)
    assert rows==check
    ref = {k:(n,s) for k,n,s in other['evaluate'](check,fs,a,m)}
    intervals = list(marks(tag))

    def measure(r,shift):
        levels,flags = [],[]
        for u,v in ((r.t-2,r.t-1),(r.t-1,r.t),(r.t,r.t+F(1,2)),(r.end,r.end+F(1,2))):
            left,right = u-shift,v-shift
            flags.append(any(i!=r.line and t<right and last>=left for i,t,last in intervals))
            x = a[math.ceil(left*fs):math.ceil(right*fs)]
            levels.append(math.log(math.sqrt(mean(math.dist(p,q)**2 for p,q in pairwise(x)))+1e-10))
        b,p,d,e = levels
        return (p-b,p-d,e-d), (p,-d,e), flags

    out = defaultdict(list)
    overlap = 0
    overrides = []
    for f,l in source['pair'](rows):
        overlap += int(f.end>=l.t-1)
        who = 1 if f.own else -1
        delta,level = [],[]
        busy = [False]*4
        for shift in (0,8):
            g,h,j = measure(f,shift)
            x,y,z = measure(l,shift)
            delta.append([who*(p-q) for p,q in zip(g,x)])
            level.append([who*(p-q) for p,q in zip(h,y)])
            busy = [p or q or r for p,q,r in zip(busy,j,z)]
            if shift == 0:
                actual_clear = not any(busy[:2])
        # Post hoc H1 vs level, keeping all original matches. No shifted window veto.
        h1 = [vote(delta[0][0]), vote(level[0][0]), int(f.own)]
        if actual_clear:
            out['actual1'].append(h1)
        if f.end >= l.t-1:
            out['intrusion1'].append(h1)
        def record(k,values,windows):
            out['all'+str(k)].append(values+[int(f.own)])
            if not any(busy[i] for i in windows):
                out['clear'+str(k)].append(values+[int(f.own)])
        for j in range(3):
            record(j+1,[vote(delta[0][j]),vote(level[0][j]),vote(delta[1][j]),0.5],[j,j+1])
        past = [r.pulse for r in rows if r.end<f.t and r.own and r.pulse]
        if len(past)<3 or f.pulse is None or l.pulse is None:
            continue
        typical = median(past[-3:])
        pulse = vote(who*(abs(l.pulse-typical)-abs(f.pulse-typical)))
        def combined(v):
            return vote(v[0]) if abs(v[0])>math.log(2) else pulse
        record(4,[combined(delta[0]),vote(delta[0][0]),pulse,combined(delta[1]),0.5],[0,1])
        if abs(delta[0][0])>math.log(2):
            overrides.append(1-pulse)
    print('preparation',tag,overlap,len(out['all1']))
    for j in range(1,5):
        n,s = ref['main'+str(j)]
        entries = out['all'+str(j)]
        assert n==len(entries)
        np.testing.assert_allclose(np.mean(entries,axis=0)[:-1],s,rtol=0,atol=1e-10)
    bound = sum(overrides)/len(out['all4'])
    subset = mean(overrides) if overrides else float('nan')
    print('ceiling',tag,len(out['all4']),len(overrides),sum(overrides),bound,subset)
    return out,[overlap,len(overrides),sum(overrides),bound,subset]


def fmt(x):
    return ' '.join(f'{z:.6f}' for z in x)


for panel,tags in [('dev',source['DEV']),('later',source['LATER'])]:
    values,counts = zip(*(compute(t) for t in tags))
    c = np.array(counts)
    print('limits',panel,fmt(c[:,:3].sum(0)),fmt(np.nanmean(c[:,3:],0)))
    for k in sorted(set().union(*values)):
        days = []
        cases = 0
        for t,v in zip(tags,values):
            if v[k]:
                s = np.mean(v[k],axis=0)
                print('day',t,k,len(v[k]),fmt(s))
                days.append(s)
                cases += len(v[k])
        z = np.array(days)
        adv = z[:,0]-z[:,-1]
        leave = [(adv.sum()-g)/(len(days)-1) for g in adv] if len(days)>1 else [float('nan')]
        print(panel,k,cases,len(days),fmt(z.mean(0)),'order_wins',int((adv>0).sum()),
              'range',fmt([min(leave),max(leave)]))
        if k.endswith('2'):
            print('rise',panel,k,fmt(1-z.mean(0)[:2]))
print('All original panel inputs agree with the independent implementation.')
