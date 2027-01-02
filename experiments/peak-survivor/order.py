"""Recount mode M order using independent rational projections."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from runpy import run_path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]


def matched():
    old = run_path(str(ROOT/'peak-restarts/check.py'))
    folder = ROOT/'who-clicks'
    _,groups,times,local,remote = old['inputs'](folder)
    levels = {i:Decimal(row['level']) for i,row in enumerate(old['table'](folder/'voices.csv.gz'),2)}
    _,pairs = old['comparisons'](groups,times,local,remote)
    events = defaultdict(lambda:defaultdict(list))
    for (a,b,i,j,r),(p,q,h,k) in pairs.items():
        gap = abs(p-q)
        if 600<=gap<2600:
            arm = 'close'
        elif 3400<=gap<=15000:
            arm = 'wide'
        else:
            continue
        x,y = local[a][i-1][0],local[b][j-1][0]
        assert x!=y and p!=q and times[a]==times[b]
        level = None if levels[a]==levels[b] else levels[a]>levels[b]
        events[a,b,i,j][arm].append((int(h>0)+int(k>0),h>0,p<q,x<y,level))
    for key,arms in events.items():
        if len(arms)==2:
            assert (times[key[0]]-20*3600)%86400 < 8*3600
            yield (times[key[0]]-20*3600)//86400,arms


def summarize(events,arm):
    counts,flips = Counter(), Counter()
    scores = defaultdict(list)
    for night,arms in events:
        for n,first,remote,local,level in arms[arm]:
            counts[n] += 1
            if n==1 and remote!=local:
                flips[remote==first] += 1
        for index,name in enumerate(('remote','local','level'),2):
            trials = [r[index]==r[1] for r in arms[arm] if r[0]==1 and r[index] is not None]
            if trials:
                scores[name,night].append((sum(trials),len(trials)))
    print(arm,'zero one two',*(counts[i] for i in range(3)),
          'reversal remote/local wins',flips[True],flips[False])
    for name in ('remote','local','level'):
        groups = [rows for (method,night),rows in sorted(scores.items()) if method==name]
        ratios = [mean(Fraction(x,n) for x,n in rows) for rows in groups]
        print(name,'right decided',*(sum(row[i] for rows in groups for row in rows) for i in (0,1)))
        print('events per night and scores',[(len(g),round(float(r),7)) for g,r in zip(groups,ratios)])
        for cutoff in (1,10):
            keep = [r for g,r in zip(groups,ratios) if len(g)>=cutoff]
            if len(keep)>1:
                omit = [(sum(keep)-r)/(len(keep)-1) for r in keep]
                print('minimum events, nights, mean, omission range',cutoff,len(keep),
                      float(mean(keep)),float(min(omit)),float(max(omit)))


if __name__ == '__main__':
    data = list(matched())
    assert len(data)==230
    for side in ('close','wide'):
        summarize(data,side)
