"""T-1118. Co-occurrence of the two historically common four-click labels."""
import csv
import sys
from collections import Counter,defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
from statistics import mean
import numpy as np

PIN = '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71'


def pool_data(path):
    if sha256(path.read_bytes()).hexdigest()!=PIN:
        raise ValueError('Unexpected S782M')
    history = defaultdict(lambda:defaultdict(Counter))
    groups = defaultdict(lambda:defaultdict(list))
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if int(r['nclicks'])!=4 or r['dialectname'] in ('NA',''):
                continue
            if any(float(r[f'ICI{i}'])<=0 for i in (1,2,3)):
                continue
            d = date(*(int(r[i]) for i in ('year','month','day')))
            area,voice = r['loc'],r['dialectname']
            t = int(r['codatype'])
            history[area,voice][d][t] += 1
            groups[d,area,voice,r['grpvar']][r['file']].append(t)
    print('eligible calls',sum(len(v) for a in groups.values() for v in a.values()),
          'pools',len(groups))
    reasons = Counter()
    for (d,area,voice,k),files in sorted(groups.items()):
        early = [v for day,v in history[area,voice].items() if day.year<d.year]
        if len(early)<2:
            reasons['history']+=1
            continue
        freq = Counter()
        for v in early:
            for t,n in v.items():
                freq[t]+=Fraction(n,v.total())
        pair = sorted(freq,key=lambda t:(-freq[t],t))[:2]
        if len(pair)!=2 or min(sum(t in v for v in early) for t in pair)<2:
            reasons['two dates']+=1
            continue
        if len(files)<2 or any(all(t not in v for v in files.values()) for t in pair):
            reasons['files or missing label']+=1
            continue
        print('pool',d,area,k,voice,pair,len(files))
        yield d,area,files,pair
    print('exclusions',dict(reasons))


def run(pools,limited):
    rng = np.random.default_rng(35)
    per_day = defaultdict(list)
    regions = defaultdict(set)
    area_scores = defaultdict(lambda:defaultdict(list))
    included = 0
    for d,loc,files,(a,b) in pools:
        types = [t for r in files.values() for t in r]
        n = len(types)
        x,y = types.count(a),types.count(b)
        # Each shuffled row is a fresh uniform permutation within this pool.
        sims = rng.permuted(np.tile(types,(9999,1)),axis=1)
        i = 0
        for file,values in files.items():
            m = len(values)
            window = sims[:,i:i+m]
            i += m
            if limited and not 3<=m<=10:
                continue
            included += m
            hit = int(a in values and b in values)
            null = Fraction(comb(n,m)-comb(n-x,m)-comb(n-y,m)+comb(n-x-y,m),comb(n,m))
            draws = (window==a).any(axis=1)&(window==b).any(axis=1)
            per_day[d].append((hit,null,draws,file))
            regions[loc].add(d)
            area_scores[loc][d].append(float(null)-hit)
    label = 'matched' if limited else 'main'
    daily = {}
    resample = []
    for d,rows in sorted(per_day.items()):
        obs,exp,sim,_ = zip(*rows)
        daily[d] = mean(obs),mean(exp)
        resample.append(np.mean(sim,axis=0))
        if '--dates' in sys.argv:
            print('date',d,len(rows),*(f'{float(x):.8f}' for x in daily[d]))
    observed,expected = map(mean,zip(*daily.values()))
    score = float(expected)-float(observed)
    null_draws = float(expected)-np.mean(resample,axis=0)
    p = (1+np.sum(null_draws>=score-1e-12))/10000
    print(label,'rows',included,'files',sum(map(len,per_day.values())),'dates',len(daily),
          'years',len({d.year for d in daily}),'means',f'{float(observed):.9f}',f'{float(expected):.9f}')
    print('deficit',score,'p',p,'null quantiles',np.quantile(null_draws,[.025,.95,.975]))
    for area,dates in sorted(regions.items()):
        own = mean(mean(v) for v in area_scores[area].values())
        print('area alone',area,'dates',len(dates),'deficit',own)
        keep = [d for d in daily if d not in dates]
        if keep:
            print('area',area,len(dates),'gain excluding shared dates too',mean(float(daily[d][1])-daily[d][0] for d in keep))
    print('files with both',sum(x[0] for day in per_day.values() for x in day),
          'expected',sum(float(x[1]) for day in per_day.values() for x in day))
    print('range',min(daily),max(daily),'positive days',sum(b>a for a,b in daily.values()))
    worst = min(daily,key=lambda d:daily[d][1]-daily[d][0])
    print('counterexample',worst,*(float(x) for x in daily[worst]))


if __name__=='__main__':
    cases = list(pool_data(Path(sys.argv[1])))
    run(cases,False)
    run(cases,True)


def challenge(cases):
    # Post-score diagnostic. With the same pools, do other present pairs
    # also have fewer joint occurrences than their exact random reference?
    from itertools import combinations
    dates = defaultdict(list)
    for d,loc,files,(a,b) in cases:
        counts = Counter(t for values in files.values() for t in values)
        n = counts.total()
        other = [pair for pair in combinations(sorted(counts),2) if set(pair)!={a,b}]
        if not other:
            continue
        for values in files.values():
            m = len(values)

            def gap(x,y):
                u,v = counts[x],counts[y]
                p = 1-(comb(n-u,m)+comb(n-v,m)-comb(n-u-v,m))/comb(n,m)
                return p-int(x in values and y in values)

            dates[d].append((gap(a,b),mean(gap(*p) for p in other)))
    mu = [mean(mean(v[j] for v in day) for day in dates.values()) for j in (0,1)]
    print('additional diagnostic',len(dates),sum(map(len,dates.values())),*mu)


if __name__=='__main__':
    challenge(cases)
