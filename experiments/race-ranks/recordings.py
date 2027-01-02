"""Replay the recording comparison. See recordings-plan.md for the frozen test."""
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal, Inexact, localcontext
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
if not __debug__ or sha256((HERE/"score.py").read_bytes()).hexdigest() != (
        "0244b73e667ef16912829d1b74b7ce3a72e7105e181eab3c49104708584981c1"):
    raise SystemExit("use the pinned score.py without -O")
sys.path.insert(0, str(HERE))
from score import P, rates

PINS = {
    "split": ("8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4", 54.653538584754685),
    "clock": ("d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f", 54.653480606355465),
}
S, UNIT, N = 10**18, 10**10, 128
DEN = N*UNIT


def cdf(hazard):
    """Enclose 1 - exp(-hazard) in units of 1/S, given an exact hazard."""
    if not 0 <= hazard < 500:
        raise ValueError("hazard outside enclosure range")
    with localcontext() as ctx:
        ctx.prec = 50
        ctx.traps[Inexact] = False
        # Correctly rounded survival in (0,1]. Scaling shifts the exponent.
        k = S - int(hazard.copy_negate().exp()*S)
    return max(0, k-2), min(S, k+1)


def forced(w, c, edges, n):
    """In each W row take the union of forced C prefixes, once per cell."""
    if min(w[0], c[0]) <= 0:
        raise ValueError("need two positive clocks")
    stop = np.zeros(n, dtype=np.int64)
    for f, g in edges:
        first = (n*f[1]+w[0]-1)//w[0]
        if first < n:
            stop[first] = max(stop[first], n*g[0]//c[1])
    return np.maximum.accumulate(stop)


def window(times, hz):
    """Cell costs and, separately, early probability with independent clocks."""
    assert times[0] == 0 and 3 in times and times[-1] == 15 and len(hz) == 2
    x = y = Decimal(0)
    edges, early = [], []
    with localcontext() as ctx:
        ctx.prec = 400
        ctx.traps[Inexact] = True
        for a, b, u, v in zip(times[:-1], times[1:], *hz, strict=True):
            assert a < b and min(u, v) >= 0
            if b <= 3 and u+v > 0:
                early.append(math.exp(-float(x+y)) * -math.expm1(-(b-a)*(u+v)) * v/(u+v))
            span = Decimal.from_float(float(b)) - Decimal.from_float(float(a))
            x += span * Decimal.from_float(float(u))
            y += span * Decimal.from_float(float(v))
            if b <= 3:
                edges.append((cdf(x), cdf(y)))
        w, c = cdf(x), cdf(y)
        stop = forced(w, c, edges, N)
        p = math.fsum(early)/-math.expm1(-float(x+y))
    return (c[0]*UNIT//S) * (np.arange(N) < stop[:, None]), p


def certificate(cost):
    """Integer minimum with two checks, a permutation and matching dual prices."""
    n = len(cost)
    # At most n*n single-row relaxations, each lowering min(v) by at most max(cost).
    assert cost.shape == (n, n) and cost.dtype == np.int64 and cost.min() >= 0
    assert (n*n+2)*int(cost.max()) < 2**62
    rows, cols = linear_sum_assignment(cost)
    assert np.array_equal(rows, np.arange(n)) and np.array_equal(np.sort(cols), rows)
    v = np.zeros(n, dtype=np.int64)
    for _ in range(n):
        last = v.copy()
        for i, j in zip(rows, cols):
            v = np.minimum(v, cost[i]+(v[j]-cost[i, j]))
        if np.array_equal(last, v):
            break
    u = (cost-v).min(axis=1)
    value = sum(map(int, u)) + sum(map(int, v))
    assert (u[:, None]+v <= cost).all()
    assert value == sum(int(cost[i, j]) for i, j in zip(rows, cols))
    return value


def distribution(groups):
    """Independent groups. Each group thresholds a single uniform draw."""
    mass = np.array([1.])
    mean = 0.
    for group in groups:
        ps = sorted(group, reverse=True)
        if not all(0 <= p <= 1 for p in ps):
            raise ValueError("invalid probability")
        mass = np.convolve(mass, -np.diff([1., *ps, 0.]))
        mean += math.fsum(ps)
    assert abs(mass.sum()-1) < 1e-12
    assert abs(mass @ np.arange(len(mass))-mean) < 1e-10
    return mass


def read(root, pin):
    old = P.HERE
    with TemporaryDirectory() as tmp:
        try:
            P.HERE = Path(tmp)
            (P.HERE/"inputs.sha256").write_text(pin+" retagged.csv\n")
            calls, _ = P.read_s19a(root)
        finally:
            P.HERE = old
    P.mark_disputed(calls)
    study = P.Study([a for a in calls if a.tag in P.FIRST])
    joined = [k for k in study.all if k.cue]
    scored = [k for k in joined if k.y is not None]
    assert (len(joined), len(scored), sum(k.y for k in scored),
            sum(early(k) for k in scored)) == (274, 266, 100, 41)
    return study, scored


def early(k):
    return int(k.y == 1 and k.next.t <= k.t+4)


def analyse(study, cases, drop=None):
    # Deleting a deployment removes it from both training and scoring.
    tags = sorted(set(P.FIRST)-{drop})
    assert len(cases) <= 266 and len(set(t[2:5] for t in P.FIRST)) == len(P.FIRST)
    by_rec = defaultdict(lambda: np.zeros((N, N), dtype=np.int64))
    by_tag = {t: np.zeros((N, N), dtype=np.int64) for t in tags}
    rec_ps, tag_ps, wins = defaultdict(list), defaultdict(list), Counter()
    rows = []
    for k in cases:
        if k.tag == drop:
            continue
        key = (k.tag, k.rec)
        clock = study.clocks(k.date, drop[2:5]) if drop else study.clocks(k.date)
        matrix, p = window(*rates(k, clock))
        by_rec[key] += matrix
        by_tag[k.tag] += matrix
        rec_ps[key].append(p)
        tag_ps[k.tag].append(p)
        wins[k.tag] += early(k)
        rows.append((k.tag, k.rec, k.line, k.y, early(k), p))
    daily = {}
    for t in tags:
        files = [key for key in by_rec if key[0] == t]
        daily[t] = (len(files), sum(len(rec_ps[f]) == 1 for f in files), len(tag_ps[t]),
                    wins[t], certificate(by_tag[t]), sum(certificate(by_rec[f]) for f in files))
    bounds = (certificate(sum(by_tag.values())), sum(d[4] for d in daily.values()),
              sum(d[5] for d in daily.values()))
    assert bounds[0] >= bounds[1] >= bounds[2]
    ps = [r[-1] for r in rows]
    obs = sum(wins.values())
    tails = [float(distribution(groups)[:obs+1].sum())
             for groups in ([[p] for p in ps], rec_ps.values(), tag_ps.values())]
    return rows, daily, bounds, math.fsum(ps), tails


def lower(cost):
    whole, fraction = divmod(abs(cost*10**8//DEN), 10**8)
    sign = "-" if cost < 0 else ""
    return f"{sign}{whole}.{fraction:08d}"


def replay(label, root):
    pin, target = PINS[label]
    study, cases = read(root, pin)
    size = Counter(k.tag for k in cases)
    largest = min(size, key=lambda t: (-size[t], t))
    for drop in (None, largest):
        rows, daily, bounds, mean, tails = analyse(study, cases, drop)
        observed = sum(r[4] for r in rows)
        if drop is None:
            assert abs(bounds[0]/DEN-target) <= .00001
            passed = bounds[2] > observed*DEN
            print("tag files singletons windows early tag_bound file_bound fixed_drop_gap")
            for tag, (n, s, m, y, t, f) in daily.items():
                print(tag, n, s, m, y, lower(t), lower(f), lower(bounds[2]-f-(observed-y)*DEN))
        print(label, "drop", drop, "files", sum(d[0] for d in daily.values()),
              "singletons", sum(d[1] for d in daily.values()), "windows", len(rows),
              "early", observed, "numerator", bounds[2], "denominator", DEN)
        print("pooled tag file", *map(lower, bounds))
        print("mean", f"{mean:.8f}", "tails window file tag", *(f"{p:.9g}" for p in tails))
    return passed


def main(paths):
    if len(paths) != 2:
        raise SystemExit("usage: recordings.py SPLIT_DIR CLOCK_DIR")
    checks = [replay(name, Path(path)) for name, path in zip(PINS, paths)]
    print("file-level expected count above 41 on both repairs:", all(checks))


if __name__ == "__main__":
    main(sys.argv[1:])
