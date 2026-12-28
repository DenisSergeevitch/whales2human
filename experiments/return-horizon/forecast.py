"""Every distinct training and scoring state, including at tied boundaries."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from roster import KEYS, MAY, ORDER, TEST, T, roster

POP = ("2015", "2016", "May20", "May23")
B = 100_000_000
CAP = 15 * T
SAME, REPEAT = "sw085a", "sw078a"
CLIP = "sw140b_Coda_25"
NAMES = ("self", "activity", "timing", "prefix", "shape")
SELF = [i for i, k in enumerate(KEYS) if k.startswith("w_")]
ACTIVE = sorted(SELF + [KEYS.index(k) for k in ("c_15", "c_lag", "c_none")])
MODELS = (SELF, ACTIVE, list(range(13)), list(range(16)), list(range(19)))
OLDER = [*range(16), 19, 20, 21]


@dataclass
class Calendar:
    points: list  # doubled ticks. even = point, odd = open interval just to right
    lengths: list
    panels: np.ndarray
    date: np.ndarray
    clip: list
    start: list
    end: list
    first: np.ndarray
    last: np.ndarray
    x: np.ndarray


def calendar(data):
    days = ORDER + MAY
    items, counts, opportunities = roster(data)
    index = {(day, k.opener): k for day in days for k in opportunities[day]}
    calls = defaultdict(list)
    for day in days:
        for call in data[day]:
            if call.voice == 1:
                calls[day, call.rec].append(call.t)
    start, end, first, cover, clip, panels = [], [], [], [], [], []
    times = {0, 2 * T, CAP}
    for row in items:
        d = row.day
        w = index[d, row.opener]
        t = w.ready + T // 5
        rec = w.prior[-1].rec
        nxt = min((t1 - t for t1 in calls[d, rec] if t1 > t), default=CAP + T)
        c = w.end - t
        assert (nxt <= 2 * T) == (row.w2 == 1) and (c >= 2 * T) == row.cover
        times.update(v for v in (c, nxt) if 0 <= v <= CAP)
        start.append(t)
        end.append(w.end)
        first.append(nxt)
        cover.append(c)
        clip.append(rec)
        panels.append(
            (
                0
                if d in TEST[:7]
                else 1
                if d in TEST[7:]
                else 2
                if d == MAY[0]
                else 3
                if d == MAY[1]
                else -1
            )
        )
    ticks = sorted(times)
    points = [v for t in ticks for v in (2 * t, 2 * t + 1) if v <= 2 * CAP]
    lengths = [x for a, b in zip(ticks, ticks[1:]) for x in (0, b - a)] + [0]
    assert len(lengths) == len(points) and sum(lengths) == CAP
    return (
        Calendar(
            points,
            lengths,
            np.array(panels),
            np.array([r.day for r in items]),
            clip,
            start,
            end,
            np.array([bisect_left(points, 2 * t) for t in first]),
            np.array([bisect_right(points, 2 * t) - 1 for t in cover]),
            np.array([r.x for r in items]),
        ),
        counts,
        opportunities,
    )


def forecast(a, y, b, keep):
    if not keep or np.all(y == y[0]):
        return np.full(len(b), (y.sum() + 0.5) / (len(y) + 1))
    mu = a[:, keep].mean(axis=0)
    dev = a[:, keep].std(axis=0)

    def design(x):
        zz = (x[:, keep] - mu) / np.where(dev > 1e-10, dev, 1)
        zz[:, dev <= 1e-10] = 0
        return np.column_stack([np.ones(len(x)), np.clip(zz, -4, 4)])

    x = design(a)
    z = design(b)
    beta = np.zeros(x.shape[1])
    diag = np.eye(len(beta)) * 10.0
    diag[0, 0] = 0.0
    for _ in range(100):
        p = 1 / (1 + np.exp(-x @ beta))
        g = x.T @ (p - y) + diag @ beta
        h = (x.T * (p * (1 - p))) @ x + diag
        beta -= np.linalg.solve(h, g)
        if np.max(np.abs(g)) < 1.0e-10:
            break
    else:
        raise ValueError("Newton failed to converge")
    return 1 / (1 + np.exp(-z @ beta))


def train(c, k, prior, test_x, columns):
    rows = prior & (c.last >= k)
    if not rows.any():
        raise ValueError("no training coverage")
    y = (c.first[rows] <= k).astype(float)
    return forecast(c.x[rows], y, test_x, columns)


def changes(c, prior):
    """State indices where an earlier label or the training risk set changes."""
    n = len(c.points)
    return sorted({0, n} | set(c.first[prior]) | set(c.last[prior] + 1))


def predict(c):
    n = len(c.points)
    p = np.zeros((5, len(c.date), n), dtype=np.int32)
    repeat = np.zeros((5, sum(c.date == SAME), n), dtype=np.int32)
    for step, day in enumerate(TEST + [None, SAME]):
        exclude = step > len(TEST)
        train_dates = ORDER if day is None else ORDER[: ORDER.index(day)]
        prior = np.isin(c.date, train_dates)
        if exclude:
            prior &= c.date != REPEAT
        mask = c.date == day if day else c.panels >= 2
        breaks = changes(c, prior)
        for k, f in zip(breaks, breaks[1:]):
            for i, columns in enumerate(MODELS):
                probs = train(c, k, prior, c.x[mask], columns)
                values = np.rint(B * probs).astype(np.int32)[:, None]
                if exclude:
                    repeat[i, :, k:f] = values
                else:
                    p[i, mask, k:f] = values
    if not (np.all(p[:, c.panels >= 0, :] > 0) and np.all(repeat > 0)):
        raise ArithmeticError("incomplete prediction table")
    return p, repeat


def fixed(c, seconds, omit=None):
    """Also score the prior C contrast, with no probability rounding."""
    k = bisect_right(c.points, 2 * seconds * T) - 1
    p = np.full((len(c.date), 6), np.nan)
    for d in TEST + MAY:
        if d == omit:
            continue
        prior = np.isin(c.date, ORDER if d in MAY else ORDER[: ORDER.index(d)])
        if omit:
            prior &= c.date != omit
        mask = c.date == d
        for j, cols in enumerate((*MODELS, OLDER)):
            p[mask, j] = train(c, k, prior, c.x[mask], cols)
    obs = c.first <= k

    def summarize(mask):
        mask = mask & (c.last >= k) & (c.date != omit)
        r = p[mask]
        y = obs[mask, None].astype(float)
        if not len(y) or not np.isfinite(r).all():
            raise ValueError("empty or invalid score")
        brier = np.mean((r - y) ** 2, axis=0)
        loss = -np.mean(np.log(np.where(y == 1, r, 1 - r)), axis=0)
        return dict(n=len(r), events=int(y.sum()), brier=brier.tolist(), log=loss.tolist())

    by = {name: summarize(c.panels == g) for g, name in enumerate(POP)}
    if omit is None:
        by.update({d: summarize(c.date == d) for d in TEST})
    return by
