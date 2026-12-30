"""Exploratory paired ascent order. Run from repository root with a local input folder."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

S = 1_000_000
TICK = S // 10
PAIRS = {
    "sw14_106": ("ab", 12898),
    "sw14_114": ("ab", 4286),
    "sw14_119": ("ab", 1870.17),
    "sw15_061": ("bc", 3833.84),
    "sw15_078": ("ab", 1224.22),
    "sw15_090": ("ab", 1449.72),
    "sw15_100": ("ab", 2751),
}
TAGS = [p + s for p, (letters, _) in PAIRS.items() for s in letters]
LABELS = Path("experiments/behaviour-labels")


def verify(path, digest, lf=False):
    if lf:
        actual = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    else:
        with path.open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != actual:
        raise ValueError(path)


def inputs(folder):
    source = folder / "clall.txt"
    verify(source, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    bounds = LABELS / "deployments.csv"
    verify(bounds, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    manifest = LABELS / "inputs.sha256"
    verify(manifest, "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f", True)
    pins = {n: h for h, n in map(str.split, manifest.read_text().splitlines())}
    faults = Path("experiments/pressure-faults/faults.csv")
    verify(faults, "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2", True)
    wear = {
        r["tag"]: ((int(r["on_whale_s"]) + 30) * S, (int(r["off_whale_s"]) - 30) * S)
        for r in csv.DictReader(bounds.read_text().splitlines())
    }
    tracks = {}
    raw = {tag.encode(): [] for tag in TAGS}
    with source.open("rb") as f:
        for line in f:
            row = line.split()
            if len(row) == 4 and row[2][1:-1] in raw:
                raw[row[2][1:-1]].append(round(float(row[1]) * S))
    for tag in TAGS:
        path = folder / "S06" / (tag + "prh10.mat")
        verify(path, pins[path.name])
        m = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        p = m["p"].astype(float)
        assert m["fs"] == 10 and p.ndim == 1
        lo, hi = wear[tag]
        p[: lo // TICK] = np.nan
        p[hi // TICK + 1 :] = np.nan
        for r in csv.DictReader(faults.read_text().splitlines()):
            if r["tag"] == tag:
                p[round(10 * float(r["start_s"])) : round(10 * float(r["end_s"])) + 1] = np.nan
        c = np.unique(np.array(raw[tag.encode()], dtype=np.int64))
        tracks[tag] = (c[(c >= lo) & (c <= hi)], p, lo, hi)
    return tracks


def regular(c):
    gaps = np.diff(c)
    ok = (gaps >= 300000) & (gaps <= 2 * S)
    return np.flatnonzero(np.lib.stride_tricks.sliding_window_view(ok, 7).all(axis=1)) + 7


def known(c, i):
    return i + 1 == len(c) or c[i + 1] > c[i] + 30 * S


def copies(a, b):
    if not len(a) or not len(b):
        return False
    diffs = np.subtract.outer(a, b)
    d = np.sort(diffs[np.abs(diffs) <= 3 * S])
    n = max(4, (min(len(a), len(b)) + 4) // 5)
    return len(d) >= n and np.any(d[n - 1 :] - d[: len(d) - n + 1] <= 4000)


def tick(t):
    return (t + TICK - 1) // TICK


def decision(hist, marks):
    if any(len(x) != 1200 or not np.isfinite(x).all() for x in hist):
        return "history"
    if copies(*marks):
        return "copy"
    d, prev = [np.median(np.array(hist)[:, i - 10 : i], axis=1) for i in (1200, 600)]
    if min(d) <= 10 or any(np.min(x[-300:]) <= 10 for x in hist):
        return "shallow"
    if min(prev - d) <= 5:
        return "rise"
    return tuple(d), tuple(60 * (d - 10) / (prev - d))


def audit(caller, partner, last):
    """Match only the eight cue marks. No knowledge of marks after the decision."""
    u = last + 30 * S
    a = caller[: caller.searchsorted(last, "right")][-8:]
    b = partner[partner.searchsorted(a[0] - 11 * S) : partner.searchsorted(u, "right")]
    delta = np.subtract.outer(a, b)
    near = np.sort(delta[np.abs(delta) <= 3 * S])
    peak = max(near.searchsorted(near + 4000, "right") - np.arange(len(near)), default=0)
    match = [np.any(np.abs(delta - d * S) <= 2000, axis=1) for d in (0, -5, 5, -10, 10)]
    suffix = next((i for i, hit in enumerate(match[0][::-1]) if not hit), 8)
    bx = partner[: partner.searchsorted(u + 10 * S, "right")]
    same = any(
        known(bx, i) and abs(bx[i] - last) <= 5 * S
        for i in range(
            max(7, bx.searchsorted(last - 5 * S)), bx.searchsorted(last + 5 * S, "right")
        )
        if all(300000 <= x <= 2 * S for x in np.diff(bx[i - 7 : i + 1]))
    )
    return [int(sum(x)) for x in match], suffix, peak, int(sum(b > last)), same


def challenge(a, b, tracks, offset, t, last_mark, category, delay):
    def depth(z, time):
        end = tick(time - offset[z])
        return np.median(tracks[z][1][end - 10 : end])

    short = []
    for z in (a, b):
        d = depth(z, t)
        rise = depth(z, t - 10 * S) - d
        short.append(10 * (d - 10) / rise if rise > 0 else float("inf"))
    pick = category[0] if short[0] == short[1] else ("A" if short[0] < short[1] else "B")
    print("short", a[-4:], *np.round(short, 3), pick + category[1])
    if delay == 10 and category == "AB":
        for z in (a, b):
            steps = [
                depth(z, last_mark + i * S) - depth(z, last_mark + (i + 10) * S)
                for i in range(-60, 40, 10)
            ]
            print("rises", z, *np.round(steps, 3))
        clicks = tracks[b][0]
        prior = clicks.searchsorted(last_mark - offset[b], "right")
        print("B age us", last_mark - offset[b] - clicks[prior - 1] if prior else None)
    return pick == category[1]


def issue_pair(tracks, prefix, shift, delay):
    letters, add = PAIRS[prefix]
    tags = [prefix + s for s in letters]
    offset = dict(zip(tags, [0, round((add + shift) * S)]))
    scheduled = []
    counts = Counter()
    for a, b in (tags, tags[::-1]):
        c, p, lo, hi = tracks[a]
        other, q, low, high = tracks[b]
        ca, cb = c + offset[a], other + offset[b]
        ix = regular(ca)
        counts["regular"] += len(ix)
        for i in ix:
            last_mark = int(ca[i])
            u = last_mark + 30 * S
            if u > hi + offset[a] or not known(ca, i):
                continue
            counts["break"] += 1
            t = u + delay * S
            if (
                last_mark - 60 * S < max(lo + offset[a], low + offset[b])
                or last_mark > high + offset[b]
            ):
                counts["clock"] += 1
                continue
            j, k = (tick(t - offset[z]) for z in (a, b))
            hist = [p[j - 1200 : j], q[k - 1200 : k]]
            marks = [
                x[x.searchsorted(last_mark - 60 * S) : x.searchsorted(last_mark, "right")]
                for x in (ca, cb)
            ]
            result = decision(hist, marks)
            if isinstance(result, str):
                counts[result] += 1
                continue
            counts["eligible"] += 1
            # Replay from prefixes and challenge cancellation on the exact boundary.
            cut = ca[: ca.searchsorted(u, "right")]
            assert regular(cut)[-1] == i and known(cut, i) and not known(np.append(cut, u), i)
            # A restart during the ten-second allowance cannot cancel the frozen gap.
            assert known(np.append(cut, u + 1), i)
            earlier = cb[: cb.searchsorted(last_mark, "right")]
            reduced = [x[(x >= last_mark - 60 * S) & (x <= last_mark)] for x in (cut, earlier)]
            assert decision([p[:j][-1200:], q[:k][-1200:]], reduced) == result
            scheduled.append((t, a, b, j, k, last_mark, result))
    last = -900 * S
    for t, a, b, j, k, last_mark, (depth, eta) in sorted(scheduled):
        if t - last < 900 * S:
            counts["repeat"] += 1
            continue
        last = t
        counts["kept"] += 1
        future, long_eta = [], []
        for z, idx, d in zip((a, b), (j, k), depth):
            x = tracks[z][1]
            old = np.median(x[idx - 1210 : idx - 1200])
            long_eta.append(round(120 * (d - 10) / (old - d), 2) if old > d else None)
            f = x[idx : idx + 9000]
            if len(f) < 9000 or not np.isfinite(f).all():
                future.append(None)
                continue
            hit = np.flatnonzero(np.lib.stride_tricks.sliding_window_view(f <= 10, 10).all(axis=1))
            future.append(
                ((idx + int(hit[0])) * TICK + offset[z] - t) / S if len(hit) else float("inf")
            )
        y = tracks[b][1]

        def depth_b(time, y=y, origin=offset[b]):
            end = tick(time - origin)
            return np.median(y[end - 10 : end])

        accel = (
            None
            if k < 1210 or not np.isfinite(depth_b(t - 120 * S))
            else depth_b(t - 60 * S) - depth_b(t) > depth_b(t - 120 * S) - depth_b(t - 60 * S)
        )
        pre = depth_b(last_mark - 60 * S) - depth_b(last_mark) > 5 if delay == 10 else None
        if None in future:
            category = "missing"
        elif min(future) == float("inf"):
            category = "neither"
        elif abs(future[0] - future[1]) <= 5 or eta[0] == eta[1]:
            category = "tie"
        else:
            category = ("A" if eta[0] < eta[1] else "B") + ("A" if future[0] < future[1] else "B")
            if delay == 10:
                counts["short_hit"] += challenge(
                    a, b, tracks, offset, t, last_mark, category, delay
                )
                if shift == 0:
                    hits, suffix, peak, later, same = audit(
                        tracks[a][0] + offset[a], tracks[b][0] + offset[b], last_mark
                    )
                    print(
                        "audit", a[-4:], round(t / S, 6), hits, suffix, peak, later, same, category
                    )
                    if suffix == 0 and not same:
                        counts["retained_" + category] += 1
        counts[category] += 1
        print(
            a[-4:],
            b[-1],
            round(t / S, 6),
            "depth",
            *np.round(depth, 2),
            "eta",
            *np.round(eta, 2),
            "long",
            *long_eta,
            "accel",
            accel,
            "pre",
            pre,
            "wait",
            *future,
            category,
        )
    return counts


def main():
    tracks = inputs(Path(sys.argv[1]))
    for tag, (c, p, low, high) in tracks.items():
        print(tag, len(c), low // S, high // S, len(p))
    comparisons = []
    for shift, delay in [(0, 10), (0, 130), (-5, 10), (5, 10)]:
        print("shift", shift, "delay", delay)
        scores = {}
        total = Counter()
        for prefix in PAIRS:
            r = issue_pair(tracks, prefix, shift, delay)
            print(prefix, dict(r))
            total.update(r)
            n = sum(r[x] for x in ["AA", "AB", "BA", "BB"])
            if n:
                scores[prefix] = (
                    (r["AA"] + r["BB"]) / n,
                    (r["AB"] + r["BB"]) / n,
                    (r["AA"] + r["BA"]) / n,
                )
        print("total", dict(total))
        comparisons.append(scores)
        if scores:
            print("by date", scores)
            print(
                "maximum gain in points by date", {k: 100 * (1 - v[0]) for k, v in scores.items()}
            )
            print("motion, B, A", *map(mean, zip(*scores.values())))
            if len(scores) > 1:
                print(
                    "omit",
                    {k: mean(v[1] - v[0] for d, v in scores.items() if d != k) for k in scores},
                )

    common = comparisons[0].keys() & comparisons[1].keys()
    if common:
        print(
            "common dates",
            sorted(common),
            "gains",
            *[mean(rows[k][1] - rows[k][0] for k in sorted(common)) for rows in comparisons[:2]],
        )


if __name__ == "__main__":
    main()
