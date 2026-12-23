"""Recount all same-day origin pairs by endpoint bins and direct comparison."""
import sys
from collections import defaultdict
from itertools import combinations
from math import floor, sqrt

days = 'pm13_061 sw02_238 sw02_239 sw02_240 sw03_165 sw03_197 sw03_206 sw03_249 sw03_253 sw14_119'.split()
tags = defaultdict(set)
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, t, k, _ = line.split()
        if k[1:9] in days:
            tags[k.strip('"')].add(float(t))


def generate(tag, n):
    t = sorted(tags[tag])
    for i in range(len(t)-n+1):
        times = t[i:i+n]
        g = [y-x for x, y in zip(times, times[1:])]
        if min(g) < .1 or max(g) > 2:
            continue
        mu = sum(g)/len(g)
        if sum((x-mu)**2 for x in g) <= len(g)*.025**2:
            continue
        yield i, tuple(u-t[i] for u in times[1:])


def join(a, b, skip):
    buckets = defaultdict(list)
    for j, times in generate(b, 7 if skip else 8):
        buckets[floor(times[-1]*100), floor(times[-2]*100)].append((j, times))
    for i, times in generate(a, 8):
        for k in range(6) if skip else [None]:
            p = times[:k]+times[k+1:] if skip else times
            for u in range(floor((p[-1]-.002)*100), floor((p[-1]+.002)*100)+1):
                for v in range(floor((p[-2]-.002)*100), floor((p[-2]+.002)*100)+1):
                    for j, q in buckets.get((u, v), []):
                        if all(abs(x-y) <= .002 for x, y in zip(p, q)):
                            yield i, j


for day in days:
    for a, b in combinations(sorted(k for k in tags if k.startswith(day)), 2):
        hit = set(join(a, b, False))
        other = set(join(a, b, True)) | {(j, i) for i, j in join(b, a, True)}
        print(a, b, len(hit), len(hit | other), sorted(other-hit))
