"""Descriptive follow-up on the printed pairs. Integer units of 1/16."""
import csv
from collections import Counter
from datetime import date
from itertools import product
from pathlib import Path


def tail(blocks):
    weights = [abs(v) for v in blocks.values() if v]
    if len(weights)>22:
        raise ValueError("Unexpected enumeration size")
    total = sum(blocks.values())
    counts = Counter({0:1})
    for w in weights:
        nxt = Counter()
        for v,k in counts.items():
            nxt[v+w] += k
            nxt[v-w] += k
        counts = nxt
    hits = sum(k for v,k in counts.items() if v>=total)
    direct = sum(sum(outcome)>=total for outcome in product(*[(w,-w) for w in weights]))
    assert direct == hits
    return hits/2**len(weights)


with Path(__file__).with_name("pairs.csv").open() as handle:
    rows = list(csv.DictReader(handle))
assert len(rows)==73
for positive in [False, True]:
    for size, shift in [(4,0),(4,2),(8,0)]:
        scores = Counter()
        matched = exchanged = 0
        for row in rows:
            day = date.fromisoformat(row["first"])
            offset = (day-date(2018,11,6)).days
            assert offset//4 == int(row["block"])
            a,b,c,d = [int(row[k]) for k in ("S3a","S3b","S9a","S9b")]
            assert (a-b)*(c-d)==int(row["product"])
            if positive:
                a,b,c,d = [max(0,x) for x in (a,b,c,d)]
            matched += a*c+b*d
            exchanged += a*d+b*c
            scores[(offset-shift)//size] += (a-b)*(c-d)
        assert matched-exchanged == sum(scores.values())
        remaining = [matched-exchanged-v for v in scores.values()]
        print("positive only",positive,size,shift,"products",matched,exchanged,
              "blocks",sorted(v for v in scores.values() if v),
              "deletions",min(remaining),max(remaining),"tail",tail(scores))
