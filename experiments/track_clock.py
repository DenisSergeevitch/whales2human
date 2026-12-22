"""Vary evaluation cell origins only. Hold the original development fit fixed."""
from collections import defaultdict
from math import fsum
from pathlib import Path
import json
import runpy
import sys

roles = runpy.run_path(str(Path(__file__).with_name("track_roles.py")))
src = roles["records"]
WIDTH = 10**11


def bounds(parts):
    # Keep the best and worst sum at each attainable issue count.
    totals = {0: (0., 0.)}
    for section in parts:
        new = {}
        for a, (lo, hi) in totals.items():
            for n, low, high in section:
                x, y = lo + low, hi + high
                if a+n in new:
                    l, h = new[a+n]
                    x, y = min(x,l), max(y,h)
                new[a+n] = x,y
        totals = new
    return min(l/n for n,(l,h) in totals.items()), max(h/n for n,(l,h) in totals.items())


def measure(items, fits):
    changes = defaultdict(list)
    by_day = defaultdict(list)
    for i, (d,seq,choices) in enumerate(items):
        by_day[d].append(i)
        cache = {}
        for shift in sorted({t % WIDTH for t,n,r in seq} | {0}):
            values = []
            for who in choices:
                eps = src["episodes"](seq, who, 1, shift)
                key = tuple(tuple((t-e[0][0],r) for t,r in e) for e in eps)
                if key not in cache:
                    cache[key] = roles["evaluate"](fits, eps, 1)
                values.append(cache[key])
            n, = {v["n"] for v in values}
            gains = [v["gain"] for v in values]
            changes[shift].append((i,(n,min(gains),max(gains))))
    days = sorted(by_day)
    current = {}
    choices = defaultdict(set)
    minima = []
    omit = []
    for shift, events in sorted(changes.items()):
        for i, result in events:
            current[i] = result
            choices[i].add(result)
        daily = []
        for d in days:
            q = [current[i] for i in by_day[d]]
            daily.append(fsum(v[1] for v in q) / sum(v[0] for v in q))
        minima.append((fsum(daily)/len(days),shift))
        omit.append(((fsum(daily)-max(daily))/(len(days)-1),shift))
    separate = {d:bounds([choices[i] for i in by_day[d]]) for d in days}
    low = [v[0] for v in separate.values()]
    return dict(origins=len(minima), common=min(minima), common_omit=min(omit), independent=fsum(low)/len(days),
                independent_omit=(fsum(low)-max(low))/(len(days)-1), days=separate)


def run(data):
    panels = src["sections"](data)
    train = [(d, ep) for d,s,c in panels["dev"] for ep in src["episodes"](s,c[0],1)]
    fits = roles["model"]["train"](train,1)
    for key in ("later","alt"):
        print(json.dumps(dict(panel=key,**measure(panels[key],fits)),allow_nan=False),flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:] == ["--test"]:
        assert bounds([[(1,1,1),(3,2,2)],[(1,5,5)]]) == (1.75,3.)
        print("Variable issue count check passed")
    elif len(sys.argv) != 2:
        raise SystemExit("Pass --test or the root of the data directory")
    else:
        run(sys.argv[1])
