"""Separate calculation from the pinned input files. Run score.py to check digests first.

Use direct line joins, duration bins instead of a tree, and interpolate the
three sensor channels before differencing. No imports from the main analysis.
"""

import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import accumulate, combinations, groupby, pairwise
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

LIMIT = {
    "119a": (697, 33363),
    "119b": (0, 31572),
    "090a": (0, 36851),
    "090b": (0, 32423),
    "091a": (0, 31504),
    "091b": (5373, 29500),
    "078a": (0, 35538),
    "078b": (642, 18930),
    "078c": (0, 16346),
}
SMALL = 1e-9


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return dict(enumerate(csv.DictReader(src), 2))


def good(k, x, y):
    low, high = LIMIT[k]
    return (
        x >= low + 20 - SMALL
        and y <= high - 20 + SMALL
        and (k != "091a" or x > 6492 + SMALL or y < 6372 - SMALL)
    )


def elapsed(k, t):
    return t + 11.23 if k == "091a" and t > 6432 else t


def local(row):
    return row["Tag"][-4:]


def pattern(row):
    n = min(41, int(row["nClicks"]))
    return tuple(float(row.get(f"ICI{j}") or 0) for j in range(1, n))


def census(root):
    s = read(root / "retagged.csv")
    orig = read(root / "sperm-whale-dialogues.csv")
    links = read(Path(__file__).resolve().parents[2] / "tools/coda-pairs.csv")
    pairs = [
        (int(r["line"]), int(r["other_line"]), int(r["part"]))
        for r in links.values()
        if r["table"] == "S19A"
    ]
    counts = Counter(i for a, b, _ in pairs for i in [a, b])
    ts, all_times, starts = {}, defaultdict(list), defaultdict(dict)
    for i, r in s.items():
        k, t = local(r), float(r["TsTo"])
        ts[i] = list(accumulate((v for v in pattern(r) if v > 0), initial=t))
        all_times[k].extend(ts[i])
        if k in LIMIT and good(k, t, t):
            starts[k][i] = elapsed(k, t)
    for v in all_times.values():
        v.sort()

    def isolated(i):
        other = all_times[local(s[i])].copy()
        for t in ts[i]:
            other.remove(t)
        return all(not other or min(abs(t - z) for z in other) > 0.002 + SMALL for t in ts[i])

    def copied(row):
        m = [
            v
            for v in orig.values()
            if v["REC"] == row["REC"]
            and float(v["TsTo"]) == float(row["TsTo"])
            and int(v["nClicks"]) == int(row["nClicks"])
            and max(abs(x - y) for x, y in zip(pattern(row), pattern(v))) <= 0.000001 + SMALL
        ]
        return len(m) == 1 and (m[0]["Whale"] == "1") == bool(float(row["Focal"]))

    used, reference = defaultdict(list), defaultdict(set)
    for i, j, part in pairs:
        l, r = s[i], s[j]
        a, b = local(l), local(r)
        reference[a, b].add((i, j))
        if a not in LIMIT or part or counts[i] + counts[j] != 2:
            continue
        x, y = ts[i], ts[j]
        if not (len(x) == len(y) == int(l["nClicks"]) == int(r["nClicks"]) and 3 <= len(x) <= 41):
            continue
        if min(pattern(l) + pattern(r)) < 0.015 - SMALL or any(
            abs(z - w) > 0.002 + SMALL for z, w in zip(pattern(l), pattern(r))
        ):
            continue
        d = [z - w for z, w in zip(x, y)]
        if (
            max(d) - min(d) > 0.005 + SMALL
            or not good(a, x[0], x[-1])
            or not good(b, y[0], y[-1])
            or not isolated(i)
            or not isolated(j)
        ):
            continue
        side = None
        if {l["Focal"], r["Focal"]} == {"1.0", "0.0"} and copied(l) and copied(r):
            side = 0 if l["Focal"] == "1.0" else 1
        used[a, b].append((x, y, side))
    return starts, all_times, used, reference


def regular(root):
    names = {f"sw{14 if k.startswith('119') else 15}_{k}": k for k in LIMIT}
    data = defaultdict(set)
    with (root / "clall.txt").open("rb") as file:
        next(file)
        for row in file:
            if b"sw1" in row:
                _, v, tag, _ = row.split()
                k = names.get(tag.strip(b'"').decode())
                if k:
                    data[k].add(float(v))
    for k in LIMIT:
        times = sorted(data[k])
        if k == "091a":
            yield k, [t for t in times if t < 6432 - SMALL]
            yield k, [t - 11.23 for t in times if t > 6443.23 + SMALL]
        else:
            yield k, times


def choose(root, marks):
    full, masked, long = defaultdict(list), defaultdict(list), defaultdict(list)
    for k, values in regular(root):
        group = 0
        runs = []
        for i, t in enumerate(values):
            if i and not 0.25 - SMALL <= t - values[i - 1] <= 1.5 + SMALL:
                group += 1
            runs.append((group, t))
        for _, run in groupby(runs, key=lambda v: v[0]):
            line = [z for _, z in run]
            for length, stride in ((8, 1), (48, 48)):
                for p in range(0, len(line) - length + 1, stride):
                    u = line[p : p + length]
                    if not good(k, u[0], u[-1]):
                        continue
                    q = bisect_left(marks[k], u[0] - 60 - SMALL)
                    clean = q == len(marks[k]) or marks[k][q] > u[-1] + 60 + SMALL
                    if length == 8:
                        window = tuple(elapsed(k, x) for x in u)
                        full[k].append(window)
                        if clean:
                            masked[k].append(window)
                    elif clean:
                        long[k].append(u)
    return full, masked, long


def selected(left, right):
    # All candidates within 4 ms must agree on their first three and
    # all seven gaps to within a single cell each (5 ms per bin).
    def cell(w):
        return int((w[3] - w[0]) * 200), int((w[7] - w[0]) * 200)

    buckets = defaultdict(list)
    for w in right:
        buckets[cell(w)].append(w)
    links = []
    for a in left:
        u, v = cell(a)
        for p in range(u - 1, u + 2):
            for q in range(v - 1, v + 2):
                for b in buckets.get((p, q), ()):
                    d = [x - y for x, y in zip(a, b)]
                    if max(d) - min(d) <= 0.004 + SMALL:
                        links.append((a, b, median(d)))
    ca, cb = Counter(a for a, _, _ in links), Counter(b for _, b, _ in links)
    picked, blocked = [], set()
    for a, b, d in links:
        if ca[a] == cb[b] == 1:
            batch = {(side, t) for side, w in enumerate((a, b)) for t in w}
            if not batch & blocked:
                picked.append((median(a), d))
                blocked.update(batch)
    if not picked:
        return []
    starts = sorted({d for _, d in picked})
    lo = max(starts, key=lambda x: sum(x <= d <= x + 1 + SMALL for _, d in picked))
    return [(t, d) for t, d in picked if lo <= d <= lo + 1 + SMALL]


def time_model(points, origin=0):
    bins = defaultdict(list)
    for a, d in points:
        bins[(a - origin) // 300].append((a, d))
    if len(bins) < 2:
        return None
    first, last = [list(map(median, zip(*bins[t]))) for t in (min(bins), max(bins))]
    slope = (last[1] - first[1]) / (last[0] - first[0])
    if abs(slope) <= 50e-6:
        return first[0], last[0], first[1] - slope * first[0], slope
    return None


def stresses(points, timed):
    dividers = sorted({0, 300, *(t % 300 for t, _ in points)})
    partitions = {}
    for left, right in pairwise(dividers):
        x = (left + right) / 2
        labels = [int((t - x) // 300) for t, _ in points]
        partitions[tuple(v - labels[0] for v in labels)] = time_model(points, x)
    episodes = []
    for item in points:
        if not episodes or item[0] - episodes[-1][-1][0] > 60 + SMALL:
            episodes.append([])
        episodes[-1].append(item)
    dropped = [time_model([w for w in points if w not in g]) for g in episodes]
    for name, runs in [("phases", list(partitions.values())), ("deletions", dropped)]:
        valid = [x for x in runs if x]
        if not valid:
            print(name, 0, len(runs))
            continue
        worst = [max(abs(d - c - m * t) for _, _, c, m in valid) for t, d in timed]
        print(
            name,
            len(valid),
            len(runs),
            *(sum(v <= z + SMALL for v in worst) for z in (0.01, 0.1)),
            f"max_ms={max(worst) * 1000:.3f}",
        )


def test_clocks(starts, used, reference, full, masked):
    print("All sequence matches from independent duration bins")
    for a, b in combinations(sorted(LIMIT), 2):
        if a[:3] != b[:3]:
            continue
        model = time_model(selected(full[a], full[b]))
        if model is not None:
            _, _, intercept, slope = model
            choices = [
                (i, j)
                for i, x in starts[a].items()
                for j, y in starts[b].items()
                if abs((1 - slope) * x - intercept - y) <= 0.010 + SMALL
            ]
            hits = Counter(n for tup in choices for n in tup)
            links = {(i, j) for i, j in choices if hits[i] == hits[j] == 1}
            ref = reference[a, b]
            print(
                a,
                b,
                "agreements/predicted/reference",
                len(ref & links),
                len(links),
                len(ref),
                "extra",
                sorted(links - ref),
            )
        points = selected(masked[a], masked[b])
        model = time_model(points)
        if model is None:
            print(a, b, "no masked line")
            continue
        first, last, offset, slope = model
        cases = []
        timed = []
        for x, y, side in used[a, b]:
            t = elapsed(a, median(x))
            d = median(elapsed(a, u) - elapsed(b, v) for u, v in zip(x, y))
            timed.append((t, d))
            cases.append((d - (offset + slope * t), first - SMALL <= t <= last + SMALL, side))
        d = [abs(x) for x, _, _ in cases]
        print(
            a,
            b,
            f"masked slope_ppm={1e6 * slope:.3f} n={len(cases)} abs_s={median(d):.6f} max={max(d):.6f}",
            "inside",
            sum(v for _, v, _ in cases),
        )
        counts = []
        for ms in [0, 2, 5, 10, 20, 50]:
            z = [
                (v > 0) == side
                for v, _, side in cases
                if side is not None and abs(v) > ms / 1000 + SMALL
            ]
            counts.append(f"{sum(z)}/{len(z)}")
        print("  earlier wins", *counts)
        stresses(points, timed)
        possible = [(d - 0.010, d + 0.010) for d, _, _ in cases]
        low = max(q[0] for q in possible)
        high = min(q[1] for q in possible)
        if low <= high:
            print(
                f"equivalent_ms {low * 1000:+.4f} {high * 1000:+.4f}",
                "forced",
                sum(not low <= v <= high for v, _, k in cases if k is not None),
            )


def learn(x, blocks, *, presplit=False):
    def representation(t):
        pos = np.asarray(t) * 10
        lower = np.floor(pos).astype(int)
        h = (pos - lower)[..., None, None]
        jj = lower[..., None] + np.arange(-3, 4)
        readings = (1 - h) * x[jj] + h * x[jj + 1]
        z = (readings[..., 2:, :] + readings[..., :-2, :] - 2 * readings[..., 1:-1, :]).reshape(
            *pos.shape, 15
        )
        size = np.sqrt(np.sum(z * z, axis=-1))
        return np.mean(z / np.where(size > 0, size, 1)[..., None], axis=-2)

    train = np.array(blocks if presplit else [v for i, v in enumerate(blocks) if i % 5 != 4])
    positive = representation(train)
    background = np.mean([representation(train + 17), representation(train - 17)], axis=0)
    y = positive - background
    q = np.cov(y.T, bias=True)
    eig, axes = np.linalg.eigh(q)
    v = axes.T @ y.mean(axis=0)
    reg = eig + eig.mean() / 10
    w = axes @ (v / reg) / np.sqrt(sum(v * v / reg))
    return lambda t: representation(t) @ w


def test_motion(root, long, used):
    score = {}
    # Independent exclusion by the named end of the earlier examples, joined
    # by local onset rather than pair indices. Check the counts in overlap.py.
    printed = {
        *range(7059, 7070),
        7380,
        7381,
        7382,
        7384,
        *range(7655, 7661),
        *range(8546, 8561),
        *range(8566, 8572),
        *range(8624, 8627),
    }
    ids = defaultdict(set)
    for r in read(root / "retagged.csv").values():
        ids[local(r), float(r["TsTo"])].add(int(r["codaNUM2018"] or -1))
    rest = defaultdict(lambda: [[], []])
    repeated = []
    for k in LIMIT:
        path = next((root / "S06").glob(f"sw??_{k}prh10.mat"))
        x = loadmat(path, variable_names=["A"])["A"].astype(float)
        score[k] = learn(x, long[k])
    dates = []
    total = np.zeros(10)
    print("A wins actual -17 +17 -.25 +.25 reverse a-.1 a+.1 b-.1 b+.1")
    for (a, b), rows in sorted(used.items()):
        results = [[], []]
        for x, y, side in rows:
            if side is None:
                continue

            def patterns(t, k):
                common = [np.array(t) + u for u in (0, -17, 17, -0.25, 0.25)]
                flip = list(accumulate(np.diff(t)[::-1], initial=t[0]))
                stress = [np.array(t) + u if s == k else t for s in (0, 1) for u in (-0.1, 0.1)]
                return np.array([*common, flip, *stress])

            gap = (score[a](patterns(x, 0)) - score[b](patterns(y, 1))) * (1 - 2 * side)
            results[side].append(np.where(abs(gap) <= 1e-10, 0.5, gap > 0))
            u, v = ids[a, x[0]], ids[b, y[0]]
            if len(u) != 1 or len(v) != 1:
                raise ValueError("ambiguous time join")
            bucket = repeated if (u | v) & printed else rest[a, b][side]
            bucket.append(results[side][-1])
        if not any(results):
            continue
        v = np.vstack([rows_by_side for rows_by_side in results if rows_by_side])
        total += v.sum(axis=0)
        stable = (v == v[:, 0:1])[:, 6:].all(axis=1)
        print(
            a,
            b,
            list(map(len, results)),
            *(int(z) for z in v.sum(axis=0)),
            f"stable {sum(v[stable, 0]):g}/{sum(stable)}",
        )
        if min(map(len, results)) >= 3:
            dates.append(np.mean([np.mean(z, axis=0) for z in results], axis=0))
    print("pooled", *total.astype(int))
    print("balanced", *(f"{q:.4f}" for q in np.mean(dates, axis=0)))
    print("earlier examples", len(repeated), *np.sum(repeated, axis=0).astype(int))
    remaining = [v for pair in rest.values() for side in pair for v in side]
    print("remaining", len(remaining), *np.sum(remaining, axis=0).astype(int))
    by_date = [
        (np.mean(a, axis=0) + np.mean(b, axis=0)) / 2
        for a, b in rest.values()
        if min(len(a), len(b)) >= 3
    ]
    print("remaining dates", len(by_date), *(f"{q:.4f}" for q in np.mean(by_date, axis=0)))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    starts, marks, used, reference = census(root)
    full, masked, long = choose(root, marks)
    test_clocks(starts, used, reference, full, masked)
    test_motion(root, long, used)
