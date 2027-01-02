"""Rebuild the primary comparison with Decimal milliseconds and a separate join."""
import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("folder", type=Path)
axis = parser.add_mutually_exclusive_group()
axis.add_argument("--original", action="store_true")
axis.add_argument("--median-x", action="store_true")
args = parser.parse_args()
folder = args.folder
for base, name in [(ROOT, "repo"), (folder, "input")]:
    for row in (HERE/(name+".sha256")).read_text().splitlines():
        digest, path = row.split()
        assert hashlib.sha256((base/path).read_bytes()).hexdigest() == digest


def table(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def times(r):
    t = [D(r["TsTo"])*1000]
    for i in range(1, int(r["nClicks"])):
        gap = D(r["ICI"+str(i)])*1000
        if gap < 15:
            return []
        t.append(t[-1]+gap)
    return t if len(t) >= 5 and t[4]-t[0] <= 2000 else []


calls = table(folder/"retag.csv")
skip = {int(r["line"]) for r in table(ROOT/"experiments/s19a-rows/rows.csv")}
files = defaultdict(list)
for r in table(ROOT/"tools/coda-pairs.csv"):
    if r["table"] != "S19A" or r["usual_rule"] != "1" or r["part"] != "0" or r["click_twice"]:
        continue
    i, j = int(r["line"]), int(r["other_line"])
    a, b = calls[i-2], calls[j-2]
    pair = a["Tag"][2:]+b["Tag"][-1]
    if pair not in ("119ab", "078ac", "090ab", "091ab") or i in skip or j in skip:
        continue
    if {a["Focal"], b["Focal"]} != {"1.0", "0.0"}:
        continue
    x, y = times(a), times(b)
    if not x or not y or (pair == "078ac" and y[-1] > 16346000):
        continue
    if pair == "091ab" and x[0] < 6432000 <= x[-1]:
        continue
    files[pair, a["Focal"], pair == "091ab" and x[0] >= 6432000].append((i, j, x, y))


def lag(a):
    return sorted(b-c for c, b in zip(a[2][:5], a[3][:5]))[2]


def span(y):
    return y[4]-y[0]


def before(a, b):
    return (b[2][0]-a[2][0] <= 10000 and
            all(a[k][-1]+200 <= b[k][0] for k in (2, 3)))


def average(rows):
    return [sum(col)/len(col) for col in zip(*rows)]


scores = defaultdict(list)
components = []
total = 0
for (pair, role, _), group in files.items():
    ordered = sorted(group, key=lambda a: (a[2][0], a[0]))
    for pos, m in enumerate(ordered):
        pre = [u for u in ordered[:pos] if before(u, m)]
        post = [u for u in ordered[pos+1:] if before(m, u)]
        if not (pre and post):
            continue
        l, h = pre[-1], post[0]
        assert sum(u[2][0] == l[2][0] for u in pre) == 1
        fast, slow = (2, 3) if role == "1.0" else (3, 2)
        x = (span(m[slow])/span(m[fast])-1)*1000
        if args.original:
            elapsed = sum(end-start for start, end in zip(l[2][:5], h[2][:5]))/5
        else:
            clock = 2 if args.median_x else fast
            elapsed = h[clock][2]-l[clock][2]
        y = (lag(h)-lag(l))*1000/elapsed
        if role == "0.0":
            y = -y
        same = D(1) if x*y > 0 else D(0) if x*y < 0 else D(".5")
        scores[pair].append((abs(y), abs(y-x), same))
        components.append({a[0] for a in (l, m, h)})
        total += 1
daily = {k: average(v) for k, v in scores.items()}
out = average([daily["119ab"], daily["078ac"], average([daily["090ab"], daily["091ab"]])])
print("middles", total, "zero, literal, sign", *(f"{v:.7f}" for v in out))
expected = (".1101530", ".1858371") if args.original else (
    (".1101328", ".1857250") if args.median_x else (".1101324", ".1857246"))
assert total == 88 and [round(x, 7) for x in out] == list(map(D, (*expected, ".7306548")))

# Grow components one linked call at a time. Exhibit feasible constant delays
# and a lower bound from the most distant two marked differences.
lags = {a[0]: [b-c for c, b in zip(a[2][:5], a[3][:5])] for v in files.values() for a in v}
bounds = []
while components:
    now = components.pop()
    while any(now & z for z in components):
        group = next(z for z in components if now & z)
        components.remove(group)
        now.update(group)
    values = [x for i in now for x in lags[i]]
    target = (max(values)+min(values))/2
    shifts = [(v-target)/2 for v in values]
    assert all(v-2*e == target for v, e in zip(values, shifts))
    bounds.append(max(map(abs, shifts)))
assert len(bounds) == 27 and max(bounds) == D(".96345")
print("components", len(bounds), "sharp tolerance", f"{max(bounds):.7f}", "ms")

# Check whether separate selected coda rows reused a near-simultaneous mark.
streams = defaultdict(list)
per_date = defaultdict(list)
# Restore the selected calls and their links from the triples.
for (pair, role, _), group in files.items():
    for m in group:
        left = [l for l in group if before(l, m)]
        right = [h for h in group if before(m, h)]
        if left and right:
            l = max(left, key=lambda a: a[2][0])
            h = min(right, key=lambda a: a[2][0])
            per_date[pair].append({l[0], m[0], h[0]})
    for a in group:
        for i, marks in zip(a[:2], a[2:]):
            streams[pair, calls[i-2]["Tag"]].extend((v, a[0]) for v in marks[:5])
for pair, triples in sorted(per_date.items()):
    take = set.union(*triples)
    clashes = 0
    for (name, tag), marks in streams.items():
        if name == pair:
            chosen = sorted((v, k) for v, k in marks if k in take)
            clashes += sum(v-u <= 3 and j != i for (u, i), (v, j) in zip(chosen, chosen[1:]))
    worst = D(0)
    while triples:
        part = triples.pop()
        while any(part & z for z in triples):
            merge = next(z for z in triples if z & part)
            triples.remove(merge)
            part.update(merge)
        d = [v for k in part for v in lags[k]]
        worst = max(worst, (max(d)-min(d))/4)
    print(pair, "distinct calls", len(take), "adjacent marks within 3 ms", clashes,
          "constant tolerance", f"{worst:.7f}")
