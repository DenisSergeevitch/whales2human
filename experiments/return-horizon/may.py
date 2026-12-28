"""Rebuild the held-out S04 recording after changing the annotation stream.

Only earlier S19A fits are reused. Entries on each path are the feature vector,
time to the first W, time to last mark and time to end of recording, all from issue.
"""

import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import prod

import numpy as np

from forecast import CAP, MODELS, B, changes, train
from roster import MAY, Call, T, examples, windows

FS = 60000
UNIT = B**2
TARGET = UNIT // 200
POOL = "833593add40193749bd833e2e81b1515386f3ec0962c323a46a73239499f8093"


def solve_pair(k, n, k_other, m):
    """Exact feasibility of two gains reaching 1/200 under a common mixture."""
    if min(n.min(), m.min()) < 1:
        raise ValueError("no covered cases")
    x = k - TARGET * n
    y = k_other - TARGET * m
    both = np.flatnonzero((x >= 0) & (y >= 0))
    if len(both):
        return "single", int(both[0]), int(both[0]), F(1)
    # When only one side passes, there is exactly one crossing in weight.
    # Cross multiply as Python integers, not int64.
    lo, hi = F(), F(1)
    lowrow = highrow = None
    for i in np.flatnonzero((x >= 0) | (y >= 0)):
        a, b = int(x[i]) * int(m[i]), int(y[i]) * int(n[i])
        t = F(b, b - a)
        if b >= 0 and (lowrow is None or t > lo):
            lo, lowrow = t, int(i)
        if a >= 0 and (highrow is None or t < hi):
            hi, highrow = t, int(i)
    if lo < hi:
        return "blocked", lowrow, highrow, (lo + hi) / 2
    i, j = highrow, lowrow
    a, b = F(int(x[i]), int(n[i])), F(int(y[i]), int(m[i]))
    c, d = F(int(x[j]), int(n[j])), F(int(y[j]), int(m[j]))
    return "mixture", i, j, (d - c) / (a - b + d - c)


def proof(k, n, k_other, m, reply):
    answer, i, j, w = reply
    assert 0 <= w <= 1
    if answer == "blocked":
        a = w.numerator
        b = w.denominator - a
        # Test the complete integer separation, including ignored negative rows.
        for s, t, u, v in zip(map(int, k), map(int, n), map(int, k_other), map(int, m)):
            if a * (s - TARGET * t) * v + b * (u - TARGET * v) * t >= 0:
                raise AssertionError("bad separator")
        return None, None
    g, h = [
        w * F(int(a[i]), int(b[i]) * UNIT) + (1 - w) * F(int(a[j]), int(b[j]) * UNIT)
        for a, b in ((k, n), (k_other, m))
    ]
    assert min(g, h) >= F(1, 200)
    return g, h


def options(rec, day, seq, candidates, audio, *, offsets=False):
    variants = []
    for codes in product(range(7 if offsets else 3), repeat=len(candidates)):
        rows = seq[:]
        flag = False
        for index, (z, clicks) in enumerate(zip(codes, candidates)):
            if z:
                if z > 2:
                    shift = -T // 50 if z <= 4 else T // 50
                    clicks = tuple(t + shift for t in clicks)
                    z = 1 if z % 2 else 2
                if clicks[0] < 0:
                    raise ValueError("translated onset before recording")
                gaps = tuple(b - a for a, b in zip(clicks, clicks[1:]))
                if z == 1:
                    flag |= any(
                        c.voice == 1
                        and (
                            abs(c.t - clicks[0]) <= T
                            or max(c.t, clicks[0]) < min(c.clicks[-1], clicks[-1])
                        )
                        for c in rows
                    )
                rows.append(Call(4_000_000 + index, rec, z, clicks[0], gaps, clicks))
        assert max(r.clicks[-1] for r in rows) < audio
        data = {day: rows}
        ws = windows(data, [day], latest_only=MAY)
        cases, _ = examples(data, ws, [day])
        by = {a.opener: a for a in ws[day]}
        result = []
        for case in cases:
            w = by[case.opener]
            t = w.ready + T // 5
            first = min((a.t - t for a in rows if a.voice == 1 and a.t > t), default=CAP + T)
            result.append((case.x, first, w.end - t, audio - t))
        variants.append((sum(v != 0 for v in codes), flag, result))
    return variants


def choice_ratio(parts):
    """parts is a list of (numerator matrix, count matrix), one per clip."""
    if not parts:
        raise ValueError("empty choices")
    width = parts[0][0].shape[1]
    j = np.arange(width)
    size = sum(int(n.max()) for _, n in parts)
    if size * 5 * UNIT >= 2**63:
        raise OverflowError("switch the aggregate to Python integers")
    if min(sum(n.min(axis=0) for _, n in parts)) <= 0:
        raise ValueError("empty denominator")
    u = sum(k[0] for k, _ in parts)
    v = sum(n[0] for _, n in parts)
    for _ in range(size + 1):
        a = np.zeros_like(u)
        b = np.zeros_like(v)
        for k, n in parts:
            bound = int(np.abs(k).max()) * int(v.max()) + int(n.max()) * int(np.abs(u).max())
            if bound < 2**63:
                r = np.argmax(k * v - n * u, axis=0)
            else:
                r = np.argmax(k.astype(object) * v - n.astype(object) * u, axis=0)
            a += k[r, j]
            b += n[r, j]
        residual = a.astype(object) * v - b.astype(object) * u
        if np.any(residual < 0):
            raise ArithmeticError("negative maximum residual")
        if np.all(residual == 0):
            return a, b
        u, v = a, b
    raise ArithmeticError("finite fractional search did not terminate")


def cells(paths, P, Q, first, last):
    """Avoid storing duplicate per-window arithmetic in many clip choices."""
    block = np.arange(first, last)
    val = np.zeros((len(paths), 2, 3, last - first), dtype=np.int64)
    memo = {}
    for z, path in enumerate(paths):
        for item in path:
            if item not in memo:
                i, t, u, v = item
                a = P[i, first:last].astype(np.int64)
                b = Q[i, first:last].astype(np.int64)
                gain = (a - b) * (a + b - 2 * B * (block >= t))
                d = (a - b) ** 2
                on = np.array([block < u, block < v])
                memo[item] = np.stack([gain * on, d * on, on.astype(np.int64)], axis=1)
            val[z] += memo[item]
    return val


def problems(data, pool):
    """Original clips, one flip at a time, and three distinct insertion families."""
    clips = defaultdict(list)
    dates = {}
    for day in MAY:
        for row in data[day]:
            clips[row.rec].append(row)
            dates[row.rec] = day
    if sha256(pool.read_bytes()).hexdigest() != POOL:
        raise ValueError("candidate pool changed")
    end = {}
    yes, all_candidates = defaultdict(list), defaultdict(list)
    with pool.open() as f:
        for r in csv.DictReader(f):
            rec = r["record"]
            if rec not in clips:
                continue
            if r["review"] == "meta":
                end[rec] = int(r["frames"]) * T // FS
                continue
            clicks = tuple((int(t) * T + FS // 2) // FS for t in r["samples"].split())
            assert 0 < clicks[0] < clicks[-1] < end[rec]
            all_candidates[rec].append(clicks)
            if r["review"] == "y":
                yes[rec].append(clicks)
    assert (
        len(end) == 17
        and sum(map(len, yes.values())) == 9
        and sum(map(len, all_candidates.values())) == 16
    )
    variants = defaultdict(dict)
    for rec, seq in clips.items():

        def local(rows, extra=(), move=False):
            return options(rec, dates[rec], rows, extra, end[rec], offsets=move)

        variants["base"][rec] = local(seq)
        variants["accepted"][rec] = local(seq, yes[rec])
        variants["shifted"][rec] = local(seq, yes[rec], True)
        variants["all"][rec] = local(seq, all_candidates[rec], True)
        alternate = []
        for i, r in enumerate(seq):
            # All May labels are 1 (wearer) or 2 (pooled other).
            new = replace(r, voice=3 - r.voice)
            altered = seq[:i] + [new] + seq[i + 1 :]
            conflict = any(
                v.voice == new.voice == 1
                and (abs(v.t - new.t) <= T or max(v.t, new.t) < min(v.clicks[-1], new.clicks[-1]))
                for v in altered
                if v.i != new.i
            )
            alternate.append((r.i % 100000 + 1, conflict, local(altered)[0][2]))
        variants["flip"][rec] = alternate
    return dates, variants


def matrix(variants, cal, p):
    """Include all new knots. At each earlier training change fit all test vectors once."""
    features = {}
    times = set(cal.points)
    for pack in variants.values():
        for sample in pack.values():
            for _, _, path in sample:
                for x, t, u, v in path:
                    features.setdefault(x, len(features))
                    for h in (t, u, v):
                        if 0 <= h <= CAP:
                            times.add(2 * h)
                            if h < CAP:
                                times.add(2 * h + 1)
    pts = sorted(times)
    for pack in variants.values():
        for rec, seq in pack.items():
            for i, (n, flag, path) in enumerate(seq):
                coded = tuple(
                    (
                        features[x],
                        bisect_left(pts, 2 * t),
                        bisect_right(pts, 2 * u),
                        bisect_right(pts, 2 * v),
                    )
                    for x, t, u, v in path
                )
                seq[i] = n, flag, coded
    X = np.array(list(features))
    prior = cal.panels < 2
    breaks = changes(cal, prior)

    def fitted(k, j):
        return np.rint(B * train(cal, k, prior, X, MODELS[j])).astype(np.int32)

    P, Q = [np.zeros((len(X), len(pts)), dtype=np.int32) for _ in range(2)]
    ix = [bisect_left(pts, t) for t in cal.points]
    walls = ix + [len(pts)]
    for b, f in zip(breaks, breaks[1:]):
        for model, arr in ((3, P), (4, Q)):
            arr[:, walls[b] : walls[f]] = fitted(b, model)[:, None]
    orig = [features[tuple(row)] for row in cal.x[~prior]]
    for j, array in enumerate((P, Q), 3):
        assert np.array_equal(array[np.ix_(orig, ix)], p[j, ~prior])
    k = bisect_right(cal.points, 6 * T) - 1
    activity = np.array([fitted(k, j) for j in (0, 1)]).astype(np.int64)
    assert np.array_equal(activity[:, orig], p[:2, ~prior, k])
    return pts, P, Q, activity


def extrema(terms):
    """Maximize both premise coefficients of the two-date bound plus raw gain."""
    result = []
    for a, b in ((1, 0), (0, 1), (4, 1)):
        by_clip = [(a * x[:, 0] + b * x[:, 1], x[:, 2]) for x in terms]
        result.append(choice_ratio(by_clip))
    return np.array(result)


def insertion_bounds(pack, dates, P, Q):
    # The maximum D and maximum 4G+D are allowed different attaining repairs.
    # Each day can also change the repair at every horizon in this relaxation.
    bounds = []
    sizes = []
    for seq in pack.values():
        sizes.append((len(seq), sum(not bad for _, bad, _ in seq)))
    unique = {r: list(dict.fromkeys(path for _, _, path in seq)) for r, seq in pack.items()}
    for start in range(0, P.shape[1], 192):
        stop = min(start + 192, P.shape[1])
        by = []
        for day in MAY:
            tab = [
                cells(paths, P, Q, start, stop) for r, paths in unique.items() if dates[r] == day
            ]
            by.append([extrema([a[:, j] for a in tab]) for j in range(2)])
        bounds.append(np.array(by))
    z = np.concatenate(bounds, axis=-1)
    result = {"combinations": prod(n for n, b in sizes), "no_collision": prod(b for n, b in sizes)}
    for idx, name in enumerate(("listed", "file")):
        gains = []
        caps = []
        for k in range(P.shape[1]):
            g, d, h = [
                sum(F(int(t), int(n) * UNIT) for t, n in z[:, idx, j, :, k]) for j in range(3)
            ]
            assert 4 * g <= h <= 4 * g + d
            gains.append(g / 2)
            caps.append(max(d, h) / 8)
        result[name] = dict(unscaled=str(max(gains)), upper=str(max(caps)))
    return result, z


def complete(path, P, Q):
    return cells([path], P, Q, 0, P.shape[1])[0, 0, [0, 2]]


def changes_in_may(variants, dates, pts, P, Q):
    """Directly recompute the feasible interval for the day weight after each edit."""
    base = {r: complete(s[0][2], P, Q) for r, s in variants["base"].items()}
    totals = np.array([sum(v for r, v in base.items() if dates[r] == d) for d in MAY])
    counts = Counter()
    witnesses = []
    for r in base:
        i = MAY.index(dates[r])
        for line, _, path in [(0, False, ())] + variants["flip"][r]:
            a = totals.copy()
            a[i] += complete(path, P, Q) - base[r]
            args = (*a[0], *a[1])
            decision = solve_pair(*args)
            scores = proof(*args, decision)
            status, x, y, w = decision
            change = "role" if line else "clip"
            counts[change + "_" + status] += 1
            if status != "blocked":
                if line:
                    raise ArithmeticError("unexpected successful role change")
                mix = [(pts[u], mass) for u, mass in ((x, w), (y, 1 - w))]
                orig = [
                    sum(
                        mass * F(int(v[0, t]), int(v[1, t]) * UNIT)
                        for t, mass in ((x, w), (y, 1 - w))
                    )
                    for v in totals
                ]
                witnesses.append(
                    dict(
                        drop=r,
                        retained=[int(a[i, 1, u]) for u in (x, y)],
                        seconds=[t / (2 * T) for t, _ in mix],
                        weight=str(w),
                        gains=list(map(float, scores)),
                        with_clip=list(map(float, orig)),
                    )
                )
    return dict(counts=dict(counts), examples=witnesses)


def three_seconds(variants, dates, pts, activity, temp):
    """Enumerate attainable counts per date, storing both extrema per count."""
    t = bisect_right(pts, 6 * T) - 1

    def contribution(path, proxy):
        k = n = 0
        for i, f, u, v in path:
            if (u if proxy == 0 else v) > t:
                a, b = map(int, activity[:, i])
                k += (a - b) * (a + b - 2 * B * int(f <= t))
                n += 1
        return k, n

    summary = {}
    triage = []
    for day in MAY:
        names = sorted(r for r in dates if dates[r] == day)
        for idx, scope in enumerate(("listed", "file")):
            base = {r: contribution(variants["base"][r][0][2], idx) for r in names}
            old = sum(k for k, n in base.values())
            size = sum(n for k, n in base.values())
            edits = []
            for r in names:
                for row, bad, path in variants["flip"][r]:
                    g, n = contribution(path, idx)
                    k = old - base[r][0] + g
                    count = size - base[r][1] + n
                    gain = F(k, count * UNIT)
                    if idx == 0:
                        triage.append((r, row, int(bad), int(gain < F(1, 200))))
                    edits.append((bad, gain))
            result = {
                "original": float(F(old, size * UNIT)),
                "min_delete": float(min(F(old - k, (size - n) * UNIT) for k, n in base.values())),
                "flips": len(edits),
                "below": sum(s < F(1, 200) for _, s in edits),
                "below_no_collision": sum(s < F(1, 200) and not bad for bad, s in edits),
                "min_flip": float(min(s for _, s in edits)),
            }
            for label in ("accepted", "shifted", "all"):
                dp = {0: (0, 0)}
                for r in names:
                    options = {contribution(path, idx) for _, _, path in variants[label][r]}
                    after = {}
                    for m, (lo, hi) in dp.items():
                        for k, n in options:
                            x, y = after.get(m + n, (lo + k, hi + k))
                            after[m + n] = (min(x, lo + k), max(y, hi + k))
                    dp = after
                result[label] = [
                    str(min(F(lo, n * UNIT) for n, (lo, hi) in dp.items())),
                    str(max(F(hi, n * UNIT) for n, (lo, hi) in dp.items())),
                ]
            summary[day + "_" + scope] = result
    with (temp / "priority-private.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["clip", "sheet_row", "new_W_conflict", "crosses_below"])
        writer.writerows(triage)
    return summary


def audit(data, cal, p, temp):
    dates, variants = problems(data, temp / "candidates-private.csv")
    pts, P, Q, activity = matrix(variants, cal, p)
    record = {
        "edits": changes_in_may(variants, dates, pts, P, Q),
        "activity": three_seconds(variants, dates, pts, activity, temp),
    }
    for name in ("accepted", "shifted", "all"):
        record[name], _ = insertion_bounds(variants[name], dates, P, Q)
    return record
