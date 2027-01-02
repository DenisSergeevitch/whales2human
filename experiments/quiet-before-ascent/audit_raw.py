"""Rebuild raw pressure seconds, grid scores and event lists independently.
No imports from the analysis. Requires original local inputs and a private replay.
"""

import sys
import csv
import json
from itertools import permutations
from fractions import Fraction
from bisect import bisect_left, bisect_right
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
import numpy as np
from scipy.io import loadmat

M = 10**6
pairs = [
    (1, "sw14_106", {"a": 0, "b": 1289800}),
    (2, "sw14_114", {"a": 0, "b": 428600}),
    (3, "sw14_119", {"a": 0, "b": 187017}),
    (4, "sw15_061", {"b": 0, "c": 383384}),
    (5, "sw15_078", {"a": 0, "b": 122422, "c": 246684}),
    (6, "sw15_090", {"a": 0, "b": 144972}),
    (6, "sw15_091", {"a": 0, "b": 201147}),
    (7, "sw15_100", {"a": 0, "b": 275100}),
]


@lru_cache(maxsize=1)
def read(source, data):
    """Parse once per audit process. Only read-only views are shared across the checks."""
    return tuple(_load(source, data))


def _load(source, data):
    with open(source / "experiments/behaviour-labels/deployments.csv") as f:
        wear = {
            a["tag"]: (int(a["on_whale_s"]) + 30, int(a["off_whale_s"]) - 30)
            for a in csv.DictReader(f)
        }
    bad = defaultdict(set)
    with open(source / "experiments/pressure-faults/faults.csv") as f:
        for r in csv.DictReader(f):
            bad[r["tag"]].update(
                range(round(10 * float(r["start_s"])) - 10, round(10 * float(r["end_s"])) + 11)
            )
    names = {d + c for _, d, q in pairs for c in q}
    instants = {n: set() for n in names}
    with open(data / "clall.txt", "rt") as f:
        rows = csv.reader(f, delimiter=" ")
        next(rows)
        for _, t, s, z in rows:
            if s in instants:
                instants[s].add(round(Fraction(t) * M))
    for g, d, tags in pairs:
        group = []
        for c in tags:
            name = d + c
            on, stop = wear[name]
            raw = loadmat(data / "S06" / (name + "prh10.mat"), variable_names=["p", "fs"])
            assert raw["fs"].item() == 10
            a = raw["p"].ravel().astype(float)
            end = (
                stop + 11
                if name.endswith("091a")
                else min(stop, 16346)
                if name.endswith("078c")
                else stop
            )
            dep = [float("nan")] * (end + 1)
            for e in range(on + 1, end + 1):
                k = (e - 1) * 10
                if name.endswith("091a") and k >= 64320:
                    k -= 112
                    if k < 64320:
                        continue
                if k + 10 > stop * 10 or any(t in bad[name] for t in range(k, k + 10)):
                    continue
                piece = sorted(a[k : k + 10])
                if len(piece) == 10 and all(map(np.isfinite, piece)):
                    dep[e] = (piece[4] + piece[5]) / 2
            x = sorted(z for z in instants[name] if M * on <= z < end * M)
            group.append(Track(name, g, x, np.array(dep), tags[c] * 10000, on, end))
        yield group


class Track:
    def __init__(self, name, g, x, p, offset, on, end):
        self.name, self.g, self.x, self.z, self.offset, self.on, self.off = (
            name,
            g,
            x,
            p,
            offset,
            on,
            end,
        )
        self.beg = np.zeros(len(p), dtype=int)
        self.able = set()
        self.still = set()
        self.ons = []
        self.bad = np.flatnonzero(np.isnan(p)).tolist()
        n = 0
        start = 1
        for t, de in enumerate(p):
            if not de >= 100:
                start = t + 1
            self.beg[t] = start
            if de >= 200 and t >= start + 299:
                self.able.add(t)
                if (
                    p[t - 60] - de <= 5
                    and p[t - 120] - de <= 5
                    and (p[t - 20] - p[t - 10] < 3 or p[t - 10] - de < 3)
                ):
                    self.still.add(t)
            n = n + 1 if t >= 10 and p[t - 10] - p[t] >= 5 else 0
            if n == 51:
                self.ons.append(t - 60)

    def follow(self, t, k):
        return t + k < len(self.z) and bisect_right(self.bad, t + k) == bisect_right(self.bad, t)

    def predictor(self, t, own):
        start = self.beg[t]
        bottom = max(self.z[start : t + 1])
        age = (t - start + 1) / 60
        row = [self.z[t]] + [self.z[t] - self.z[t - j] for j in (10, 20, 60, 120, 299)]
        row[1:] = [-v for v in row[1:]]
        row += [bottom, self.z[t] / bottom, age] + [max(age - j, 0) for j in (20, 30, 40)]
        if own:
            c = bisect_right(self.x, M * t)
            b = bisect_right(self.x, M * (t - 60))
            a = bisect_right(self.x, M * (t - 120))
            row += [c - b, b - a, min(120, (t * M - self.x[c - 1]) / M) if c else 120]
        return row


@lru_cache(maxsize=10000)
def common(A, B, k):
    a = A.x[k]
    b = a + A.offset - B.offset
    x = A.x[bisect_left(A.x, a - 60 * M) : k + 1]
    y = B.x[bisect_left(B.x, b - 60 * M) : bisect_right(B.x, b)]
    t = sorted(i - a - j + b for i in x for j in y if abs(i - a - j + b) <= 3 * M)
    j = 0
    for i, v in enumerate(t):
        while v - t[j] > 4000:
            j += 1
        if i - j + 1 >= 4 and (i - j + 1) * 5 >= min(len(x), len(y)):
            return True
    return False


def eight(A, k):
    return k >= 7 and all(300000 <= A.x[j] - A.x[j - 1] <= 2000000 for j in range(k - 6, k + 1))


def cue(A, B, u):
    k = bisect_right(A.x, u * M) - 1
    if k < 7 or not eight(A, k):
        return -1
    wait = u * M - A.x[k]
    if wait < 2500000 or wait > 480 * M:
        return -1
    if not (
        A.x[k - 7] + A.offset >= B.on * M + B.offset and A.x[k] + A.offset < B.off * M + B.offset
    ):
        return -1
    return -1 if common(A, B, k) else wait


def decisions(A, B):
    for t in sorted(B.still):
        if t % 10 != 0:
            continue
        u = t - 10 + (B.offset - A.offset) // M
        if u not in A.able:
            continue
        own = B.predictor(t, True)
        other = A.predictor(u, False)
        x = own + other + [abs(own[0] - other[0]), own[8] - other[8], own[8] * other[8]]
        start = next((s for s in B.ons if t + 10 <= s <= t + 120), -1)
        yield (
            (A.name, B.name, t),
            (B.g, u, x, B.follow(t, 180), cue(A, B, u), cue(A, B, u - 120), start),
        )


def event_read(A, B):
    off = A.offset - B.offset

    def eligible(x):
        b = (x + off) // M
        return (
            x // M in A.able
            and b in B.still
            and x >= M * (A.on + 60)
            and x < M * (A.off - 480)
            and B.follow(b, 680)
        )

    anchors = []
    for j, a in enumerate(A.x):
        gap = min(A.x[j + 1] - a if j + 1 < len(A.x) else 481 * M, 481 * M)
        if gap <= 3 * M or not eligible(a):
            continue
        if eight(A, j) and not common(A, B, j):
            anchors.append([4 * (a + off), 4 * gap])
    targets = [
        s * 4 * M for s in B.ons if any(eligible(t * M - off) for t in range(s - 610, s - 22))
    ]
    return anchors, targets


def run(source, data, record):
    grid = {}
    events = {
        v["A"]: (v["B"], v["anchors"], v["targets"])
        for pair in json.loads((record / "events/base-private.json").read_text())
        for v in pair
    }
    with np.load(record / "tags.npz", allow_pickle=False) as x:
        per = 0
        for group in read(source, data):
            for obj in group:
                np.testing.assert_array_equal(x[obj.name + "_t"], obj.x)
                np.testing.assert_array_equal(x[obj.name + "_z"], obj.z)
                per += sum(np.isfinite(obj.z))
            for A, B in permutations(group, 2):
                grid.update(decisions(A, B))
                if A.name in events and B.name == events[A.name][0]:
                    assert event_read(A, B) == events.pop(A.name)[1:]
            common.cache_clear()
    assert not events
    print("exact seconds", per, "14 directed anchor/target lists matched, all tag marks")
    with np.load(record / "grid/grid.npz", allow_pickle=False) as archive:
        d = dict(archive)
    assert len(d["t"]) == len(grid)
    cols = []
    for i, k in enumerate(zip(d["a"], d["b"], d["t"])):
        vals = grid.pop(k)
        for name, v in zip(("group", "u", "x", "valid", "age", "lag", "base"), vals):
            if name == "x":
                np.testing.assert_allclose(d[name][i], v, rtol=0, atol=1e-10)
                cols.append(v)
            else:
                assert d[name][i] == v, (k, name, v, d[name][i])
    assert not grid
    print("all grid keys, fields, grades", len(cols))
    a = np.asarray(cols)
    use = d["valid"]
    groups = d["group"]
    perkey = Counter(zip(d["b"][use], d["t"][use]))
    bygroup = defaultdict(set)
    for t, g, b in zip(d["t"][use], groups[use], d["b"][use]):
        bygroup[g].add((b, t))
    v = np.array(
        [
            1 / len(bygroup) / len(bygroup[g]) / perkey[b, t] if ok else 0.0
            for ok, g, b, t in zip(use, groups, d["b"], d["t"])
        ]
    )
    np.testing.assert_allclose(v, d["w"], atol=1.0e-18, rtol=1.0e-13)
    for mode, size in [("own", 15), ("context", a.shape[1])]:
        matrix = a[:, :size]
        y = d["base"] >= 0
        linear = np.zeros(len(use))
        for g in bygroup:
            tr = use & (groups != g)
            w = v[tr] / v[tr].sum()
            mu = np.average(matrix[tr], axis=0, weights=w)
            sd = np.sqrt(np.average((matrix[tr] - mu) ** 2, axis=0, weights=w))
            sd[sd < 1e-9] = 1
            z = np.column_stack([np.ones(len(a)), (matrix - mu) / sd])
            data_x = np.vstack([np.sqrt(w[:, None]) * z[tr], np.sqrt(0.1) * np.eye(size + 1)[1:]])
            data_y = np.r_[np.sqrt(w) * y[tr], np.zeros(size)]
            coef = np.linalg.lstsq(data_x, data_y, rcond=None)[0]
            if not np.isfinite(coef).all():
                raise FloatingPointError(f"non-finite audit coefficients in block {g}")
            linear[groups == g] = np.einsum("ni,i->n", z[groups == g], coef, optimize=False)
        # Check both fits before clipping can hide extreme predictions.
        primary = d[mode + "_linear"]
        if not (np.isfinite(linear).all() and np.isfinite(primary).all()):
            raise FloatingPointError("non-finite linear score in audit")
        np.testing.assert_allclose(linear, primary, rtol=0, atol=1e-10, equal_nan=False)
        print(mode, "largest linear difference", float(np.max(np.abs(linear - primary))))
        pred = np.clip(linear, 0, 1)
        h = np.rint(pred * M).astype(int)
        np.testing.assert_array_equal(h, d[mode])
        print(mode, "all rounded predictions match. Loss", np.sum(v * (h / M - y) ** 2))
    for method, q in [("plus", "age"), ("earlier", "lag")]:
        m = np.minimum(d["context"] + 100000 * (d[q] >= 30 * M), M)
        np.testing.assert_array_equal(m, d[method])
    print("all updates verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    run(*map(Path, sys.argv[1:]))
