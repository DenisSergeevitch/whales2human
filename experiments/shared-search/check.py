"""Independent reconstruction of T-610 main rows plus post-score switch checks."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise, product
from math import atan2, cos, degrees, dist, hypot, radians, sin
from pathlib import Path

import numpy as np
from scipy.io import loadmat

S = 1_000_000_000
DEPLOYMENTS = [("14_119a", "14_119b", "1870.17"), ("15_061b", "15_061c", "3833.84"),
               ("15_078a", "15_078c", "2466.84"), ("15_090a", "15_090b", "1449.72"),
               ("15_091a", "15_091b", "2011.47")]
END = {"14_119a": 33440, "14_119b": 31590, "15_061b": 26800,
       "15_078a": 35570, "15_090b": 32455}


def read(folder, pairs):
    data = {tag: {} for a, b, _ in pairs for tag in (a, b)}
    with (folder / "clall.txt").open() as source:
        next(source)
        for line, raw in enumerate(source, 2):
            _, t, label, z = raw.split()
            tag = label.strip('"').removeprefix("sw")
            if label.startswith('"sw') and tag in data:
                data[tag].setdefault(int((Decimal(t)*S).to_integral_value()), (line, float(z)))
    for tag, marks in data.items():
        fields = loadmat(folder / "S06" / f"sw{tag}prh10.mat", squeeze_me=True,
                         variable_names=["p", "head", "pitch"])
        depth = fields["p"]
        residuals = [abs(depth[t//10**8] - z) for t, (_, z) in marks.items()
                     if 0 <= t//10**8 < len(depth)]
        print(tag, "depth comparisons", len(residuals), "median abs m", round(float(np.median(residuals)), 4))
        data[tag] = (sorted(marks), marks, fields)
    return data


def rebuild(x, y):
    """Walk nearby timestamps. Union all matches sharing at least one click."""
    pairs = []
    for i in range(len(x)-7):
        a = [q-p for p, q in pairwise(x[i:i+8])]
        if min(a) < S//5 or max(a) > 3*S//2:
            continue
        for j in range(bisect_left(y, x[i]-3*S), min(len(y)-7, bisect_right(y, x[i]+3*S))):
            b = [q-p for p, q in pairwise(y[j:j+8])]
            if min(b) >= S//5 and max(b) <= 3*S//2 and all(abs(p-q) <= S//500 for p, q in zip(a, b)):
                pairs.append((S + max(x[i+7], y[j+7]), i, j))
    pairs.sort()
    # The pinned inputs have unique matches in the same order on both tags.
    # In this case connected components are consecutive.
    assert all(i < k and j < l for (_, i, j), (_, k, l) in pairwise(pairs))
    last = previous = -10**15
    bout = component = 0
    p = q = -20
    for t, i, j in pairs:
        bout += t > previous + 15*S
        component += i > p+7 and j > q+7
        previous, p, q = t, i, j
        if t >= last + 5*S and x[i] > last and y[j] > last:
            last = t
            yield t, bout, component, i, j
    print("All matches", len(pairs), "connected sets", component)


def norm(v):
    return v / hypot(*v)


def sep(a, b):
    # Stable half-angle formula for unit vectors.
    return degrees(2 * atan2(hypot(*(a-b)), hypot(*(a+b))))


def state(stream, instant):
    clicks, _, fields = stream
    i = instant // 10**8
    n = bisect_right(clicks, instant) - bisect_right(clicks, instant - 10*S)
    p, h, z = (fields[key][i-9:i+1] for key in ("pitch", "head", "p"))
    axis = norm(np.array([sum(cos(u)*cos(v) for u, v in zip(p, h)),
                          sum(cos(u)*sin(v) for u, v in zip(p, h)), sum(map(sin, p))]))
    return axis, sum(z)/10, n


def recount(left, right, t, offset, initial):
    past = {s: (state(left, t-s*S), state(right, t-s*S-offset))
            for s in range(-5, 186, 5)}

    def features(s):
        out = [sep(past[s][0][0], past[s][1][0]) / 30]
        for (u, z, n), (old, d, _) in zip(past[s], past[s+5]):
            out.extend([*(2*u), z/100, n/10, *((u-old)*5), (z-d)/5])
        return out

    target = features(0)
    near = sorted(range(10, 181, 5), key=lambda s: dist(target, features(s)))[:5]
    for b, (track, shift) in enumerate([(left, 0), (right, offset)]):
        other = (right, left)[b]
        before = initial - 1 - shift
        fixed = state(other, initial - 1 - (offset-shift) - 5*S)[0]
        prior = sep(fixed, state(track, before - 5*S)[0]) - sep(fixed, state(track, before)[0])
        now, actual, goal = past[0][b][0], past[-5][b][0], past[0][1-b][0]
        base = norm(now + sum(past[s-5][b][0]-past[s][b][0] for s in near)/5)
        gap = radians(sep(base, goal))
        step = min(gap/10, radians(5))
        cue = norm(base*sin(gap-step) + goal*sin(step)) if sin(gap) > 1e-12 else base
        arc = radians(sep(now, goal))
        turn = min(arc/10, radians(5))
        simple = norm(now*sin(arc-turn) + goal*sin(turn)) if sin(arc) > 1e-12 else now
        yield dict(stay=sep(now, actual), history=sep(base, actual), cue=sep(cue, actual),
                   save=sep(base, actual)-sep(cue, actual), closer=sep(now, goal)-sep(actual, goal),
                   prior=prior, simple=sep(simple, actual)), " ".join(map(str, near))


def check(pair, data, rows):
    a, b, delta = pair
    off = int(Decimal(delta)*S)
    left, right = data[a], data[b]
    x, y = left[0], [v+off for v in right[0]]
    # One sample per second on the second clock during joint file coverage.
    p = left[2]["p"][off//10**8:END.get(a, 10**6)*10:10]
    q = right[2]["p"][:END.get(b, 10**6)*10:10]
    n = min(len(p), len(q))
    delta_z = abs(p[:n] - q[:n])
    print(a, "over 100 m apart by depth", np.count_nonzero(delta_z > 100),
          "of", np.isfinite(delta_z).sum(), "seconds")
    for t, bout, comp, i, j in rebuild(x, y):
        row = next(rows)
        assert row["day"] == a[3:6] and int(row["bout"]) == bout
        for n, (stream, index, shift) in enumerate([(left, i, 0), (right, j, off)]):
            assert int(row[f"line{n}"]) == stream[1][stream[0][index]][0]
            assert int(row[f"end{n}"]) == stream[1][stream[0][index+7]][0]
            end = END.get((a, b)[n], 10**6)
            tick = (t-shift)//10**8
            for field in stream[2].values():
                if isinstance(field, np.ndarray):
                    assert 2610 <= tick < min(len(field), 10*end)-50
                    assert np.isfinite(field[tick-2610:tick+51]).all()
        for n, (calc, near) in enumerate(recount(left, right, t, off, min(x[i], y[j]))):
            assert row["neighbors_s"] == near
            for key, v in calc.items():
                assert abs(v - float(row[key+str(n)])) < 1e-7, (row["line0"], key, v)
        z = abs(left[2]["p"][x[i+7]//10**8] - right[2]["p"][(y[j+7]-off)//10**8])
        # Lower bound on the remote minus local delay. It can be negative.
        limit = (max(0, z-5-12) - 12)/1500 - .002
        yield dict(row, component=comp, limit=limit, t0=x[i+7]/S, t1=y[j+7]/S,
                   lag=(y[j+7]-x[i+7])/S, dz=z)


def possible(prev, row, recipient):
    """Necessary for a switch ending with this recipient, never sufficient."""
    dt = max(row[key]-prev[key] for key in ("t0", "t1"))
    jump = (row["lag"]-prev["lag"]) * (1 if recipient == 1 else -1)
    return jump + 50e-6 * dt >= row["limit"] + prev["limit"]


def audit(records):
    # Equal dates, equal bouts per date, equal decisions per bout.
    bouts = Counter((r["day"], r["bout"]) for r in records)
    days = Counter(d for d, _ in bouts)
    totals = defaultdict(lambda: np.zeros(2))
    losses = defaultdict(lambda: np.zeros((2, 4)))
    tables = [{(0, 0): 0.} for _ in range(3)]
    blocked = Counter()
    prior = Counter()
    prev = None
    for row in records:
        key = row["day"], row["bout"]
        start = prev is None or (prev["day"], prev["bout"]) != key
        gains = np.array([float(row["save0"]), float(row["save1"])])
        for b in (0, 1):
            if gains[b] > 0:
                prior[float(row["prior"+str(b)]) > 0] += 1
        w = 1 / (len(days) * days[key[0]] * bouts[key])
        totals[key, row["component"]] += gains*w
        for b in (0, 1):
            losses[key][b] += w*np.array([float(row[m+str(b)]) for m in
                                          ("stay", "history", "cue", "simple")])
        allowed = [start or possible(prev, row, b) for b in (0, 1)]
        if not start:
            blocked[2-sum(map(int, allowed))] += 1
        # Best accumulated gain ending on each recipient with k changes.
        # The second checks delays. The third charges only changes inside
        # connected sets and ignores delays.
        for test, table in enumerate(tables):
            updated = defaultdict(lambda: -np.inf)
            for (p, k), value in table.items():
                for b in (0, 1):
                    change = int(not start and b != p)
                    if test == 1 and change and not allowed[b]:
                        continue
                    if test == 2 and change and prev["component"] != row["component"]:
                        change = 0
                    at = b, k+change
                    updated[at] = max(updated[at], value + w*gains[b])
            tables[test] = updated
        prev = row
    # Independent of the interval calculation in score.py. Each bit chooses
    # the recipient throughout a bout. These are scenarios, not trials.
    costs = [sum(group[b] for group, b in zip(losses.values(), roles))
             for roles in product((0, 1), repeat=len(bouts))]
    stay, history, cue, simple = np.array(costs).T
    print("Fixed assignments", len(costs), "beat stay", int(sum(stay > cue)),
          "save >=0.5 vs history", int(sum(history - cue >= .5)))
    for label, col in [("history-cue", history-cue), ("stay-cue", stay-cue),
                       ("stay-simple", stay-simple)]:
        print(label, f"{min(col):.6f} to {max(col):.6f}")
    print("Verified", len(records), "decisions. Prior closer among gains", prior[True],
          "of", sum(prior.values()), "max depth gap m", round(float(max(r["dz"] for r in records)), 2))
    print("Adjacent boundaries excluding 0/1/2 switch directions", [blocked[i] for i in range(3)])
    print("Scored connected sets", len(totals), "low/high",
          *(f"{sum(f(v) for v in totals.values()):.6f}" for f in (min, max)))
    for name, table in zip(("Free", "Delay", "Inside"), tables):
        scores = [max(table.get((b, k), -np.inf) for b in (0, 1))
                  for k in range(max(k for _, k in table)+1)]
        need = next((i for i, v in enumerate(scores) if v >= .5), None)
        print(name, "best", f"{max(scores):.6f}", "changes", np.argmax(scores),
              "first >=0.5", need, "by budget",
              *(f"{v:.6f}" for v in np.maximum.accumulate(scores)[:(need or 0)+1]))
    for key in bouts:
        other = {k: v for k, v in bouts.items() if k != key}
        dates = Counter(d for d, _ in other)
        values = np.zeros(2)
        for r in records:
            k = r["day"], r["bout"]
            if k != key:
                values += np.sort([float(r["save0"]), float(r["save1"])]) / (
                    len(dates) * dates[k[0]] * other[k])
        print("omit", *key, *(f"{v:.6f}" for v in values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--april", action="store_true")
    args = parser.parse_args()
    pairs = DEPLOYMENTS[-1:] if args.april else DEPLOYMENTS[:-1]
    streams = read(args.root, pairs)
    with args.csv.open(newline="", encoding="utf8") as f:
        main_rows = (r for r in csv.DictReader(f) if r["variant"] == "main")
        verified = [r for pair in pairs for r in check(pair, streams, main_rows)]
        assert next(main_rows, None) is None
    audit(verified)
