"""Re-read both TSV panels. Check the bin calculation with rational endpoints."""

from collections import defaultdict
import csv
from fractions import Fraction as Q
from itertools import combinations, product
from math import ceil, floor, isqrt
from pathlib import Path
import struct
import sys


def length2(p):
    return sum(x * x for x in p)


def reparse(repo, nav):
    pairs = []
    arrays = {}
    total = dropped = lost = 0
    for part in ("", "zero-"):

        def tab(what):
            with (repo / "experiments" / f"s09-3of4-pace-{part}{what}.tsv").open() as f:
                yield from csv.DictReader(f, delimiter="\t")

        def key(x):
            return (
                part or "ordinary",
                *(x[f] for f in ("wave", "date", "file", "seg_start", "ref")),
            )

        valid = {key(r) for r in tab("buoys")}
        groups = defaultdict(list)
        for i, r in enumerate(tab("clicks"), 2):
            total += 1
            lag = [r[f"tau_{b}_ms"] for b in "ABCD"]
            if r["is_3of4"] != "0" or not all(lag):
                dropped += 1
                continue
            t = [round(1000 * (Q(a) + 1000 * Q(r["t_rel_s"]))) for a in lag]
            groups[key(r)].append((t["ABCD".index(r["ref"])], i, r["tid"], t))
        for name, rows in groups.items():
            for v, w in combinations(sorted(rows), 2):
                if not 0 < w[0] - v[0] <= 40000:
                    continue
                if name not in valid:
                    lost += 1
                    continue
                keys = (part or "ordinary", v[1], w[1])
                pairs.append((keys, name, v, w))
    assert (total, dropped, lost, len(pairs)) == (15301, 1786, 13, 336)
    for (part, i, j), name, v, w in sorted(pairs):
        if name[3] not in arrays:
            arrays[name[3]] = list(
                struct.iter_unpack("<12d", (nav / (name[3] + ".f64")).read_bytes())
            )
        track = arrays[name[3]]
        pos = []
        drift = []
        for ix, (t0, t1) in enumerate(zip(v[3], w[3])):
            pp = []
            for t in sorted([t0, t1]):
                r = track[int(name[4]) + round(Q(t, 1000000))]
                x, y, z = r[3 * ix : 3 * ix + 3]
                pp.append((round(1000 * x), round(1000 * y), round(1000 * abs(z))))
            pos.append(pp[0])
            d2 = length2(a - b for a, b in zip(*pp))
            drift.append(isqrt(d2) + int(isqrt(d2) ** 2 < d2))
        # Reconstruct absolute positions here. Projections use only differences.
        yield (name, tuple(sorted((v[2], w[2])))), {(part, i), (part, j)}, pos, drift, [v[3], w[3]]


def limit(n):
    return 1 + isqrt(n - 1) if n else 0


def projections(row, p, keep, pos, err, lag, ratio, w, bins):
    gaps = []
    for j in keep:
        if j == p:
            continue
        t = Q(w * (row[j] - row[p]), 1000)
        h = ceil(abs(pos[p][2] - pos[j][2]) * ratio)
        center = err[p] + err[j] + h
        g = (pos[j][0] - pos[p][0], pos[j][1] - pos[p][1])
        gaps.append((g, floor(t - center - lag[j]), ceil(t + center + lag[p])))
    minimum = max(Q(isqrt(length2(g)) - hi, 2) for g, lo, hi in gaps)
    if minimum <= 0:
        return None
    tests = []
    for k in range(1, len(gaps) + 1):
        for js in combinations(range(len(gaps)), k):
            for signs in product((-1, 1), repeat=k - 1):
                terms = list(zip(js, (1,) + signs))
                displacement = [sum(z * gaps[j][0][a] for j, z in terms) for a in (0, 1)]
                if length2(displacement):
                    tests.append((terms, length2(displacement)))
    if not tests:
        return None
    eta = 1 / ratio**2
    answer = []
    for j in range(bins):
        limits = [Q(j + q, bins) / minimum for q in (0, 1)]
        strips = []
        for g, low, high in gaps:
            d = length2(g)
            cap = limit(d)
            mins = []
            maxes = []
            for alpha, q in product((eta, 1), limits):

                def score(delay):
                    return (q * d - alpha * (2 * delay + q * delay**2)) / 2

                mins.append(score(high))
                maxes.append(score(low))
            lo = max(-cap, floor(min(mins)))
            hi = cap if low * limits[1] < -1 else min(cap, ceil(max(maxes)))
            if lo > hi:
                break
            strips.append((lo, hi))
        if len(strips) != len(gaps):
            continue
        directions = []
        for terms, d in tests:
            cap = limit(d)
            lo = max(-cap, sum(min(s * strips[a][0], s * strips[a][1]) for a, s in terms))
            hi = min(cap, sum(max(s * strips[a][0], s * strips[a][1]) for a, s in terms))
            if lo > hi:
                break
            directions.append((lo, hi, d))
        if len(directions) == len(tests):
            answer.append((limits, directions))
    return answer


def possible(x, y, d, ratio):
    for ((q, r), one), ((_s, t), two) in product(x, y):
        inv = q / (1 + d * q)
        if t < inv:
            continue
        m = (1 / (ratio**2 * (1 + d * r)), ratio**2)
        z = 2 * d * (t - inv)
        for (a, b, l), (p, f, l2) in zip(one, two):
            assert l == l2
            bounds = [c * j for c, j in product((a, b), m)]
            margin = max(0, min(bounds) - f, p - max(bounds))
            if margin**2 > l * z:
                break
        else:
            return True
    return False


def audit(points, drift, times, c, keep=(0, 1, 2, 3)):
    ratio = Q(c.w, c.u)
    E = [ceil(ratio * (c.position + d + 1) + Q(c.w * (c.pick + 1), 1000)) for d in drift]
    lag = [
        ceil(Q(c.w * c.late_us, 1000) + ratio * (2 * z if c.surface else 0)) for _, _, z in points
    ]
    if c.sorted_marks:
        keep = [
            i for i in keep if Q(abs(times[0][i] - times[1][i]) * c.w, 1000) - 2 * E[i] - lag[i] > 0
        ]
        times = list(zip(*(sorted(v) for v in zip(*times))))
    if len(keep) < 2:
        return ("skip", "skip")
    addition = ceil(
        Q(c.w * (c.earlier_us + c.horizon_us), 1000)
        + ratio * (c.ear_mm + Q(20 * c.horizon_us, 1000))
    )
    edges = [
        [
            ceil(Q((times[1 - m][i] - times[m][i]) * c.w, 1000)) + 2 * E[i] + lag[i] + addition
            for i in range(4)
        ]
        for m in (0, 1)
    ]
    result = ["order" if min(row[i] for i in keep) < 0 else "open" for row in edges]
    for i in keep:
        values = [projections(t, i, keep, points, E, lag, ratio, c.w, c.bins) for t in times]
        if [] in values:
            return ("inconsistent", "inconsistent")
        if None in values:
            continue
        for m in (0, 1):
            if result[m] == "open" and not possible(values[m], values[1 - m], edges[m][i], ratio):
                result[m] = f"layers-{i}"
    return tuple(result)


def compare(links, packed, detail=False):
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    from study import load, CHECKS, ALL

    original = load(links, packed)
    count = parent = 0
    for src, r in zip(reparse(root.parents[1], packed), original, strict=True):
        group, keys, pos, drift, times = src
        assert r.group == group and keys == r.keys and r.day == group[0][2]
        assert drift == r.motion
        assert all(tuple(a) == tuple(b) for a, b in zip(times, r.times))
        assert all(
            all(p[d] - pos[0][d] == q[d] - r.positions[0][d] for d in range(3))
            for p, q in zip(pos, r.positions)
        )
        assert all(p[2] == q[2] for p, q in zip(pos, r.positions))
        runs = [(CHECKS["primary"], ALL)]
        if detail and r.parent:
            runs.extend((c, ALL) for k, c in CHECKS.items() if k != "primary")
            runs.extend((CHECKS["primary"], tuple(j for j in ALL if j != d)) for d in ALL)
        for c, keep in runs:
            found = audit(pos, drift, times, c, keep)
            assert found == r.score(c, keep), (c, keep, found, r.score(c, keep))
            if r.parent and keep == ALL and c == CHECKS["primary"]:
                parent += int(all(x == "order" or x.startswith("layers-") for x in found))
            count += 1
            if count % 100 == 0:
                print("Checked", count, flush=True)
    assert count == (853 if detail else 336)
    print("Independent TSV and navigation reconstruction", len(original))
    print("Rational interval comparisons", count, "primary exclusions", parent)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (3, 4):
        raise SystemExit("audit.py PARENT NAVIGATION [--detail]")
    compare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] == ["--detail"])
