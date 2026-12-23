"""Post-review description of the labels and gaps used by the timing replay."""
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import median
import json
import runpy
import sys

c = runpy.run_path(str(Path(__file__).with_name("burst_clocks.py")))
S = 10**6


def count(data):
    lib, streams, ends, cuts = c["read"](data)
    g = cuts["none"][1][0][0]
    dev, later = lib["DEV"], lib["LATER"]
    for extra in (0, 30):
        stops = {tag: ends[tag] + extra*S for tag in dev}
        n = sum(not r[2] and r[3][0] <= stops[tag] for tag in dev for r in streams[tag])
        yield dict(seconds_before_stop=30-extra, openings=n, fit=c["train"](streams, stops, dev))
    gaps = [[], []]
    events = Counter()
    cost = 0
    for tag in dev:
        t = c["tape"](streams[tag], ends[tag], g)
        marks = sorted({v for v in t.other_clicks if v<=ends[tag]})
        starts = Counter(v for v in t.other if v<=ends[tag])
        cost += sum(abs(1-starts[v]) for v in marks)
        for a,b in pairwise(marks):
            events[b-a+1] += 1 if starts[b] else -1
    counts = []
    for threshold in range(1,800001):
        cost += events[threshold]
        if threshold>=530000:
            counts.append(cost)
    assert min(counts)==cuts["none"][0]
    yield dict(training_grid_us=[530000,800000], minimum=min(counts), maximum=max(counts))
    for clip in (False,True):
        calls = [[v for v in seq if not clip or v<=ends.get(tag,c["BIG"])]
                 for tag in dev+later for _,_,role,seq in streams[tag] if not role]
        calls = [seq for seq in calls if seq]
        within = [b-a for seq in calls for a,b in pairwise(seq)]
        yield dict(clipped=clip, calls=len(calls), intervals=len(within),
                   reaches=sum(v>=g for v in within),
                   affected=sum(any(b-a>=g for a,b in pairwise(seq)) for seq in calls))
    for tag in later:
        # At coincident times count a true opening first, mirroring mark_errors.
        marks = sorted((m, int(j!=0)) for _,_,role,seq in streams[tag] if not role
                       for j,m in enumerate(seq))
        assert not marks[0][1]
        for (a,_),(b,inside) in pairwise(marks):
            gaps[1-inside].append(b-a)
    for opening,v in enumerate(gaps):
        yield dict(opening=opening, finite=len(v), reaches=sum(d>=g for d in v),
                   median_us=median(v), ties=v.count(0))
    full = {tag:c["BIG"] for tag in later}
    yield dict(later_descriptive_fit=c["train"](streams, full, later))
    for day in ("140","143"):
        z = Counter()
        for tag, rows in streams.items():
            if tag.startswith("sw"+day) and tag not in lib["OMIT"]:
                z.update(c["mark_errors"](c["tape"](rows, ends[tag], g)))
        yield dict(may=day, **z)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit("Require assertions and DATA")
    for row in count(sys.argv[1]):
        print(json.dumps(row))
