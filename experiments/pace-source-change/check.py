"""Synthetic-only source handoff test. No input data or network queries."""
from collections import defaultdict
from functools import lru_cache
import math
from pathlib import Path
import runpy
from statistics import median, pstdev
from typing import NamedTuple

import numpy as np


class Click(NamedTuple):
    time: float
    db: float
    source: int


class PathScore(NamedTuple):
    value: float
    indices: tuple
    gaps: tuple


N = 74
CHECK = runpy.run_path(str(Path(__file__).with_name("verify.py")))["crosscheck"]


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def generate(i, spacing, exchange, mask):
    # The original source is heard before the seam. In an exchange the
    # surviving detections from the seam onward belong to a second source.
    phase = .08 + .12 * i / (N - 1)
    events = [
        Click(phase + k * .75, 18.25 if k + 20 in range(2, 18, 3) else 24., 0)
        for k in range(-42, 0)
    ]
    later = [phase + k * spacing for k in range(24)]
    window = [j for j, t in enumerate(later) if 1.5 <= t <= 16.5]
    omit = {window[j] for j in mask}
    events += [Click(t, 24., int(exchange)) for j, t in enumerate(later)
               if t <= 16.5 and j not in omit]
    return tuple(events)


def chain(seq, rho, anchor_step=None):
    """Best path up to each directed edge and step choice, in endpoint order."""
    best = None
    to = defaultdict(list)
    for j, y in enumerate(seq):
        for i in range(j):
            x = seq[i]
            gap = y.time - x.time
            if gap > 4 or abs(y.db - x.db) > 9:
                continue
            gain = 10 * ((rho if x.source != y.source else 1.) - .45)
            for missed in (0, 1):
                step = gap / (1 + missed)
                if not .3 <= step <= 2:
                    continue
                prev = None
                if anchor_step is None:
                    prev = PathScore(0., (i,), ())
                elif i == 0:
                    prev = PathScore(-200 * math.log(step / anchor_step)**2, (i,), ())
                for path in to[i]:
                    val = path.value - 200 * math.log(step / path.gaps[-1])**2
                    if prev is None or val > prev.value:
                        prev = PathScore(val, path.indices, path.gaps)
                if prev is None:
                    continue
                now = PathScore(prev.value + gain - 3 * missed,
                                prev.indices + (j,), prev.gaps + (step,))
                to[j].append(now)
                if best is None or now.value > best.value:
                    best = now
    return best


@lru_cache(maxsize=256)
def pre(early):
    # Every earlier click is a member of one even train. Its optimal path
    # uses every click, exhausting all marks in one round of row selection.
    p = chain(early, 1.)
    require(p is not None and len(p.gaps) >= 6 and p.value >= 20, "bad listener")
    require(p.indices == tuple(range(len(early))), "pre-call row not exhaustive")
    require(pstdev(np.diff(np.log(p.gaps))) <= .1, "pre-call roughness")
    return p.gaps[-1], median(map(math.log, p.gaps))


def measure(seq, first, rho, dim=0.):
    last = first + .5
    seq = tuple(Click(x.time, x.db - (dim if x.time > last else 0.), x.source)
                for x in seq if first - 15 <= x.time <= last + 16)
    seq = tuple(x for x in seq if x.db >= 18)
    early = tuple(x for x in seq if x.time < first - .02)
    require(early and first - early[-1].time <= 2, "stale train")
    prior_step, log_pace = pre(early)
    follow = seq[len(early) - 1:]
    path = chain(follow, rho, prior_step)
    CHECK(follow, rho, prior_step, path)
    if path is None or path.value < 20:
        return np.nan
    steps = [math.log(h) for i, h in zip(path.indices, path.gaps)
             if follow[i].time >= last + 1]
    if len(steps) < 6:
        return np.nan
    delta = float(f"{median(steps) - log_pace:.5f}")
    return min(.06, max(-.06, delta))


def numbers(seq, first, dim=0.):
    before = sum(first - 15 <= x.time < first - .02 for x in seq)
    after = sum(first + 1.5 <= x.time <= first + 16.5 and x.db - dim >= 18 for x in seq)
    return before, after


def balance(cases):
    def amount(first, dim):
        return np.mean([math.log((b+1)/(a+1))
                        for a, b in (numbers(seq, first, dim) for seq in cases)])
    target = amount(0., 0.)
    baseline = amount(-16.5, 0.)
    if target >= baseline:
        return 0.
    return min(np.arange(0., 12.5, .5), key=lambda x: abs(amount(-16.5, x) - target))


@lru_cache(maxsize=128)
def tail(weights, seed):
    # Each nonzero contribution belongs to a different encounter.
    rng = np.random.default_rng([3198, seed])
    w = np.array(weights)
    if not len(w):
        return 1.
    high = 0
    for _ in range(10):
        signs = rng.choice([-1., 1.], size=(10000, len(w)))
        high += int(np.count_nonzero(signs @ w >= w.sum() - 1e-12))
    return (1 + high) / 100001


def chances(a, b, c):
    def contrib(x):
        return np.nan_to_num(x, nan=0.) / np.isfinite(x).sum()
    if not all(np.isfinite(v).any() for v in (a, b, c)):
        return None
    u = contrib(a)
    return [tail(tuple(w[w != 0]), seed)
            for w, seed in [(u, 1), (u - contrib(b), 3), (u - contrib(c), 3)]]


def masks():
    rng = np.random.default_rng(4480)
    out = {"all": [()] * N, "random": [], "block": []}
    for _ in range(N):
        out["random"].append(tuple(rng.choice(20, size=6, replace=False)))
        j = int(rng.integers(15))
        out["block"].append(tuple(range(j, j+6)))
    return out


def experiment(name, which, drops, rho):
    def period(i):
        if name == "steady":
            return .75
        if name == "faster" or name == "balanced" and i % 2:
            return .7275
        return .7725
    other = name not in ("steady", "true")
    cases = [generate(i, period(i), other, drop) for i, drop in enumerate(drops)]
    attenuation = balance(cases)
    if name not in ("faster", "balanced"):
        expected = 20 if which == "all" else 14
        require(all(numbers(x, 0.) == (20, expected) == numbers(x, -16.5, attenuation)
                    for x in cases), "unmatched counts")
    # Same sham train at the same phase for all synthetic scenarios.
    a = np.array([measure(s, 0., rho) for s in cases])
    b = np.array([measure(s, -16.5, rho) for s in cases])
    c = np.array([measure(s, -16.5, rho, attenuation) for s in cases])
    p = chances(a, b, c)
    verdict = "no_verdict" if p is None else (
        "strong" if p[0] <= .01 and max(p[1:]) <= .05 else
        "A_only" if p[0] <= .01 else "none")
    n2 = sum(numbers(s, 0.)[1] for s in cases)
    print(name, which, f"{rho:.1f}", n2, f"{attenuation:.1f}",
          *(int(np.isfinite(v).sum()) for v in (a, b, c)),
          *(f"{np.nanmean(v):+.5f}" if np.isfinite(v).any() else "NA" for v in (a, b, c)),
          *(f"{z:.6f}" for z in p or [np.nan] * 3), verdict)
    return a, verdict


def main():
    print("Synthetic only. Cases", N, "before marks", 20*N, "sham after marks", 20*N)
    print("scenario loss similarity n_after atten_dB keptA keptB keptC A B C pA pAB pAC verdict")
    for which, drops in masks().items():
        null, neg = experiment("steady", which, drops, 1.)
        real, pos = experiment("true", which, drops, 1.)
        twin, mark = experiment("handoff", which, drops, 1.)
        np.testing.assert_equal(real, twin)
        for rho in (.6, .2):
            experiment("handoff", which, drops, rho)
        if which == "all":
            require(neg == "none" and pos == "strong", "controls failed")
            primary = mark == "strong"
    for name in ("faster", "balanced"):
        experiment(name, "all", [()] * N, 1.)
    print("Intact equal-likeness handoff triggers strong verdict", primary)


if __name__ == "__main__":
    main()
