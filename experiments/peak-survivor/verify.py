"""Audit close-only event selection and singleton history with rational times."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
from runpy import run_path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
old = run_path(str(ROOT/'peak-restarts/check.py'))


def night(t):
    assert (t-72000)%86400 < 28800
    return (t-72000)//86400


def events():
    folder = ROOT/'who-clicks'
    _,groups,times,local,remote = old['inputs'](folder)
    levels = {i:Decimal(r['level']) for i,r in enumerate(old['table'](folder/'voices.csv.gz'),2)}
    _,pairs = old['comparisons'](groups,times,local,remote)
    close,wide = defaultdict(list),set()
    for (a,b,i,j,r),(p,q,h,k) in pairs.items():
        if 600<=abs(p-q)<2600:
            close[a,b,i,j].append((r,p,q,h,k))
        if 3400<=abs(p-q)<=15000:
            wide.add((a,b,i,j))
    both = wide.intersection(close)
    assert len(both)==230
    blocks = {times[a]//600 for a,b,i,j in both}
    nights = {night(times[a]) for a,b,i,j in both}

    @lru_cache(None)
    def anchor_graph(a,r):
        xs = [x[0] for x in local[a]]
        ys,lag = remote[a][r]
        good = {x for x,y in old['unique_pairs'](xs,ys,lag)}
        return [(x,x+lag,x in good) for x in xs if 15000<=x+lag<=5985000]

    def fraction(a,i,r,p,q,direction):
        centre = local[a][i-1][0]
        hits = []
        for x,y,ok in anchor_graph(a,r):
            if 500000<=direction*(x-centre)<=1500000:
                assert min(abs(y-p),abs(y-q))>=65000
                hits.append(ok)
        return Q(sum(hits),len(hits)) if len(hits)>=3 else None

    for key in close.keys()-wide:
        a,b,i,j = key
        observations = []
        for r,p,q,h,k in close[key]:
            if bool(h)==bool(k):
                continue
            def choose(d):
                x,y = fraction(a,i,r,p,q,d),fraction(b,j,r,p,q,d)
                return None if x is None or y is None or x==y else x>y
            level = None if levels[a]==levels[b] else levels[a]>levels[b]
            observations.append((r,bool(h),choose(-1),choose(1),p<q,level))
        t = times[a]
        yield t//600 not in blocks,night(t) not in nights,t//600,night(t),key,len(close[key]),observations


def summarize(rows):
    print('events blocks windows singletons',len(rows),len({r[2] for r in rows}),
          sum(r[5] for r in rows),sum(len(r[6]) for r in rows))
    for mode in ('early','late','common'):
        history = defaultdict(list)
        changing = defaultdict(set)
        for _,_,_,day,(a,b,i,j),_,obs in rows:
            scores = []
            for r,first,e,l,arrival,level in obs:
                if mode!='late' and e is None or mode!='early' and l is None:
                    continue
                assert level is not None
                if mode=='early':
                    changing[a,b,r].add(e)
                rules = ([e,l] if mode=='common' else [l if mode=='late' else e])+[arrival,level]
                scores.append([Q(first==x) for x in rules])
            if scores:
                history[day].append(scores)
        print(mode,'events by evening',sorted(map(len,history.values())))
        if mode=='early':
            print('changing groups',sum(len(g)==2 for g in changing.values()),'of',len(changing))
        if not history:
            continue
        flat = [row for day in history.values() for event in day for row in event]
        print('decisions and correct',len(flat),[int(sum(v)) for v in zip(*flat)])
        for k in range(len(flat[0])):
            means = [mean(mean(x[k] for x in ev) for ev in groups) for groups in history.values()]
            drop = [(sum(means)-v)/(len(means)-1) for v in means] if len(means)>1 else []
            print('rate and omissions',float(mean(means)),
                  *([float(min(drop)),float(max(drop))] if drop else []))


if __name__ == '__main__':
    data = list(events())
    for panel in [data,[r for r in data if r[0]],[r for r in data if r[1]]]:
        summarize(panel)
