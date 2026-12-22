"""Rebuild the sample forward from A and rescore using saved log odds."""
from bisect import bisect_left
from collections import defaultdict
import csv
from math import exp, isfinite
from pathlib import Path
from statistics import mean
import sys

import rdata

data = rdata.read_rda(Path(sys.argv[1]) / "Supplementary_data.Rdata")
m = data["mtab"]
m["eligible"] = data["fitBool_baseline"]
with open(sys.argv[2]) as f:
    saved = list(csv.DictReader(f))
lookup = {(int(x["cue"]), int(x["row"])): x for x in saved}
assert len(saved) == len(lookup)


def eligible(g, i):
    return (5 <= i < len(g) and all(r.eligible and isfinite(r.depth_first)
            for r in g[i-5:i+1]) and all(isfinite(r.fluken) and r.BUZZ_pres in (0, 1)
            for r in g[i-5:i]))


errors = defaultdict(list)
for tags in ("241a 241b", "244a 245a", "255b 255c", "259a 259b"):
    pair = [list(m[m.ind == "sw19_"+name].itertuples()) for name in tags.split()]
    for a, b in (pair, pair[::-1]):
        clock = [r.datetime for r in b]
        for j, end in enumerate(a):
            i = bisect_left(clock, end.datetime+60)
            if i+1 >= len(b) or clock[i]-end.datetime >= 120:
                continue
            if not eligible(a, j) or not eligible(b, i) or not b[i+1].eligible:
                continue
            z, now, nxt = end.depth_first, b[i].depth_first, b[i+1].depth_first
            if min(now, z)<100 or abs(now-z)<10 or not isfinite(nxt):
                continue
            past = [r.depth_first for r in b[i-5:i+1]]
            y = nxt >= max(past)+10 if now>z else nxt <= min(past)-10
            x = lookup.pop((a[j-1].Index, b[i].Index))
            k = bisect_left(clock, a[j-1].datetime)
            if clock[k] > a[j-1].datetime:
                k -= 1
            prior = b[k].depth_first-b[k-1].depth_first
            assert abs((prior if now>z else -prior)-float(x["pre"])) < 1e-9
            flag = a[j-1].BUZZ_pres
            assert y == int(x['y']) and flag == float(x['buzz'])
            odds = exp(float(x['s']))
            adjusted = odds * 1.5**(flag-1/(1+exp(-float(x['u']))))
            losses = [(v/(1+v)-y)**2 for v in (odds, adjusted)]
            assert abs(losses[0]-losses[1]-float(x['gain'])) < 1e-12
            errors[b[i].ind].append(losses)
assert not lookup and len(errors) == 8
print(len(saved), *map(mean, zip(*(list(map(mean, zip(*g))) for g in errors.values()))))
