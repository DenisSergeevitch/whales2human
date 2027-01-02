"""T-4555. Independent source parser and solver. No imports of study modules."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import csv
import sys

S = 10**15  # integer ticks per millisecond
C, V = 3000, 9
P, Q = (C + V)**2, (C - V)**2


def source(name, digest):
    if sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise ValueError("File version")
    with open(name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def as_date(r):
    return datetime.strptime(r["Date"].replace("מרץ", "03").replace("מאי", "05"), "%d-%m-%Y")


def positions(r):
    times = [0]
    for j in range(1, int(r["nClicks"])):
        gap = Decimal(r[f"ICI{j}"]) * (1000 * S)
        if not gap.is_finite() or gap < 15 * S:
            return None
        assert gap == int(gap)
        times.append(times[-1] + int(gap))
    return times


def selected(a, b):
    source_data = source(a, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    links = source(b, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    rows = dict(enumerate(source_data, 2))
    touched, banned = set(), set()
    for r in links:
        if r["table"] == "S19A":
            pair = {int(r["line"]), int(r["other_line"])}
            banned |= pair & touched
            touched |= pair
    dates, extra = defaultdict(list), []
    for r in links:
        if r["table"] != "S19A" or int(r["part"]) or r["click_twice"].strip():
            continue
        keys = [int(r[k]) for k in ("line", "other_line")]
        if any(j in banned for j in keys):
            continue
        z = [rows[j] for j in keys]
        day = as_date(z[0])
        if day != as_date(z[1]) or z[0]["Tag"] == z[1]["Tag"]:
            continue
        assert [q["Tag"] for q in z] == [r["tag"], r["other_tag"]]
        n, m = [int(q["nClicks"]) for q in z]
        assert (n, m) == (int(r["clicks"]), int(r["other_clicks"]))
        if 4 <= max(n, m) <= 10 and abs(n - m) <= 1:
            x, y = map(positions, z)
            if x and y:
                if n != m:
                    extra.append((x, y) if n > m else (y, x))
                elif int(r["together"]) == n:
                    dates[day].append(((x, z[0]), (y, z[1])))
    return [dates[t] for t in sorted(dates) if len(dates[t]) >= 10], extra


def cut(a, i):
    return [v for j, v in enumerate(a) if j != i]


def need(a, b):
    # Largest increase of either transformed trace, from its past minimum.
    # This is 2(P+Q) times the minimum sigma in ticks.
    assert len(a) == len(b)
    bottom_x = Q * a[0] - P * b[0]
    bottom_y = Q * b[0] - P * a[0]
    peak = 0
    for u, v in zip(a, b):
        x, y = Q * u - P * v, Q * v - P * u
        peak = max(peak, x - bottom_x, y - bottom_y)
        bottom_x, bottom_y = min(bottom_x, x), min(bottom_y, y)
    return peak


def affine(a, b, s):
    # Width of y-rate*x is piecewise linear. Inspect every vertex.
    if need(a, b) > 2 * (P + Q) * s:
        return False
    vertices = [(Q, P), (P, Q)]
    for i, j in combinations(range(len(a)), 2):
        v, u = b[j] - b[i], a[j] - a[i]
        if Q * u <= P * v and Q * v <= P * u:
            vertices.append((v, u))
    for v, u in vertices:
        trace = [u * y - v * x for x, y in zip(a, b)]
        if max(trace) - min(trace) <= 2 * (u + v) * s:
            return True
    return False


def toys():
    # Shift ambiguity exactly at g=8s. In ticks s=2, g=16.
    a, b = [0, 16, 32, 48], [0, 24, 48]
    for i in (1, 2):
        residuals = [v - u for u, v in zip(cut(a, i), b)]
        assert max(residuals) - min(residuals) == 4 * 2
    # Equal slopes at the slow end attain the affine bound.
    g = 4 * P * (P + Q)
    a = [0, g, 2 * g, 3 * g]
    b = [0, 6 * Q * (P + Q), 12 * Q * (P + Q)]
    for i in (1, 2):
        assert affine(cut(a, i), b, P * Q)
        assert not affine(cut(a, i), b, P * Q - 1)
    # With motion and exact times, a long interval hides either deletion.
    a, b = [0, 100, 101, 201], [0, F(201, 2), 201]
    assert all(need(cut(a, i), b) == 0 for i in (1, 2))
    # Losing the first or last mark in an even train.
    a, b = [0, 40, 80, 120], [0, 40, 80]
    assert need(cut(a, 0), b) == need(cut(a, 3), b) == 0
    # Either one real skip in Y or a spurious time in X.
    x, y = [0, 40, 130, 190], [0, 130, 190]
    assert [j for j in range(4) if need(cut(x, j), y) == 0] == [1]
    assert cut(x, 1) == y and sorted(y + [40]) == x
    # Perturb a deleted instant anywhere between its two neighbours.
    assert all(cut([0, t, 90, 120], 1) == [0, 90, 120] for t in range(1, 90))
    print("Boundary, motion, hidden time and endpoint examples passed.")


def main(a, b):
    toys()
    dates, extra = selected(a, b)
    assert [len(g) for g in dates] == [78, 11, 212, 64]
    radius = S * (P + Q)
    all_masks, endpoint_masks, hit, shape, joint = 0, 0, 0, 0, 0
    rate, fixed, close, same, wrong, cases = 0, 0, 0, 0, 0, 0
    scores = []
    largest, alternative = 0, None
    for day in dates:
        results = []
        for row, entry in enumerate(day):
            hits = []
            for col in (0, 1):
                x, info = entry[col]
                y = entry[1 - col][0]
                n = len(x)
                matches = [(e[col][1], [cut(e[col][0], k) for k in range(1, n - 1)])
                           for j, e in enumerate(day) if j != row and len(e[col][0]) == n]
                for t in range(n):
                    sy = cut(y, t)
                    costs = [need(cut(x, k), sy) for k in range(n)]
                    feasible = [k for k, c in enumerate(costs) if c <= radius]
                    if t in (0, n - 1):
                        assert feasible in ([t], [])
                        endpoint_masks += bool(feasible)
                        continue
                    all_masks += 1
                    assert feasible in ([t], [])
                    ok = feasible == [t]
                    hit += ok
                    hits.append(int(ok))
                    largest = max(largest, costs[t])
                    nxt = min(c for i, c in enumerate(costs) if i != t and 0 < i < n - 1)
                    alternative = nxt if alternative is None else min(alternative, nxt)
                    delta = [u - v for u, v in zip(cut(x, t), sy)]
                    fixed += max(delta) - min(delta) <= 2 * S
                    rate += affine(cut(x, t), sy, S // 2)
                    competitors = [m for m, options in matches
                                   if min(need(o, sy) for o in options) <= radius]
                    shape += bool(competitors)
                    joint += ok and not competitors
                    wrong += len(competitors)
                    cases += len(matches)
                    distances = [abs(F(m["TsTo"]) - F(info["TsTo"]))
                                 for m in competitors if m["Tag"] == info["Tag"]]
                    same += bool(distances)
                    close += bool(distances and min(distances) <= F(2, 5))
            results.append(F(sum(hits), len(hits)))
        scores.append(mean(results))
    assert (all_masks, fixed, rate, hit, endpoint_masks) == (2368, 2096, 2180, 2298, 1420)
    assert (cases, wrong, shape, same, close, joint) == (271668, 1636, 899, 899, 0, 1412)
    assert min(scores) > F(4, 5) and min(map(mean, combinations(scores, 3))) > F(9, 10)
    print("Date rates and overall", *(f"{float(r):.6f}" for r in scores + [mean(scores)]))
    print("Shift, rate, motion, all masks", fixed, rate, hit, all_masks)
    print("Wrong offers, feasible, any, same recording, close, no rival success",
          cases, wrong, shape, same, close, joint)
    print("Thresholds in ms", *(f"{t / (2 * radius):.9f}" for t in (largest, alternative)))
    counts, best, runner = Counter(), [], []
    for x, y in extra:
        order = sorted((need(cut(x, j), y), j) for j in range(len(x)))
        assert order[0][0] <= radius < order[1][0]
        best.append(order[0][0])
        runner.append(order[1][0])
        k = order[0][1]
        counts[0 if k == 0 else 2 if k == len(x) - 1 else 1] += 1
    assert [counts[k] for k in range(3)] == [2, 3, 3]
    print("Natural first, inside, last", *(counts[i] for i in range(3)))
    print("Natural thresholds in ms", *(f"{t / (2 * radius):.9f}" for t in (max(best), min(runner))))


if __name__ == "__main__":
    main(*sys.argv[1:])
