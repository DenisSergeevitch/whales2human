"""After scoring. Rebuild from CSV and solve by rectangular assignment."""
import csv
import sys
from collections import Counter, defaultdict
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import median

import numpy as np
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[2]


def records(path):
    with path.open(newline="") as src:
        yield from csv.DictReader(src)


def assignment(edges, cost):
    # All cross products here are oriented by tag. Zero for an unused slot.
    # A missing edge with weight zero amounts to leaving both ends unmatched.
    total = 0
    for pair in sorted({(tags[a], tags[b]) for a, b in edges}):
        rows = [e for e in edges if (tags[e[0]], tags[e[1]]) == pair]
        left = {x: i for i, x in enumerate(sorted({a for a, b in rows}))}
        right = {x: i for i, x in enumerate(sorted({b for a, b in rows}))}
        matrix = np.zeros((len(left), len(right)))
        for e in rows:
            matrix[left[e[0]], right[e[1]]] = cost[e]
        take = linear_sum_assignment(matrix, maximize=True)
        total += matrix[take].sum()
    return total


tags, times, count, gaps = {}, {}, {}, {}
by_tag = defaultdict(list)
for i, row in enumerate(records(Path(sys.argv[1]) / "retag.csv"), 2):
    n = int(row["nClicks"])
    if 3 <= n <= 40:
        tags[i], times[i], count[i] = row["Tag"], float(row["TsTo"]), n
        by_tag[tags[i]].append(i)
        gaps[i] = [float(row[f"ICI{k}"] or 0) for k in range(1, 40)]

diff = {}
for t, u in combinations(sorted(by_tag), 2):
    if t[:-1] != u[:-1]:
        continue
    candidates = {(a, b): times[a]-times[b] for a, b in product(by_tag[t], by_tag[u])
                  if count[a] == count[b]}
    anchors = [z for (a, b), z in candidates.items()
               if all(abs(x-y) < .002 for x, y in zip(gaps[a], gaps[b]))]
    if len(anchors) < 5:
        continue
    center = median(anchors)
    for (a, b), z in candidates.items():
        if abs(z-center) < .300:
            diff[a, b] = [1000*(x-y) for x, y in zip(gaps[a], gaps[b])][:count[a]-1]

linked = {frozenset((int(r["line"]), int(r["other_line"])))
          for r in records(ROOT / "tools/coda-pairs.csv") if r["table"] == "S19A"}
bad = {int(r["line"]) for r in records(ROOT / "experiments/s19a-rows/rows.csv")}
outside = {e for e in diff if frozenset(e) not in linked}
values = [abs(v) for row in diff.values() for v in row]
q = np.percentile(values, 95)
assert (len(diff), len(outside), len(values)) == (508, 81, 2171)
assert abs(q - 27.75345) < 1e-8
degree = Counter((a, tags[b]) for i, j in diff for a, b in ((i, j), (j, i)))
ambiguous = {e for e in diff if any(degree[i, tags[j]] > 1 for i, j in (e, e[::-1]))}
print("incident edges outside and inside list", len(ambiguous & outside), len(ambiguous-outside))
for cutoff in [np.inf, q]:
    weights = {e: sum(v*v for v in d if abs(v) <= cutoff) for e, d in diff.items()}
    for edges in (set(diff), {e for e in diff if bad.isdisjoint(e)}):
        s = sum(weights[e] for e in edges)
        kept = assignment(edges, weights)
        print(f"cut={cutoff:.6f} edges={len(edges)} total={s:.6f} max_kept={kept:.6f} "
              f"must_lose={1-kept/s:.7f}")
        if np.isinf(cutoff):
            size = round(assignment(edges, dict.fromkeys(edges, 1)))
            # The bonus for a match exceeds the sum of all possible costs.
            bonus = s + 1
            lo, hi = [(assignment(edges, {e: bonus + sign*weights[e] for e in edges})
                       - size*bonus)*sign for sign in (-1, 1)]
            print(f"largest size={size} SSE={lo:.6f}..{hi:.6f}")
            expect = ((428, 80780.607177, 382080.002650) if len(edges) == 508
                      else (427, 27151.268913, 328450.664385))
            np.testing.assert_allclose((size, lo, hi), expect, atol=1e-5, rtol=0)
    for omit in ["none", *sorted({tags[a][:-1] for a, b in diff}), "sw090+sw091"]:
        keep = {e for e in diff if tags[e[0]][:-1] not in omit.split("+")}
        share = sum(weights[e] for e in keep & outside) / sum(weights[e] for e in keep)
        print(f"omit {omit} outside_share={share:.7f}")

# Inspect the boundary for the per-mark tolerance in the parent pairs.
required = {}
for e, v in diff.items():
    shifts = list(accumulate(v, initial=0.))
    required[e] = (max(shifts) - min(shifts))/4
for cap in (.1, 1, 2.84, 7.36):
    near = min(abs(x-cap) for x in required.values())
    print(f"cap={cap:g} above={sum(x>cap for x in required.values())} closest_distance_ms={near:.9f}")
for a, b in ((2178, 2465), (2179, 2466), (2179, 2465), (3547, 3641)):
    print(f"lines {a} {b} linked={frozenset((a,b)) in linked} "
          f"SSE={sum(x*x for x in diff[a,b]):.6f} required_ms={required[a,b]:.6f}")
