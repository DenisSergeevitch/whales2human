"""Timing forecasts on annotated voices. Periods in microseconds, features in seconds."""

import math
import runpy
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import accumulate, product
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
api = runpy.run_path(str(here.parent / "duet" / "duet.py"))

S = 1000000
STEP = 250000
END = 33 * STEP
T = np.arange(32) * STEP + 1.5 * STEP


@dataclass(frozen=True)
class Cue:
    key: tuple
    roles: tuple
    history: tuple
    a: int
    b: int
    pa: int
    pb: int
    x: tuple

    @property
    def p(self):
        return (self.pa + self.pb) / 2

    @property
    def phase(self):
        double = self.pa + self.pb
        return ((4 * self.a + double) % (2 * double) - double) / (2 * double)

    @property
    def day(self):
        return self.key[0][:6]

    @property
    def block(self):
        return self.key[0], self.roles


def opening(v, cut):
    if v.g and 20000 <= v.g[0] <= 600000 and v.t + v.g[0] <= cut:
        return math.log(v.g[0] / S), 0
    return math.log(0.2), 1


def issue(seq, k):
    now = seq[k]
    t = now.t
    past = seq[:k]
    counts = Counter(v.t for v in seq if v.t <= t)
    if counts[t] != 1:
        return "tie"
    other = next((v for v in reversed(past) if v.who != now.who), None)
    if other is None:
        return "history"
    roles = now.who, other.who
    left, right = ([v for v in past if v.who == r] for r in roles)
    if min(len(left), len(right)) < 2:
        return "history"
    h = left[-2:] + right[-2:]
    if any(counts[v.t] != 1 for v in h):
        return "tie"
    a, b = t - left[-1].t, t - right[-1].t
    if max(a, b) > 8 * S:
        return "age"
    pa, pb = left[-1].t - left[-2].t, right[-1].t - right[-2].t
    if min(pa, pb) < 1500000 or max(pa, pb) > 7500000:
        return "period"
    if any(v.who in roles and v.t <= t + STEP for v in seq[k + 1 :]):
        return "restart"
    if any(api["active"](v, t, t + STEP) for v in left):
        return "active"
    x = (
        b / S,
        pb / S,
        *opening(other, t + STEP),
        int(other.who == 1),
        sum(v.t >= t - 10 * S for v in right),
        pa / S,
        *opening(left[-1], t + STEP),
        int(now.who == 1),
        sum(v.t >= t - 10 * S for v in past),
    )
    return Cue((now.rec, now.i, other.i), roles, tuple(v.i for v in h), a, b, pa, pb, x)


@dataclass(frozen=True)
class Row:
    c: Cue
    line: int | None
    wait: int | None
    y: float | None
    clean: bool
    no_a: bool

    @property
    def bin(self):
        return (self.wait - STEP - 1) // STEP

    @property
    def tail(self):
        period = self.c.pa + self.c.pb
        left = period - (2 * (self.c.a + STEP)) % period
        return (left - 1) // (2 * STEP) + 3 if left <= 8 * S else None

    @property
    def paused(self):
        return self.tail is not None and (self.wait is None or self.bin >= self.tail)


def distinct(v, u):
    if len(v.g) == len(u.g) and all(
        abs(x - y) < 2000 for x, y in zip(v.g, u.g, strict=True)
    ):
        return False
    return all(
        abs(x - y) > 2000
        for x in accumulate(v.g, initial=v.t)
        for y in accumulate(u.g, initial=u.t)
    )


def build(clips, delta=0, space=False):
    rows = []
    counts = Counter()
    for clip in clips:
        seq = sorted(
            (replace(v, t=v.t + delta) if v.who == 1 else v for v in clip),
            key=lambda v: (v.t, v.i),
        )
        block = -math.inf
        for k, v in enumerate(seq):
            c = issue(seq, k)
            if isinstance(c, str):
                counts[c] += 1
                continue
            if space and v.t <= block:
                counts["reserved"] += 1
                continue
            counts["issued"] += 1
            block = v.t + END
            future = [f for f in seq[k + 1 :] if v.t + STEP < f.t <= block]
            u = next((f for f in future if f.who == c.roles[1]), None)
            val = opening(u, math.inf) if u else (0, 1)
            row = Row(
                c,
                u.i if u else None,
                u.t - v.t if u else None,
                None if val[1] else val[0],
                bool(u and distinct(v, u)),
                False,
            )
            quiet = row.tail is not None and not any(
                f.who == v.who and f.t <= v.t + (row.tail + 1) * STEP for f in future
            )
            rows.append(replace(row, no_a=quiet))
    return rows, counts


def scale(x):
    return np.where(np.ptp(x, axis=0) == 0, 1.0, x.std(axis=0))


def neighbors(train, tests, width):
    x = np.array([r.c.x[:width] for r in train])
    y = np.array([r.bin for r in train])
    sd = scale(x)
    out = []
    weights = np.exp(-0.5 * np.subtract.outer(np.arange(32), np.arange(32)) ** 2)
    weights /= weights.sum(axis=1, keepdims=True)
    for r in tests:
        dist = np.sum(((x - r.c.x[:width]) / sd) ** 2, axis=1)
        near = np.argsort(dist, kind="stable")[:40]
        density = 0.1 + weights[y[near]].sum(axis=0)
        out.append(density / density.sum())
    return np.array(out)


def tilt(f, phase):
    z = f * np.exp2(0.5 * np.cos(2 * np.pi * phase))
    return z / z.sum(axis=-1, keepdims=True)


NAMES = ["own", "plain", "context", "old", "reset", "anti", "reflected", "sharedB"]


def predict(train, tests):
    a, b, p, pb = (
        np.array([getattr(r.c, key) for r in tests])[:, None]
        for key in ["a", "b", "p", "pb"]
    )
    own = (T + b) / pb
    old = (T + a) / p
    first = tilt(neighbors(train, tests, 6), own)
    plain = neighbors(train, tests, 11)
    ctx = tilt(plain, own)
    return np.stack(
        [
            first,
            plain,
            ctx,
            tilt(ctx, old),
            tilt(ctx, T / p),
            tilt(ctx, old + 0.5),
            tilt(ctx, (T + 2 * a) / p),
            tilt(ctx, (T + b) / p),
        ],
        axis=1,
    )


def features(r):
    h = r.c
    ang = 2 * math.pi * h.b / h.p
    offset = 2 * math.pi * h.phase
    return (
        *h.x,
        h.a / S,
        math.sin(ang),
        math.cos(ang),
        math.sin(offset),
        math.cos(offset),
        h.a / h.p,
    )


def ridge(train):
    x = np.array([features(t) for t in train])
    y = np.array([t.y for t in train])
    mu, sd = x.mean(axis=0), scale(x)
    data = (x - mu) / sd
    coefs = np.zeros((17, 3))
    for i, cols in enumerate([list(range(14)), list(range(16)), [*range(14), 16]]):
        z = data[:, cols]
        coefs[cols, i] = (
            np.linalg.solve(z.T @ z + 10 * np.eye(len(cols)), z.T @ (y - y.mean()))
            / sd[cols]
        )
    return coefs, y.mean() - mu @ coefs


def opening_model(train, tests):
    slopes, intercept = ridge(train)
    return np.array([features(t) for t in tests]) @ slopes + intercept


@dataclass
class Fit:
    r: Row
    p: np.ndarray
    pred: np.ndarray
    coef: np.ndarray

    @property
    def day(self):
        return self.r.c.day


def evaluate(train, tests):
    if not tests:
        return []
    learned = [t for t in train if t.y is not None]
    p = predict(train, tests)
    preds = opening_model(learned, tests)
    coef = ridge(learned)[0][14:16, 1]
    return [Fit(r, h, x, coef) for r, h, x in zip(tests, p, preds, strict=True)]


def distribution(f, tail):
    p = f.p.copy()
    if tail:
        if not f.r.paused:
            raise ValueError("call before pause cutoff")
        p[:, : f.r.tail] = 0
        p /= p.sum(axis=1, keepdims=True)
    return p


def logscore(f, tail=False):
    return np.log2(distribution(f, tail)[:, f.r.bin])


def days(v):
    return sorted({f.day for f in v})


def dated(v, arr):
    return np.array(
        [
            np.mean([a for f, a in zip(v, arr, strict=True) if f.day == d], axis=0)
            for d in days(v)
        ]
    )


def daymean(v, arr):
    return dated(v, arr).mean(axis=0)


def flips(arr):
    masks = np.array(list(product((-1, 1), repeat=len(arr))))
    return np.mean(abs(masks @ arr) >= abs(sum(arr)) - 1e-11)


def rotate(v, n=1999, mark=False):
    # Keep the receiving row's density, P and other features fixed.
    rng = np.random.default_rng(1604)
    groups = defaultdict(list)
    counts = Counter(f.day for f in v)
    for f in v:
        groups[f.r.c.block].append(f)
    draws = np.zeros(n)
    movable = 0
    real = avg = 0.0
    for block in groups.values():
        frac = np.array([f.r.c.phase for f in block])
        m = len(block)
        if np.ptp(frac) > 0:
            movable += m
        matrix = np.empty((m, m))
        for j, f in enumerate(block):
            if mark:
                feat = np.column_stack(
                    [np.sin(2 * np.pi * frac), np.cos(2 * np.pi * frac)]
                )
                shifted = f.pred[1] + (feat - feat[j]) @ f.coef
                matrix[j] = -((shifted - f.r.y) ** 2)
            else:
                h = tilt(f.p[2], T / f.r.c.p + frac[:, None])
                matrix[j] = np.log2(h[:, f.r.bin])
        ii = np.arange(m)
        offsets = matrix[ii, (ii[None, :] + ii[:, None]) % m].sum(1) / (
            len(counts) * counts[block[0].day]
        )
        draws += rng.choice(offsets, n)
        real += offsets[0]
        avg += offsets.mean()
    truth = daymean(
        v,
        np.array([-((f.pred[1] - f.r.y) ** 2) if mark else logscore(f)[3] for f in v]),
    )
    if not np.isclose(truth, real, atol=1e-10, rtol=0):
        raise ValueError("rotation identity")
    return movable, (1 + sum(draws >= real - 1e-10)) / (1 + n), real - avg


def displaced(c):
    return abs(c.phase) >= 1 / 6


def fmt(arr):
    return " ".join(f"{v:.6f}" for v in arr)


def report(label, v, tail=False, details=False):
    if not v:
        print(label, "empty")
        return
    arr = np.stack([logscore(f, tail) for f in v])
    daily = dated(v, arr)
    gains = np.stack(
        [daily[:, i] - daily[:, j] for i, j in [(3, 2), (3, 4), (4, 2), (4, 6)]], axis=1
    )
    print(
        label,
        len(v),
        len(daily),
        fmt(gains.mean(0)),
        "wins",
        *(gains > 1e-12).sum(axis=0),
    )
    if not details:
        return
    print(" loss", fmt(-daily.mean(0)), "pooled", fmt(-arr.mean(0)))
    absolute = [
        abs(
            T[(np.cumsum(distribution(f, tail), axis=1) >= 0.5).argmax(axis=1)]
            - f.r.wait
        )
        / 1000
        for f in v
    ]
    print(" mae-ms", fmt(daymean(v, absolute)))
    if len(daily) > 1:
        print(
            " omit-min",
            fmt(((gains.sum(0) - gains) / (len(daily) - 1)).min(0)),
            "tails",
            fmt([flips(x) for x in gains.T]),
        )
    for day, z in zip(days(v), gains, strict=True):
        print(" day", day, sum(f.day == day for f in v), fmt(z))
    for i in [np.argmin(arr[:, 3] - arr[:, 2]), np.argmax(arr[:, 3] - arr[:, 2])]:
        f = v[i]
        print(
            " example",
            *f.r.c.key,
            f.r.line,
            fmt([f.r.c.p / S, f.r.c.phase, f.r.wait / S, arr[i, 3] - arr[i, 2]]),
        )


def mark_report(v, details=False):
    if not v:
        print("opening empty")
        return
    errors = np.stack([(f.pred - f.r.y) ** 2 for f in v])
    daily = dated(v, errors)
    means = daily.mean(0)
    print(
        "opening",
        len(v),
        len(daily),
        fmt(means),
        "reduction%",
        fmt([100 * (1 - means[1] / means[0])]),
    )
    if not details:
        return
    print(" opening pooled", fmt(errors.mean(0)))
    print(" opening movable,tail,saving", fmt(rotate(v, mark=True)))
    if len(daily) > 1:
        diff = daily[:, 0] - daily[:, 1]
        print(
            " opening omit-min,tail",
            fmt([(sum(diff) - max(diff)) / (len(diff) - 1), flips(diff)]),
        )
    for day, z in zip(days(v), daily, strict=True):
        print(" opening-date", day, sum(f.day == day for f in v), fmt(z))


def complete(rows):
    return [r for r in rows if r.wait is not None]


def score(rows, train, dev):
    if dev:
        return [
            f
            for day in sorted({r.c.day for r in rows})
            for f in evaluate(
                [t for t in train if t.c.day != day],
                [r for r in complete(rows) if r.c.day == day],
            )
        ]
    return evaluate(train, complete(rows))


def panel(name, clips, train):
    dev = name == "fit"
    rows, counts = build(clips)
    v = score(rows, train, dev)
    print(
        "---",
        name,
        len(clips),
        sum(map(len, clips)),
        sum(len(c.g) + 1 for g in clips for c in g),
        dict(sorted(counts.items())),
    )
    for lab, subset in [
        ("all", rows),
        ("early", [r for r in rows if r.c.phase <= -1 / 6]),
        ("late", [r for r in rows if r.c.phase >= 1 / 6]),
        ("near", [r for r in rows if not displaced(r.c)]),
        ("tick", [r for r in rows if r.tail is not None]),
        ("pause", [r for r in rows if r.paused]),
        ("quiet", [r for r in rows if r.paused and r.no_a]),
    ]:
        print(
            " coverage",
            lab,
            len(subset),
            len(complete(subset)),
            sum(r.y is not None for r in subset),
        )
    report("all", v, details=True)
    if v:
        print(" movable,tail,saving", fmt(rotate(v)))
    report("off", [f for f in v if displaced(f.r.c)], details=True)
    for label, pred in [
        ("early", lambda c: c.phase <= -1 / 6),
        ("late", lambda c: c.phase >= 1 / 6),
        ("near", lambda c: not displaced(c)),
    ]:
        report(label, [f for f in v if pred(f.r.c)])
    report("pause", [f for f in v if f.r.paused], True, True)
    report("quiet", [f for f in v if f.r.paused and f.r.no_a], True)
    mark_report([f for f in v if f.r.y is not None], True)
    bykey = {f.r.c.key: f.r.line for f in v}
    for lab, opts in [
        ("minus", {"delta": -20000}),
        ("plus", {"delta": 20000}),
        ("spaced", {"space": True}),
        ("distinct", {}),
        ("role1", {}),
    ]:
        subset = score(build(clips, **opts)[0], train, dev) if opts else v
        if lab == "distinct":
            subset = [f for f in subset if f.r.clean]
        if lab == "role1":
            subset = [f for f in subset if f.r.c.roles[1] == 1]
        print(
            "control",
            lab,
            "same targets",
            sum(bykey.get(f.r.c.key) == f.r.line for f in subset),
        )
        report(lab, subset)
        report(" off", [f for f in subset if displaced(f.r.c)])
        report(" pause", [f for f in subset if f.r.paused], True)
        mark_report([f for f in subset if f.r.y is not None])


def run(root):
    panels = api["data"](root)
    train = complete(build(panels["fit"])[0])
    print("order", *NAMES)
    print(
        "n dates bits: old-context old-reset reset-context reset-reflected; coverage: issued both opening"
    )
    for name, clips in panels.items():
        panel(name, clips, train)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
