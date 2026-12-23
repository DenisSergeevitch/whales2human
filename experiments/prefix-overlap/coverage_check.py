"""Optional observation checks for T-1626, on the same recordings as the forecasts."""

import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations
from math import ceil, floor
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from query import edges, overview, recover, rows, verify

HERE = Path(__file__).resolve().parent

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SIDES = "787843c1d131a6ab57f5cf4f59aacb9a3132997669522c2542017b5c76c40a08"


class Depth:
    def __init__(self, path):
        self.path = path
        m = loadmat(path, variable_names=["p", "fs"])
        self.p = m["p"].ravel()
        self.fs = float(m["fs"].item())
        verify(self.fs in (10, 12.5) and np.isfinite(self.p).all(), path.name)
        self.z = self.p[np.rint(np.arange(int(len(self.p) / self.fs)) * self.fs).astype(int)]
        ix = np.flatnonzero(self.z > 20)
        self.start, self.stop = map(int, (ix[0], ix[-1]))

    def worn(self, start, end):
        return self.start <= start and end <= self.stop

    def pressure(self, start, end):
        # Include the latest native sample already available at the start.
        a, b = [floor(t * self.fs + 1e-7) for t in (start, end)]
        verify(0 <= a <= b < len(self.p), "outside pressure record")
        return self.p[a : b + 1]


@dataclass
class Call:
    t: float
    dur: float
    n: int
    gaps: tuple
    own: bool


def inputs(root):
    manifest = HERE.parent / "dive-depth.sha256"
    pins = {n: h for h, n in map(str.split, manifest.read_text().splitlines())}
    depth = {}
    for name, h in pins.items():
        if name.startswith("S06/"):
            path = root / name
            verify(sha256(path.read_bytes()).hexdigest() == h, "wrong version " + name)
            depth["sw" + path.name[5:9]] = Depth(path)
    verify(len(depth) == 23, "expected 23 deployments")
    annotations = defaultdict(list)
    clocks = {}
    for r in rows(root / S19A, pins[S19A]):
        tag = r["Tag"]
        if tag == "sw133b":
            continue  # missing focal flags, pressure still valid for S01
        verify(float(r["Focal"]) in (0, 1), "unknown role")
        if tag in ("sw091a", "sw091b"):
            h, m, s = map(int, r["TagOnTime"].split(":"))
            verify(
                clocks.setdefault(tag, h * 3600 + m * 60 + s) == h * 3600 + m * 60 + s,
                "mixed clock",
            )
        # #1487 compares nClicks and the 40 stored fields separately. A 54-click row
        # on 061b has fewer columns than gaps and there is no other tag on its date.
        gaps = tuple(float(r["ICI" + str(j)]) for j in range(1, 41))
        annotations[tag].append(
            Call(
                float(r["TsTo"]),
                float(r["Duration"]),
                int(r["nClicks"]),
                gaps,
                float(r["Focal"]) == 1,
            )
        )
    for v in annotations.values():
        v.sort(key=lambda c: c.t)
    return depth, annotations, clocks


def same(x, y):
    return len(x) == len(y) and all(abs(a - b) < 0.002 for a, b in zip(x, y))


def offsets(data):
    # As in #1487, at least five similar rhythms support the same offset.
    for a, b in permutations(sorted(data), 2):
        if a[:-1] != b[:-1]:
            continue
        lags = [u.t - v.t for u in data[a] for v in data[b] if u.n == v.n and same(u.gaps, v.gaps)]
        if len(lags) < 5:
            continue
        close = max(([w for w in lags if abs(z - w) < 0.5] for z in lags), key=len)
        if len(close) >= 5:
            yield (a, b), (median(close), len(close))


def compare_views(d, data, clocks, offset, db, cases, pred):
    # Match field records across 091b and 091a, ignoring assigned role names.
    a, b = "sw091a", "sw091b"
    delta, n = offset[a, b]
    starts = {v["i"]: v["t"] / 1e7 for v in db.execute("select * from marks where k=1")}
    gaps = defaultdict(list)
    for x in db.execute("select * from increments where k>1 order by k"):
        gaps[x["i"]].append(x["dn"] / 1e7)

    def aligns(i, j):
        return abs(starts[j] - starts[i] - delta) < 1 and same(gaps[i], gaps[j])

    match = [
        (i, j) for i in pred if pred[i].tag == b for j in pred if pred[j].tag == a and aligns(i, j)
    ]
    full = [
        (i, j) for i, j in match if all(aligns(cases[i][k], cases[j][k]) for k in ("pid", "aid"))
    ]
    verify(
        len(set(i for i, j in match)) == len(match) == len(set(j for i, j in match)),
        "ambiguous matches",
    )
    verify((n, len(match), len(full)) == (60, 21, 17), "recorder overlap")
    print(
        "091 support / offset / B matches / full triples", n, round(delta, 4), len(match), len(full)
    )
    seen = {r["i"] for r in db.execute("select i from calls where tag=?", (a,))}
    verify(not any(aligns(i, j) for i in (2823, 2824) for j in seen), "April coverage changed")
    first = starts[cases[2823]["pid"]]
    end = starts[2824] + sum(gaps[2824])
    for lag in (delta, clocks[b] - clocks[a]):
        t, u = first + lag, end + lag
        verify(d[a].worn(t - 120, u + 120), "outside attachment proxy")
        distance = min(max(t - v.t, v.t - u, 0) for v in data[a])
        print(
            "091a lag / nearest listed start (s) / max depth within 120 s (m)",
            round(lag, 4),
            round(distance, 1),
            round(float(max(d[a].pressure(t - 120, u + 120))), 3),
        )


def pressure_screen(root, d, data, clocks, offset):
    db, cases, pred, ids = recover(root / "S01/sperm-whale-dialogues.csv")
    remove = {v["bid"] for v in edges(db, ids)}
    start = {r["i"]: r["t"] / 1e7 for r in db.execute("select i,t from marks where k=1")}
    limits = {}
    for i in sorted(ids):
        z = d[pred[i].tag]
        left, right = start[cases[i]["pid"]], cases[i]["deadline"] / 1e7
        verify(z.worn(left, right), "outside attachment proxy")
        p = z.pressure(left, right)
        limits[i] = min(p), max(p)
        if i in remove or pred[i].joint != pred[i].control:
            print(
                "B / min depth since P / at B2", i, round(float(min(p)), 3), round(float(p[-1]), 3)
            )
    for depth in (float("inf"), 200):
        keep = {i for i, (s, t) in limits.items() if s >= 2 and t < depth}
        overview(f"Depth 2 to <{depth}", pred, keep)
        overview("Also omit flags", pred, keep - remove)
    compare_views(d, data, clocks, offset, db, cases, pred)
    db.close()


def context(d, data, offset):
    """Presence in S19A. Split a bout at a depth class change or a gap over 120 s."""
    bins = Counter()
    groups = []
    for (a, b), (lag, _) in offset.items():
        z = d[a]
        previous = None
        for v in data[b]:
            t = v.t + lag
            lo, hi = floor(t), ceil(t + v.dur)
            if t <= 0 or t + v.dur >= len(z.z) - 1 or not z.worn(lo, hi):
                continue
            listed = any(abs(x.t - t) < 1 and v.n == x.n for x in data[a])
            shallow = float(min(z.z[lo : hi + 1]))
            if -9 <= shallow < 0.5:
                bins[shallow < 0, listed] += 1
            p = z.z[np.linspace(lo, hi, 4).astype(int)]
            kind = "top" if min(p) < 2 else "mid" if max(p) <= 200 else "deep"
            if previous is None or kind != previous or t - groups[-1][-1][0] > 120:
                groups.append([])
            groups[-1].append((t, listed, a, kind))
            previous = kind
    for neg in (True, False):
        print(
            "minimum",
            "[-9,0)" if neg else "[0,.5)",
            bins[neg, True],
            "/",
            sum(bins[neg, k] for k in (True, False)),
        )
    for category in ("top", "mid", "deep"):
        using = [g for g in groups if g[0][3] == category]
        empty = [g for g in using if not any(v[1] for v in g)]
        rows = [v for g in using for v in g]

        def bracket(a, start, end):
            return any(1 <= start - z.t <= 60 for z in data[a]) and any(
                1 <= z.t - end <= 60 for z in data[a]
            )

        inside = [v for v in rows if bracket(v[2], v[0], v[0])]
        outside = [v for g in using if bracket(g[0][2], g[0][0], g[-1][0]) for v in g]

        def counts(group):
            return f"{sum(r[1] for r in group)}/{len(group)}"

        print(
            category,
            "bouts / empty / calls in empty / listed / call brackets / bout brackets",
            len(using),
            len(empty),
            sum(map(len, empty)),
            counts(rows),
            counts(inside),
            counts(outside),
        )
        if category == "top":
            print(
                "Call brackets per tag",
                [
                    (a, counts([x for x in inside if x[2] == a]))
                    for a in sorted({x[2] for x in inside})
                ],
            )
            verify(
                (len(using), len(empty), counts(rows), counts(inside), counts(outside))
                == (13, 6, "23/159", "17/20", "1/1"),
                "changed coverage",
            )


def movement(d, data):
    """Hold the other-role starts fixed when changing the comparison moments in #1487."""
    scores = defaultdict(list)
    for tag, calls in data.items():
        z = d[tag].z
        n = len(z) - 1
        # Match #1487 at the window level. A gap elsewhere on the tag need not
        # discard a complete eight-second comparison.
        m = loadmat(d[tag].path, variable_names=["Aw", "pitch", "head"])
        ix = np.rint(np.arange(5 * n + 1) * d[tag].fs / 5).astype(int)
        accel = np.isfinite(m["Aw"][ix]).all(1)
        angle = np.isfinite(m["pitch"].ravel()[ix[::5]]) & np.isfinite(m["head"].ravel()[ix[::5]])
        ok = angle[:-1] & angle[1:] & accel[5::5] & accel[:-1].reshape(n, 5).all(1)
        bad = np.r_[0, np.cumsum(~ok)]

        def valid(t):
            return (t >= 9) & (bad[t - 1] == bad[t - 9])

        ends = np.sort([c.t + c.dur for c in calls])
        t = np.arange(n)
        last = np.searchsorted(ends, t, side="right") - 1
        age = np.where(last < 0, np.nan, t - ends[last])
        quiet = t[age >= 10]
        submerged = np.minimum.reduce([z[np.maximum(0, t - k)] for k in range(11)]) >= 2
        # The mean of eight absolute steps from second t-9 to t-1.
        change = np.r_[np.zeros(9), np.convolve(abs(np.diff(z)), np.ones(8) / 8, mode="valid")][:n]

        def rank(i, controls):
            test = change[controls]
            return 50 * (np.mean(test < change[i]) + np.mean(test <= change[i]) - 1)

        for c in calls:
            i = floor(c.t)
            if c.own or not 20 < c.t < n - 20 or not (age[i] >= 10):
                continue
            q = quiet[(abs(quiet - i) <= 300) & (abs(quiet - i) > 15)]
            q = q[(abs(z[q] - z[i]) <= 100) & (age[q] * 2 >= age[i]) & (age[q] <= 2 * age[i])]
            q = q[valid(q)]
            if len(q) < 30 or not valid(i):
                continue
            score = rank(i, q)
            scores["original"].append(score)
            clean = q[submerged[q]]
            if submerged[i] and len(clean) >= 15:
                scores["same starts, original controls"].append(score)
                scores["same starts, filtered controls"].append(rank(i, clean))
    for k, v in scores.items():
        print(k, len(v), round(float(mean(v)), 4))
    verify(
        [(len(v), round(float(mean(v)), 2)) for v in scores.values()]
        == [(125, 17.61), (86, 8.74), (86, -2.33)],
        "movement ranks",
    )


def paired_minutes(path, d, data, offset):
    """Optional #2 transfer to its original depth-matched seconds, without altering any labels."""
    windows = list(rows(path, SIDES))
    for side in ("down", "up"):
        side_rows = [v for v in windows if v["side"] == side]
        verify(len(side_rows) == 81, "paired dives")
        hits = Counter()
        for v in side_rows:
            a = "sw" + v["tag"]
            start = float(v["start_s"]) + 5
            seconds = [start + int(k) for k in v["keep"].split()]
            verify(len(seconds) == int(v["matched_s"]), "matched duration")
            label = int(v["positive"])
            hits["positive"] += label
            hits["seconds"] += len(seconds)
            covered = []
            marks = []
            other_starts = []
            for s in seconds:
                verify(d[a].worn(s, s + 1), "attachment window")
                hits["surface"] += int(min(d[a].pressure(s, s + 1 - 1e-6)) < 2)
            for (left, b), (lag, _) in offset.items():
                if a != left:
                    continue
                eligible = [s for s in seconds if d[b].worn(s - lag, s + 1 - lag)]
                if not eligible:
                    continue
                covered.extend(eligible)
                for q in data[b]:
                    if not d[b].worn(q.t, q.t + q.dur):
                        continue
                    other_starts.append(q.t + lag)
                    if q.n >= 5 and min(q.gaps[:4]) > 0:
                        fifth = q.t + lag + sum(q.gaps[:4])
                        if any(s <= fifth < s + 1 for s in eligible):
                            marks.append(fifth)
            if covered:
                hits["covered", label] += 1
                hits["eligible_s", label] += len(set(covered))
                hits["fifth", label] += int(bool(marks))
                lower, upper = min(covered), max(covered) + 1
                near = any(1 <= lower - u <= 300 or 1 <= u - upper <= 300 for u in other_starts)
                hits["near", label] += int(near)
        verify(
            (hits["positive"], hits["seconds"], hits["surface"])
            == (21 if side == "down" else 11, 3462, 0),
            "matched comparison",
        )
        if side == "up":
            verify(
                (hits["covered", 0], hits["eligible_s", 0], hits["fifth", 0], hits["near", 0])
                == (24, 1005, 0, 1),
                "other-recorder check",
            )
        print(
            side,
            hits["positive"],
            "/",
            len(side_rows),
            "seconds",
            hits["seconds"],
            "shallow",
            hits["surface"],
        )
        for label in (0, 1):
            print(
                "  marked / paired / paired seconds / other fifth / adjacent support",
                label,
                *(hits[k, label] for k in ("covered", "eligible_s", "fifth", "near")),
            )


def main(root, sides=None):
    d, data, clocks = inputs(root)
    offset = dict(offsets(data))
    pressure_screen(root, d, data, clocks, offset)
    context(d, data, offset)
    movement(d, data)
    if sides:
        paired_minutes(sides, d, data, offset)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
