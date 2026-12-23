import csv
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

root = Path(sys.argv[1])
origins = {"182a": 60953, "182b": 62236, "186a": 61431, "186b": 83338}
events = defaultdict(set)
with (root / "trains").open() as stream:
    for r in csv.DictReader(stream):
        k = r["ind"][5:]
        if k in origins and Decimal(r["duration"]) > 0:
            start = Decimal(r["sfromtot"]) + origins[k]
            events[k, r["label"]].add((start, start + Decimal(r["duration"])))

groups = defaultdict(list)
with (root / "log").open() as stream:
    for line in stream:
        if not line.startswith("row "):
            continue
        _, b, time, outcome, cue, stale, base, *_ = line.split()
        a = b[:3] + ("a" if b.endswith("b") else "b")
        t = int(time)
        assert any(s <= t-25 and e > t for s, e in events[b, "RC"])
        assert any(s <= t-25 < e for s, e in events[a, "RC"])
        y, c, lag = (int(any(u < s <= u+20 for s, e in events[k, "BUZZ"]))
                     for k, u in [(b, t), (a, t-25), (a, t-145)])
        assert [y, c, lag] == list(map(int, [outcome, cue, stale]))
        groups[b[:3]].append((b, t, y, c, float(base)))

for day, rows in groups.items():
    prior = mean(r[2] for k in groups if k != day for r in groups[k])
    assert len(set(r[:2] for r in rows)) == len(rows)
    for constant in (False, True):
        gains = []
        for b, t, y, c, p in rows:
            if constant:
                p = prior
            q = 3*p/(2+p) if c else p
            gains.append(((y-p)**2-(y-q)**2, b, t))
        print(day, len(rows), sum(r[3] for r in rows), sum(r[2]*r[3] for r in rows),
              "constant", constant, "gain", round(mean(g[0] for g in gains), 8),
              "worst", min(gains))
