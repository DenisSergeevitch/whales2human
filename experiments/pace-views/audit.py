"""Change only the receiver used to measure a later train. See plan.md."""
import csv
import gzip
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1] / "who-clicks"


def load(name, sha):
    path = ROOT / (name + ".csv.gz")
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"{path.name}: wrong release")
    with gzip.open(path, "rt") as f:
        return dict(enumerate(csv.DictReader(f), 2))  # physical lines


v = load("voices", "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1")
d = load("delays", "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5")
assert v.keys() == d.keys()
groups = defaultdict(list)
site, time, angle, night, gap = {}, {}, {}, {}, {}
for i, row in v.items():
    assert all(row[k] == d[i][k] for k in ("time", "site", "way"))
    site[i], time[i] = row["site"], int(row["time"])
    night[i] = datetime.fromtimestamp(time[i] - 72000, timezone.utc).date()
    angle[i] = round(1000 * float(row["way"]))
    gap[i] = round(1000 * float(row["gap"]))
    if float(row["share"]) < .30:
        groups[site[i], time[i]].append(i)


def delays(i, j):
    return sorted(round(100 * (float(d[i][h]) - float(d[j][h])))
                  for h in "A1 A2 A3 C B1 B2 B3".split() if d[i][h] and d[j][h])


def turn(i, j):
    return abs((angle[i] - angle[j] + 180000) % 360000 - 180000)


def ipi(i, h):
    value = float(v[i]["voice" + h])
    if value > 5.75 and float(v[i]["quality" + h]) >= 2:
        return round(value * 1000)


def forecast(b, a, g):
    return g[b], (g[a] + g[b]) / 2


flag = set()
for ids in groups.values():
    for i, j in combinations(ids, 2):
        x = delays(i, j)
        if len(x) >= 4 and any(r - l <= 150 for l, r in zip(x, x[2:])):
            flag.update((i, j))
live = {k: [i for i in ids if i not in flag] for k, ids in groups.items()}
kept = [i for ids in live.values() for i in ids]
context = defaultdict(list)
for i in kept:
    context[site[i], night[i]].append(math.log(gap[i] / 1000))
center = {k: mean(vals) for k, vals in context.items()}
z = {i: math.log(gap[i] / 1000) - center[site[i], night[i]] for i in kept}

flow = Counter()
errors, cases = [], []
control = defaultdict(list)
for (s, t), ids in live.items():
    history = [gap[i] for back in range(60, 601, 60)
               for i in live.get((s, t-back), []) if ids and night[i] == night[ids[0]]]
    for b, a in permutations(ids, 2):
        if turn(a, b) < 5000:
            continue
        flow["issued"] += 1
        pred = forecast(b, a, gap)
        if history:
            local = (gap[b] + median(history)) / 2
        # Replacing every later value cannot affect either forecast.
        assert pred == forecast(b, a, defaultdict(lambda: -1, {i: gap[i] for i in ids}))
        for lag in (120, 180):
            later = live.get((s, t + lag), [])
            flow["slots"] += 1
            targets = [y for y in later if night[y] == night[b]
                       and turn(y, b) <= 2000 and turn(y, a) >= 3000]
            if not targets:
                flow["no_match"] += 1
            for y in targets:
                if any(k not in (b, y) and turn(k, b) <= 2000 for k in ids + later):
                    flow["ambiguous"] += 1
                    continue
                errors.append(tuple(abs(q - gap[y]) for q in pred))
                if history:
                    control[night[b]].append((*errors[-1], abs(local - gap[y])))
                if not all(ipi(i, s) for i in (b, a, y)):
                    flow["unclear_local"] += 1
                    continue
                far = "C" if ipi(y, "C") else ("B" if s == "A" else "A")
                if not ipi(y, far):
                    flow["unclear_remote"] += 1
                    continue
                flow["via_" + far] += 1
                mask = tuple(abs(ipi(i, s) - ipi(y, h)) >= 150
                             for h in (s, far) for i in (a, b))
                cases.append((a, b, y, far, mask))

if "--rows" in sys.argv:
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("night site A B Y remote local_A local_B remote_A remote_B".split())
    for a, b, y, h, mask in cases:
        out.writerow([night[y], site[y], a, b, y, h, *map(int, mask)])
    sys.exit()

print("trains, nights, echoes, flagged, kept", len(v), len(set(night.values())),
      len(v) - len(kept) - len(flag), len(flag), len(kept))
print(dict(sorted(flow.items())))
print("followed, MAE ms own, midpoint", len(errors), *[round(mean(x), 3) for x in zip(*errors)])
if not cases:
    sys.exit("No paired views")
ys = {y: h for a, b, y, h, mask in cases}
print("distinct Y, local vs remote splits", len(ys),
      sum(abs(ipi(y, site[y]) - ipi(y, h)) >= 150 for y, h in ys.items()))
for j, label in enumerate(("A", "B")):
    table = Counter((m[j], m[j+2]) for *_, m in cases)
    print(label, "local only, remote only, both, neither",
          *(table[k] for k in [(1, 0), (0, 1), (1, 1), (0, 0)]))

pools = defaultdict(list)
for y in sorted(ys, key=lambda i: (time[i], i)):
    pools[site[y], night[y]].append(y)
rotate = {y: ids[(k + len(ids)//2) % len(ids)]
          for ids in pools.values() for k, y in enumerate(ids)}
print("unmoved Y", sum(i == j for i, j in rotate.items()))


def totals(rows, shift=False):
    # For A, B first by direction alone, then local and remote IPI gates.
    sums = [0.] * 18
    for a, b, y, _, mask in rows:
        target = z[rotate[y] if shift else y]
        for j, keep in enumerate((True, True, *mask)):
            if keep:
                x = z[(a, b)[j % 2]]
                sums[3*j] += 1
                sums[3*j+1] += 2*x*target
                sums[3*j+2] += x*x + target*target
    return sums


def metrics(values):
    def likeness(*idx):
        den = sum(values[3*i+2] for i in idx)
        return sum(values[3*i+1] for i in idx) / den if den else math.nan

    out = [likeness(0), likeness(1)]
    for i in (2, 4):
        both = likeness(i, i+1)
        out.extend([likeness(i), likeness(i+1), both, both - likeness(i)])
    return out + [(values[15] - values[9]) / values[0], out[9] - out[5]]


def show(label, values):
    print(label, *map(int, values[::3]), "|", *(f"{q:.5f}" for q in metrics(values)))


print("N(A B localA localB remoteA remoteB) | L(A B) local(A B pool I) remote(A B pool I) dSplit dI")
show("all", totals(cases))
show("rotate", totals(cases, True))
for name, subset in [("siteA", [r for r in cases if site[r[2]] == "A"]),
                     ("separated", [r for r in cases if turn(*r[:2]) >= 20000
                                    and len(delays(*r[:2])) >= 4])]:
    if subset:
        show(name, totals(subset))
    else:
        print(name, "empty")
by = defaultdict(list)
for row in cases:
    by[night[row[2]]].append(row)
dates = sorted(by)
parts = {n: totals(by[n]) for n in dates}


def combined(ns):
    return list(map(sum, zip(*(parts[n] for n in ns))))


for n in dates:
    show(n, parts[n])
    if len(dates) > 1:
        show("omit-" + str(n), combined(k for k in dates if k != n))
rng = random.Random(2686)
draws = [metrics(combined(rng.choice(dates) for _ in dates)) for _ in range(4000)]
for j, name in [(-2, "dSplit"), (-1, "dI")]:
    vals = sorted(q[j] for q in draws if math.isfinite(q[j]))
    print(name, "undefined", len(draws)-len(vals), "95%",
          *(f"{vals[int(p*(len(vals)-1))]:.5f}" for p in (.025, .975) if vals))

print("Post hoc: cases, MAE ms own, midpoint, history")
full = [row for rows in control.values() for row in rows]
print("abstentions", len(errors) - len(full))
print("all", len(full), *(round(mean(x), 3) for x in zip(*full)))
omitted = []
for n, rows in sorted(control.items()):
    print(n, len(rows), *(round(mean(x), 3) for x in zip(*rows)))
    omitted.append(mean(a-h for k, part in control.items() if k != n for _, a, h in part))
print("omit one, midpoint minus history", round(min(omitted), 3), round(max(omitted), 3))
