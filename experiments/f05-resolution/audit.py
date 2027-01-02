"""Exact design audit of published F05 margins. Python 3.10+."""
from fractions import Fraction as Q
from hashlib import sha1
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import re

source = Path(__file__).resolve().parents[2] / "theories/failed/fast-listener.md"
data = source.read_bytes()
assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == "5b418aa513a50a062fd7bfb4a2231aba1532b913"
rows = re.findall(r"^\| (\d+) \| (\d+)/(\d+) \| (\d+)/(\d+) \|", data.decode(), re.M)
assert [int(r[0]) for r in rows] == [2, 19, 26, 31]
days = []
for day, hits, fast, misses, slow in rows:
    days.append((int(fast) + int(slow), int(fast), int(hits) + int(misses), int(hits)))
assert days == [(13, 1, 2, 0), (5, 1, 0, 0), (7, 2, 0, 0), (12, 5, 0, 0)]

# Actual tail is one (zero hits). Only March 2 has movements.
# Its single fast label visits every position once in either comparison.
n, f, events, _ = days[0]
for pair in combinations(range(n), events):
    scores = [int(i in pair) for i in range(n)]
    assert max(scores) == 1 and sum(scores) == events
print("Observed 1, best", Q(events, n), "without March 2: 1")


def daily(n, f, k):
    counts = []
    for fast in combinations(range(n), f):
        shifts = [{(i + j) % n for i in fast} for j in range(n)]
        counts.append(min(sum(set(m) <= s for s in shifts)
                          for m in combinations(fast, k)))
    shuffle = Q(comb(n-k, f-k), comb(n, f))
    return Q(min(counts), n), Q(max(counts), n), shuffle


tables = [[daily(n, f, k) for k in range(f+1)] for n, f, *_ in days]
for table in tables:
    print("best / worst / shuffle", [" ".join(map(str, row)) for row in table])
for j, name in enumerate(("best order", "worst order", "shuffle")):
    passing = []
    for allocation in product(*(range(len(t)) for t in tables)):
        p = [t[k][j] for t, k in zip(tables, allocation)]
        tails = [prod(p)] + [prod(p[:i] + p[i+1:]) for i in range(4)]
        if max(tails) <= Q(1, 20):
            passing.append((sum(allocation), allocation, max(tails)))
    print(name, [(a, str(p)) for total, a, p in passing if total == min(passing)[0]])
