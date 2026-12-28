"""Audit T-3378. Run with the same DATA directory as check.py."""
import runpy
import sys
from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import floor, log2
from pathlib import Path
from statistics import mean

source = runpy.run_path(str(Path(__file__).with_name("check.py")))
ticks = source["ticks"]
clip = source["category"]
days = defaultdict(list)
for (tag, rec), (own, _, clicks) in source["groups"].items():
    for index, (t, q, _) in enumerate(own):
        if not index:
            continue
        p = own[index-1][1]
        left = max(s for s in ticks[p] if s < t)
        if t-left > 30:
            continue
        cue = max((x for x in clicks if left < x[0] < t), default=None)
        past = [clip(sum(s < t for s in ticks[j])) for start, j, _ in own[:index]
                if start >= t-60]
        y = source["classes"][q]
        prob = (F(1+past.count(y), 6+len(past)) + (past[-1] == y))/2
        hit = int(cue[2] == y) if cue else prob
        days[tag[:3]].append((prob, hit))
        if "--rows" in sys.argv:
            print(tag, p, cue and cue[1], q, cue and cue[2], y, prob)


def average(sample, fn):
    return mean([sum(fn(p, h) for p, h in rows)/len(rows) for rows in sample])


def solve(sample):
    ratios = [[float(h/p-1) for p, h in rows] for rows in sample]
    def derivative(w):
        return sum(sum(x/(1+w*x) for x in xs)/len(xs) for xs in ratios)
    lo, hi = 0., 1.
    if derivative(0) > 0:
        for _ in range(60):
            mid = (lo+hi)/2
            if derivative(mid) > 0:
                lo = mid
            else:
                hi = mid
    return lo


def score(sample, w):
    return average(sample, lambda p, h: log2(1+w*float(h/p-1)))


def bound(sample, w):
    # Natural logs. Decimal.ln is correctly rounded. Add a conservative
    # allowance for the rounded ratio and log (ratios >= 1e-6 here).
    def slope(a):
        return average(sample, lambda p, h: (h-p)/(p+a*(h-p)))
    a = F(floor(w*10**6), 10**6)
    b = a + F(1, 10**6)
    assert b < 1 and (a == 0 or slope(a) >= 0) and slope(b) <= 0
    if not a and slope(a) <= 0:
        return 0
    with localcontext() as ctx:
        ctx.prec = 40
        def upper(r):
            assert F(1,10**6) <= r <= 10000
            return F((Decimal(r.numerator)/r.denominator).ln()) + F(1,10**30)
        def tangent(x, other):
            base = average(sample, lambda p,h: upper(1+x*(h/p-1)))
            return base + max(0, slope(x)*(other-x))
        top = min(tangent(a,b), tangent(b,a))
        return top / -upper(F(1,2))


sample = list(days.values())
assert sum(map(len,sample)) == 991
assert sum(h in (0,1) for rows in sample for _,h in rows) == 547
assert round(score(sample,.1),4) == -.0172
w = solve(sample)
ceiling = bound(sample,w)
flat = [[(float(p),float(h)) for p,h in rows] for rows in sample]
grid = max((average(flat, lambda p,h: log2(((1-i/1000)*p+i/1000*h)/p)), i)
           for i in range(1000))
assert grid[0] <= float(ceiling)+1e-14 and abs(grid[1]/1000-w) <= .001
print("best weight, gain, upper, grid", w, score(sample,w), float(ceiling), grid)
held = []
for day, rows in sorted(days.items()):
    train = [r for r in sample if r is not rows]
    weight = solve(train)
    held.append(score([rows],weight))
    print(day,len(rows),sum(h==1 for p,h in rows),sum(h==0 for p,h in rows),
          score([rows],.1),weight,score(train,weight),float(bound(train,weight)),held[-1])
print("held",mean(held))
print("slope at zero in natural units", float(average(sample, lambda p,h: h/p-1)))

# Post-review sensitivity. Uncued rows have h=p strictly inside (0,1).
for name, data in [("pooled", [[row for day in sample for row in day]]),
                   ("cued dates", [[(p,h) for p,h in day if h != p] for day in sample])]:
    best = solve(data)
    print(name, float(average(data, lambda p,h: h/p)), best, score(data,best))
