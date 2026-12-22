"""T-1125. Re-read S02, replace row labels directly, check score contrasts."""
import csv
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from math import log2
from pathlib import Path
from random import Random
from statistics import mean
import sys


def load(source):
    assert sha256(source.read_bytes()).hexdigest() == (
        "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    seen = defaultdict(set)
    out = []
    with source.open(encoding="utf-8-sig") as f:
        it = csv.reader(f)
        next(it)
        for r in it:
            try:
                day = date.fromisoformat(r[6])
                n, code = int(r[10]), int(r[2])
                if (day.year != int(r[5]) or r[0] in {"#N/A","","NA"} or not 3<=n<=10):
                    continue
                times = [Decimal(t) for t in r[12:11+n]]
            except (ValueError,ArithmeticError):
                continue
            if min(times)<=0:
                continue
            g = tuple(int(t*10**12) for t in times)
            assert all(t*10**12 == x for x,t in zip(g,times))
            old = seen[day,n]
            if any(max(abs(i-j) for i,j in zip(g,h)) < 2_000_000_000 for h in old):
                continue
            old.add(g)
            out.append((r[4],day.year,r[0],day,r[3],(n,code),sum(g)))
    return out


def avg(series):
    return [mean(xs) for xs in zip(*series)]


def weighted(series):
    areas = defaultdict(lambda:defaultdict(list))
    for (loc,yr,a,b),row in series.items():
        areas[loc][yr].append(row)
    results = [avg([avg(v) for v in years.values()]) for years in areas.values()]
    return avg(results)


def run(rows,seed):
    rng = Random(seed)
    primary, sensitivity, scarce, marginal = {},{},{},{}
    expanded = {}
    total = Counter()
    for site,year in sorted({r[:2] for r in rows}):
        here = [r for r in rows if r[:2]==(site,year)]
        past = [r for r in rows if r[1]<year and r[0]!=site]
        local = Counter(r[5] for r in rows if r[0]==site and r[1]<year)
        labels = {r[2] for r in here} & {r[2] for r in past}
        for a,b in combinations(sorted(labels),2):
            cell = site,year,a,b
            hist = [Counter(r[5] for r in past if r[2]==c) for c in (a,b)]
            joint = hist[0]+hist[1]
            common = hist[0] & hist[1]
            targets = {}
            for k in sorted(common):
                if k[0] not in targets or joint[k] > joint[targets[k[0]]]:
                    targets[k[0]] = k
            mark = set()
            for k in joint.keys()-common.keys():
                if len({r[3] for r in past if r[2] in (a,b) and r[5]==k})>1:
                    mark.add(k)
            probs = []
            for h in hist:
                probs.append({n:1+sum(1+h[k] for k in joint if k[0]==n) for n in range(3,11)})
            tables, status, bits, triples = [],[],[],[]
            matched = wasted = distinctive = replaceable = 0
            for i,c in enumerate((a,b)):
                def gain(seq):
                    likelihood = [.5,.5]
                    previous = .5
                    result = []
                    for k in seq:
                        for j in [0,1]:
                            likelihood[j] *= (1+hist[j][k])/probs[j][k[0]]
                        p = likelihood[i]/sum(likelihood)
                        result.append(log2(p)-log2(previous))
                        previous = p
                    return result

                conflict = {r[3] for r in here if r[2]==(b,a)[i]}
                test = [r for r in here if r[2]==c and r[3] not in conflict]
                days = Counter(r[3] for r in test)
                strata = defaultdict(list)
                groups = defaultdict(set)
                for r in test:
                    strata[r[3],r[5][0],r[6]//10**11].append(r)
                    groups[r[4],r[3]].add(r[5])
                measures = [Counter() for _ in range(6)]
                side = [[],[]]
                allpairs = fair = 0
                for (d,n,_),values in strata.items():
                    weight = 1/(days[d]*len(days))
                    denom = sum(v for k,v in local.items() if k[0]==n)
                    rare = [v for v in values if 0 < 20*local[v[5]] <= denom]
                    usual = [v for v in values if 5*local[v[5]] >= denom > 0]
                    for v,w in zip(rare,usual):
                        side[0].append(v)
                        side[1].append(w)
                    yes = [r[5] for r in values if r[5] in mark]
                    no = [r[5] for r in values if r[5] not in mark]
                    distinctive += len(yes)
                    if n in targets:
                        replaceable += len(yes)
                    pairs = min(len(yes),len(no)) if n in targets else 0
                    allpairs += pairs
                    for idx,k in enumerate(yes+no):
                        flags = [False]*6
                        flags[5] = idx<len(yes) and n in targets
                        if idx<pairs:
                            flags[1] = True
                            flags[3] = no[idx]!=targets[n]
                            fair += flags[3]
                        if len(yes)<=idx<len(yes)+pairs:
                            flags[2] = True
                            flags[4] = k!=targets[n]
                        for m,f in zip(measures,flags):
                            m[targets[n] if f else k] += weight
                if side[0]:
                    def rate(v):
                        return sum(gain([r[5]])[0] for r in v)*1e12/sum(r[6] for r in v)
                    bits.append([rate(side[0]),rate(side[1]),rate(side[0]+side[1])])
                tables.append(measures)
                matched += allpairs
                wasted += allpairs-fair
                status.append((allpairs,fair))
                seqs = []
                for _,keys in sorted(groups.items()):
                    need = Counter(k[0] for k in keys)
                    if len(keys)<3 or any(sum(k[0]==n for k in hist[i])<min(3,v)
                                         for n,v in need.items()):
                        continue
                    for _ in range(128):
                        obs = rng.sample(sorted(keys),3)
                        control = []
                        for n,k in obs:
                            options = sorted(t for t in hist[i] if t[0]==n and t not in control)
                            control.append(options[rng.randrange(len(options))])
                        seqs.append(gain(obs)+gain(control)+gain([obs[0]]*3))
                if seqs:
                    triples.append(avg(seqs))
            if len(bits)==2:
                scarce[cell] = avg(bits)
            if len(triples)==2:
                marginal[cell] = avg(triples)
            if seed==42 and min(x[0] for x in status):
                # TV from the common probability mass instead of the L1 difference.
                dist = [1-sum((x & y).values()) for x,y in zip(*tables)]
                primary[cell] = dist[:3]+[dist[2]-dist[1]]
                expanded[cell] = [dist[5]]
                print("coverage",*cell,matched,distinctive,replaceable,f"{dist[5]:.8f}")
                total.update(pairs=matched,no_change=wasted)
                if min(x[1] for x in status):
                    sensitivity[cell] = [dist[0],dist[3],dist[4],dist[4]-dist[3]]
                print("TV",*cell,*[f"{x:.8f}" for x in primary[cell]])
    if seed==42:
        print("exposure",total)
        for name,v in zip(["replace","rare","sequence","changed_only","expanded"],
                          [primary,scarce,marginal,sensitivity,expanded]):
            print("counts",name,len(v),len({k[0] for k in v}),len({k[:2] for k in v}))
            print("overall",name,*[f"{x:.8f}" for x in weighted(v)])

    def difference(table):
        v = weighted(table)
        return (v[0]-v[2])-(v[3]-v[5])
    drop = [difference({k:r for k,r in marginal.items() if k[0]!=area})
            for area in sorted({k[0] for k in marginal})]
    print("seed",seed,*[f"{x:.8f}" for x in (difference(marginal),min(drop),max(drop))])


if __name__=="__main__":
    rows = load(Path(sys.argv[1]))
    print("kept",len(rows))
    for seed in range(42,51):
        run(rows,seed)
