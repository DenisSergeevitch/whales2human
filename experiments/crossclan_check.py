"""Independent source recount, hypergeometric integration and exhaustive swaps."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from math import comb, fsum, log2
from pathlib import Path
from statistics import fmean
import csv
import sys

import numpy as np


def expected(n, hits, k):
    """Integrate the loss over every possible k-subset of n donors."""
    normalizer = comb(n, k)
    return fsum(comb(hits, j)*comb(n-hits, k-j)/normalizer * log2((2*k+27)/(2*j+1))
                for j in range(max(0, k+hits-n), min(hits, k)+1))


path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
groups = defaultdict(list)
with path.open(encoding="utf-8-sig") as f:
    raw = csv.reader(f)
    next(raw)
    for line, r in enumerate(raw, 2):
        try:
            d = datetime.strptime(r[6], "%Y-%m-%d").date()
        except ValueError:
            continue
        g = list(map(Fraction, r[12:16]))
        if int(r[10]) < 5 or min(g) <= 0 or r[0] in ("", "#N/A") or not r[4]:
            continue
        ratios = [b/a for a, b in zip(g, g[1:])]
        digits = [int(x >= Fraction(9, 10))+int(x > Fraction(11, 10)) for x in ratios]
        code = digits[0]*9+digits[1]*3+digits[2]
        groups[r[4], r[0], d.year].append((line, str(d), code))
cells = sorted(k for k, rows in groups.items() if len(rows) >= 20)
with open(sys.argv[2]) as f:
    detail = list(csv.DictReader(f, delimiter="\t"))
rows = {int(r["line"]): r for r in detail}
assert len(rows) == len(detail)

rng = np.random.default_rng(3215)
cost = {}
for target in cells:
    a, c, y = target
    earlier = [k for k in cells if k[2] < y]
    sources = [[k for k in earlier if k[1] == c and k[0] != a],
               [k for k in earlier if k[0] == a and k[1] != c], earlier]
    if not all(sources):
        continue
    pools = [[s for k in keys for _, _, s in groups[k]] for keys in sources]
    k = min(200, *map(len, pools))
    cost[target] = []
    for pool in pools:
        freq = Counter(pool)
        integral = [expected(len(pool), freq[x], k) for x in range(27)]
        draws = [Counter(pool[i] for i in rng.choice(len(pool), k, replace=False)) for _ in range(200)]
        sampled = [fmean(log2((2*k+27)/(2*h[x]+1)) for h in draws) for x in range(27)]
        cost[target].append((sampled, integral))
    for line, d, x in groups[target]:
        record = rows.pop(line)
        assert record["date"] == d and int(record["shape"]) == x
        for j, label in enumerate(("clan", "area", "pooled")):
            assert abs(cost[target][j][0][x]-float(record[label])) < 1e-11
assert not rows
print(len(detail), "rows, three sampled scores each, agree")

for method in (0, 1):
    print("integrated" if method else "sampled")
    for drop in ("", "GAL"):
        by_date = defaultdict(list)
        for t in cost:
            if t[0] != drop:
                for line, d, shape in groups[t]:
                    by_date[d].append([cost[t][i][method][shape] for i in range(3)])
        daily = [list(map(fmean, zip(*v))) for v in by_date.values()]
        m = list(map(fmean, zip(*daily)))
        print("exclude", drop or "none", len(daily), *m, "place gain", m[1]-m[0])
    blocks = defaultdict(list)
    for t in cost:
        blocks[t[0], t[2]].append(t)
    blocks = [v for v in blocks.values() if len(v) > 1]
    counts = Counter(d for v in blocks for t in v for _, d, _ in groups[t])
    possible = []
    for block in blocks:
        sums = {}
        for t, donor in product(block, repeat=2):
            a, b = [v[method] for v in cost[donor][:2]]
            sums[t, donor] = fsum((b[x]-a[x])/counts[d]/len(counts) for _, d, x in groups[t])
        possible.append([fsum(sums[pair] for pair in zip(block, order)) for order in permutations(block)])
    gains = [fsum(v) for v in product(*possible)]
    count = sum(g >= gains[0]-1e-12 for g in gains)
    print("identity, exact tail", gains[0], count, len(gains), count/len(gains))
