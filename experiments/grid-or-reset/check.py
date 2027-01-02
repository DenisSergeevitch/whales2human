"""Reconstruct joins from labels; recompute probabilities, rotations and tangent bounds."""

import math
import runpy
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
from scipy.special import logsumexp, softmax

here = Path(__file__).parent
g = runpy.run_path(str(here / "grid.py"))
b = runpy.run_path(str(here / "bound.py"))
ind = runpy.run_path(str(here.parent / "duet" / "check.py"))
need = ind["ensure"]
U = 250000
T = np.arange(375000, 8250000, 250000)
L = math.log(2.0)


def close(x, y):
    np.testing.assert_allclose(x, y, rtol=0, atol=1e-9, equal_nan=False)


def tail_start(age, p):
    tick = -age
    while tick <= U:
        tick += p
    if tick <= 4250000:
        return math.ceil((tick - U) / U) + 2
    return None


def rebuild_p(train, tests):
    x = np.array([r.c.x for r in train])
    scales = np.std(x, axis=0)
    scales[np.min(x, axis=0) == np.max(x, axis=0)] = 1.0
    ix = np.arange(32)
    bumps = softmax(-0.5 * (ix[None, :] - ix[:, None]) ** 2, axis=1)
    bins = np.array([math.ceil(r.wait / U) - 2 for r in train])

    def hist(c, k):
        d = ((x[:, :k] - np.array(c.x[:k])) / scales[:k]) ** 2
        order = sorted(range(len(train)), key=d.sum(1).__getitem__)[:40]
        mass = np.bincount(bins[order], minlength=32) @ bumps + 0.1
        return np.log(mass)

    def add(phase):
        return (L / 2) * np.cos(math.tau * phase)

    scores = []
    for r in tests:
        h = r.c
        p = (h.pa + h.pb) * 0.5
        own = add((T + h.b) / h.pb)
        plain = hist(h, 11)
        ctx = plain + own
        old = add((T + h.a) / p)
        scores.append(
            [
                hist(h, 6) + own,
                plain,
                ctx,
                ctx + old,
                ctx + add(T / p),
                ctx - old,
                ctx + add((T + 2 * h.a) / p),
                ctx + add((T + h.b) / p),
            ]
        )
    return softmax(np.array(scores), axis=2)


def rebuild_opening(train, tests):
    def vector(r):
        h = r.c
        p = (h.pa + h.pb) * 0.5
        trig = [
            func(math.tau * t / p) for t in (h.b, h.a) for func in (math.sin, math.cos)
        ]
        return [*h.x, h.a * 1e-6, *trig, h.a / p]

    good = [r for r in train if r.y is not None]
    x = np.array(list(map(vector, good)))
    z = np.array(list(map(vector, tests)))
    y = [r.y for r in good]
    sd = np.std(x, axis=0)
    sd[np.ptp(x, axis=0) == 0] = 1
    preds = []
    for cols in (list(range(14)), list(range(16)), [*range(14), 16]):
        k = len(cols)
        design = np.column_stack(
            [np.ones(len(x)), (x[:, cols] - x[:, cols].mean(0)) / sd[cols]]
        )
        penalty = math.sqrt(10) * np.eye(k + 1)[1:]
        coef = np.linalg.lstsq(
            np.vstack([design, penalty]), np.r_[y, np.zeros(k)], rcond=None
        )[0]
        preds.append(
            coef[0] + ((z[:, cols] - x[:, cols].mean(0)) / sd[cols]) @ coef[1:]
        )
        if k == 16:
            slopes = coef[-2:] / sd[14:16]
    return np.column_stack(preds), slopes


def crop(clip, cut):
    out = []
    for v in clip:
        if v.t > cut:
            break
        clicks = list(ind["visible_clicks"](v.t, v.g, cut))
        out.append(
            replace(
                v, g=tuple(b - a for a, b in pairwise(clicks)), dur=clicks[-1] - v.t
            )
        )
    return out


def gap(v, cut):
    if v and v.gaps and 20000 <= v.gaps[0] <= min(600000, cut - v.start):
        return math.log(v.gaps[0] / 1e6), 0
    return math.log(0.2), 1


def recount(marks, name, delta, space):
    for (part, rec), clip in sorted(marks.items()):
        if part != name:
            continue
        seq = sorted(
            [v._replace(start=v.start + delta * (v.role == 1)) for v in clip],
            key=lambda v: (v.start, v.line),
        )
        times = Counter(v.start for v in seq)
        reserved = -math.inf
        for anchor in seq:
            t = anchor.start
            if (space and t <= reserved) or times[t] != 1:
                continue
            past = [v for v in seq if v.start < t]
            a = anchor.role
            others = [v for v in past if v.role != a]
            if not others:
                continue
            z = others[-1].role
            left, right = ([v for v in past if v.role == r] for r in (a, z))
            h = left[-2:] + right[-2:]
            if len(h) != 4 or any(times[v.start] > 1 for v in h):
                continue
            aa, bb = t - h[1].start, t - h[3].start
            pa, pb = h[1].start - h[0].start, h[3].start - h[2].start
            if (
                max(aa, bb) > 8000000
                or not 1500000 <= min(pa, pb) <= max(pa, pb) <= 7500000
            ):
                continue
            if any(t < v.start <= t + U and v.role in (a, z) for v in seq):
                continue
            if any(
                x >= t
                for v in left
                for x in ind["visible_clicks"](v.start, v.gaps, t + U)
            ):
                continue
            reserved = t + 8250000
            x = (
                bb / 1e6,
                pb / 1e6,
                *gap(h[3], t + U),
                int(z == 1),
                sum(t - v.start <= 1e7 for v in right),
                pa / 1e6,
                *gap(h[1], t + U),
                int(a == 1),
                sum(t - v.start <= 1e7 for v in past),
            )
            cue = g["Cue"](
                (rec, anchor.line, h[3].line),
                (a, z),
                tuple(v.line for v in h),
                aa,
                bb,
                pa,
                pb,
                x,
            )
            target = next(
                (v for v in seq if v.role == z and t < v.start <= reserved), None
            )
            tail = tail_start(aa, (pa + pb) / 2)
            quiet = tail is not None and not any(
                v.role == a and t < v.start <= t + (1 + tail) * U for v in seq
            )
            if target:
                y, missing = gap(target, math.inf)
                copy = len(anchor.gaps) == len(target.gaps) and all(
                    abs(u - v) < 2000
                    for u, v in zip(anchor.gaps, target.gaps, strict=True)
                )
                ac = list(accumulate(anchor.gaps, initial=t))
                bc = list(accumulate(target.gaps, initial=target.start))
                separate = not copy and min(abs(u - v) for u in ac for v in bc) > 2000
                yield (
                    g["Row"](
                        cue,
                        target.line,
                        target.start - t,
                        None if missing else y,
                        separate,
                        quiet,
                    ),
                    tail,
                )
            else:
                yield g["Row"](cue, None, None, None, False, quiet), tail


def confirm(rows, marks, name, delta, space):
    for row, (expected, tail) in zip(
        rows, recount(marks, name, delta, space), strict=True
    ):
        need(row == expected and row.tail == tail, (row, expected, tail))
        if row.wait is not None:
            need(row.bin == math.ceil(row.wait / U) - 2, row)
        need(
            row.paused
            == (tail is not None and (row.wait is None or row.wait > (1 + tail) * U)),
            row,
        )
        c = row.c
        need(g["displaced"](c) == (6 * min(c.a % c.p, (-c.a) % c.p) >= c.p), c)


def validate_fit(v, train, dev):
    for day in sorted({f.day for f in v}):
        group = [f for f in v if f.day == day]
        learn = [r for r in train if not dev or r.c.day != day]
        tests = [f.r for f in group]
        close(rebuild_p(learn, tests), [f.p for f in group])
        pred, coef = rebuild_opening(learn, tests)
        close(pred, [f.pred for f in group])
        for f in group:
            close(coef, f.coef)
            if f.r.paused:
                trimmed = f.p[:, f.r.tail :]
                close(g["logscore"](f, True), np.log2(f.p[:, f.r.bin] / trimmed.sum(1)))


def support(rows):
    # Post-score support audit only: do not re-score this intersection.
    candidates = [r for r in rows if r.paused and g["displaced"](r.c)]
    returns = [r for r in candidates if r.wait is not None]
    targets = {(r.c.key[0], r.line) for r in returns}
    return len(candidates), len(returns), len(targets), len({r.c.day for r in returns})


def target_count(group):
    return len({(f.r.c.key[0], f.r.line) for f in group})


def diagnostics(name, v):
    off = [f for f in v if g["displaced"](f.r.c)]
    pause = [f for f in v if f.r.paused]
    print(
        name,
        "unique targets all,off,pause",
        *(target_count(s) for s in (v, off, pause)),
    )
    if pause:
        savings = g["dated"](pause, [g["logscore"](f, True) for f in pause])
        print(
            name,
            "pause reset vs own (date order)",
            g["fmt"](savings[:, 4] - savings[:, 0]),
        )
    if name == "later":
        ordered = sorted(off, key=lambda z: z.p[3, z.r.bin] / z.p[2, z.r.bin])
        for f in ordered[:: max(1, len(off) - 1)]:
            print(
                name,
                "off example",
                *f.r.c.key,
                f.r.line,
                "bin probabilities own context old reset",
                g["fmt"](f.p[[0, 2, 3, 4], f.r.bin]),
            )


def original(panels, marks):
    train = [r for r, t in recount(marks, "fit", 0, False) if r.wait is not None]
    for name, clips in panels.items():
        total = 0
        for clip in clips:
            for k, v in enumerate(clip):
                need(
                    g["issue"](clip, k) == g["issue"](crop(clip, v.t + U), k),
                    (v.rec, v.i),
                )
                total += 1
        got = []
        for delta, space in [(0, False), (-20000, False), (20000, False), (0, True)]:
            rows, _ = g["build"](clips, delta, space)
            confirm(rows, marks, name, delta, space)
            v = g["score"](rows, train, name == "fit")
            validate_fit(v, train, name == "fit")
            if not delta and not space:
                diagnostics(name, v)
                rotations(v, False)
                rotations([f for f in v if f.r.y is not None], True)
            if not delta:
                print(
                    name,
                    "pause+off",
                    "spaced" if space else "all",
                    "eligible,returns,unique targets,dates with returns",
                    *support(rows),
                )
            got.append((len(rows), len(v)))
        print(name, "prefixes", total, "issued/scored normal -20ms +20ms spaced", *got)


def rotations(v, mark):
    counts = Counter(f.day for f in v)
    blocks = defaultdict(list)
    for f in v:
        blocks[f.r.c.key[0], f.r.c.roles].append(f)
    rng = np.random.default_rng(1604)
    real = expected = movable = 0
    sim = np.zeros(1999)
    for group in blocks.values():
        n = len(group)
        angle = np.array([math.tau * (f.r.c.a % f.r.c.p) / f.r.c.p for f in group])
        if np.ptp(angle):
            movable += n
        values = np.zeros(n)
        for j, f in enumerate(group):
            ph = np.roll(angle, -j)
            if mark:
                adj = (np.sin(ph) - math.sin(angle[j])) * f.coef[0] + (
                    np.cos(ph) - math.cos(angle[j])
                ) * f.coef[1]
                score = -((f.r.y - f.pred[1] - adj) ** 2)
            else:
                raw = np.log(f.p[2]) + 0.5 * L * np.cos(
                    math.tau * T / f.r.c.p + ph[:, None]
                )
                score = (raw[:, f.r.bin] - logsumexp(raw, axis=1)) / L
            values += score / (len(counts) * counts[f.day])
        real += values[0]
        expected += np.mean(values)
        sim += values[rng.integers(n, size=1999)]
    close(
        g["rotate"](v, mark=mark),
        (movable, (1 + np.count_nonzero(sim >= real - 1e-10)) / 2000, real - expected),
    )


def tangent(v, w, pr, y):
    cs = [f.r.c for f in v]
    orders = [b["ranks"](cs, key) for key in (True, False)]
    val, upper, _, offset, atoms = b["solve"](pr, y, w, orders)
    need(all(a >= 0 for _, a in atoms) and sum(a for _, a in atoms) <= 4 + 1e-10, atoms)
    width = np.array([c.pa + c.pb for c in cs])[:, None]
    dists = []
    bonus = np.zeros_like(offset)
    for j, origin in enumerate([np.array([c.a for c in cs])[:, None], 0]):
        t = 2 * (T + origin)
        dist = np.minimum(np.mod(t, width), np.mod(-t, width)) / width
        ds, idx = np.unique(dist.ravel(), return_inverse=True)
        need(np.array_equal(idx, orders[j].ravel()), "phase ties")
        dists.append(dist.ravel())
        for (k, h), a in atoms:
            if j == k:
                bonus += (dist <= ds[h]) * a
    close(offset, bonus)
    raw = np.full_like(pr, -np.inf)
    np.log(pr, where=pr > 0, out=raw)
    raw += bonus * L
    gain = w @ (bonus[np.arange(len(y)), y] - logsumexp(raw, axis=1) / L)
    delta = -softmax(raw, axis=1)
    delta[np.arange(len(y)), y] += 1
    delta *= w[:, None]
    peak = 0.0
    for dist in dists:
        order = dist.argsort()
        ends = np.r_[np.diff(dist[order]) != 0, True]
        peak = max(peak, np.cumsum(delta.ravel()[order])[ends].max())
    close((gain, gain + 4 * peak - np.vdot(delta, bonus)), (val, upper))
    return upper - val


def run(root):
    panels = g["api"]["data"](root)
    original(panels, ind["raw"](root))
    print(
        "OK all prefixes, keys, roles, visible histories, eligibility, targets, tails, copy flags, probabilities, openings and rotations"
    )
    errors = []
    for name, view, (v, w, p, y) in b["groups"](panels):
        day = Counter(f.day for f in v)
        dev = {k for k in day if k in {x[0].rec[:6] for x in panels["fit"]}}
        for i, f in enumerate(v):
            n = (
                len(day)
                if name != "combined"
                else 2 * (len(dev) if f.day in dev else len(day) - len(dev))
            )
            close(w[i], 1 / (day[f.day] * n))
            need(y[i] == math.ceil(f.r.wait / U) - 2, "outcome")
            close(np.log2(p[i, :, y[i]]), g["logscore"](f, view == "pause"))
        close(sum(w), 1.0)
        errors.extend(tangent(v, w, p[:, idx], y) for idx in (0, 2))
    print(
        "OK",
        len(errors),
        "certificates: weights, tied steps, primal, gradient and tangent at 1e-9; maximum gap",
        f"{max(errors):.7f}",
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
