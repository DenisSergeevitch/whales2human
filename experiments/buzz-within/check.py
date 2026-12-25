"""Independent recount for T-547, plus the challenges in decisions.md."""

import hashlib
import itertools
import runpy
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np


# Start from the two checked archives, using T-368's alternate reader
# (native order and unrounded seconds). No import of the T-547 scorer.
directory, report = map(Path, sys.argv[1:])
parent = Path(__file__).resolve().parents[1] / "buzz-direction"
for filename, digest in runpy.run_path(str(parent / "score.py"))["FILES"]:
    assert hashlib.sha256((directory / filename).read_bytes()).hexdigest() == digest
reader = runpy.run_path(str(parent / "check.py"))
tags = reader["records"](directory)
samples = [s.split() for s in reader["SAMPLES"]]
lines = [s.split() for s in report.read_text(encoding="utf-8-sig").splitlines()]
terms = [s for s in lines if s and s[0] == "terms"]


def edges(names, guard):
    """From each A minute end go forward to the first B boundary after guard."""
    for a, b in itertools.permutations(names, 2):
        if b == "255d":
            continue
        d, r = tags[a], tags[b]
        for j, time in enumerate(d.t):
            i = reader["first"](r, time + 60 + guard)
            if 0 <= i < len(r.t) and d.u[j] and r.u[i] and np.isfinite([d.x[j], r.x[i]]).all():
                yield a, b, d, r, j, i


def tally(rows, level, offset=0):
    """Exact discordant-pair arithmetic. Columns are 00, 01, 10, 11."""
    tables = defaultdict(lambda: [0]*4)
    for cell, run, age, code in rows:
        key = (cell, run, (age+offset)//5)[:level]
        tables[key][code] += 1
    cross = square = mixed = 0
    for a, b, c, d in tables.values():
        n = a+b+c+d
        cross += Fraction(a*d-b*c, n)
        square += Fraction((a+b)*(c+d), n)
        if (a+b)*(c+d):
            mixed += n
    return float(cross), float(square), mixed


def challenge(rows):
    total, den, _ = tally(rows, 1)
    inside, sub, _ = tally(rows, 2)
    print("241 retained numerator/denominator", inside/total, sub/den)
    for deep in (False, True):
        selected = [r for r in rows if r[0][-3] == deep]
        print("241 depth >=20", deep, "rows/runs/starts", len(selected),
              len({r[1] for r in selected}), sum(r[3] % 2 for r in selected),
              "original/within terms", *tally(selected, 1), *tally(selected, 2))
    omissions = []
    for run in sorted({r[1] for r in rows}):
        keep = [r for r in rows if r[1] != run]
        full = tally(keep, 1)[0]
        omissions.append((tally(keep, 2)[0]/full, run))
    print("241 half missed/omissions", sum(t < .5 for t, _ in omissions), len(omissions),
          "extremes", min(omissions), max(omissions))
    for k in range(5):
        n, v, m = tally(rows, 3, k)
        print("241 origin", k, "mixed/contribution/refit", m, n/den, n/v)
    flags = defaultdict(set)
    for cell, run, age, code in rows:
        flags[cell, run, age//5].add(code//2)
    keep = [r for r in rows if len(flags[r[0], r[1], r[2]//5]) == 2]
    for level in [1, 2, 3]:
        n, v, m = tally(keep, level)
        print("241 fixed support", level, m, n/v)


assert len(terms) == len(samples)
for names, expected in zip(samples, terms):
    rows = []
    audit_names = names + (["254a", "255d"] if "255b" in names else [])
    for a, b, d, r, j, i in edges(audit_names, 0):
        if i < 2 or not all(r.u[i-2:i]) or not np.isfinite([*r.x[i-2:i], *r.z[i-1:i+1]]).all():
            continue
        deep = r.z[i] >= 20
        step = r.z[i] - r.z[i-1]
        cell = (a, b, *r.x[i-2:i], deep, step < -10, step > 10)
        k = i
        while k and r.u[k-1] and np.isfinite(r.z[k-1]) and (r.z[k-1] >= 20) == deep:
            k -= 1
        rows.append((cell, (b, int(r.row[k])), i-k, int(2*d.x[j]+r.x[i])))
    values = [x for depth in (1, 2, 3) for x in tally(rows, depth)]
    np.testing.assert_allclose(values, list(map(float, expected[-9:])), rtol=0, atol=1e-9)
    print("verified", expected[1], len(rows), "minute pairs")
    if "241a" in names:
        challenge(rows)


def dataset(names, guard):
    out = {}
    for a, b, d, r, j, i in edges(names, guard):
        if i < 5 or j < 4 or r.z[i] < 20:
            continue
        u, v = slice(i-5, i), slice(j-4, j+1)
        if not (all(d.u[v]) and all(r.u[u])):
            continue
        dz, ds, dx = d.z[v], d.s[v], d.x[v]
        rz, rs, rx = r.z[u], r.s[u], r.x[u]
        z = r.z[i]
        if not np.isfinite([*dz, *ds, *dx, *rz, *rs, *rx, z]).all():
            continue
        gap = round(r.t[i]-d.t[j]-60, 1)
        assert guard <= gap < guard+60
        out[b, int(r.row[i]), a, int(d.row[j])] = [
            sum(rx), rx[3], rx[4], z, z-rz[0], z-rz[4], rs[4], sum(rs)/5,
            gap, abs(z-dz[4]), sum(dx[:4]), dx[3], ds[4], sum(ds)/5,
            dz[4], dz[4]-dz[0], dz[4]-dz[3], dx[4], r.x[i]]
    return out


def predict(train, test, size, response):
    # Expanded least squares with a row of penalty per slope.
    repeats = Counter(k[:2] for k in train)
    w = np.array([1/repeats[k[:2]] for k in train])
    data = np.array(list(train.values())+list(test.values()))
    x = data[:, :size]
    m = len(train)
    w1 = w / sum(w)
    x = x - w1 @ x[:m]
    x /= np.sqrt(w1 @ (x[:m]**2))
    x = np.column_stack([x, np.ones(len(x))])
    a, y = x[:m], data[:m, response]
    penalty = np.eye(size, size+1)*np.sqrt(10)
    eta = np.zeros(m)
    for _ in range(60):
        p = 1/(1+np.exp(-eta))
        var = p*(1-p)
        z = eta + (y-p)/var
        scale = np.sqrt(w*var)
        beta = np.linalg.lstsq(np.vstack([a*scale[:, None], penalty]),
                               np.r_[scale*z, np.zeros(size)], rcond=None)[0]
        if np.max(abs(a @ beta - eta)) < 1e-10:
            return x[m:] @ beta
        eta = a @ beta
    raise ArithmeticError("Independent fit failed")


def profile(base, own, residual, y):
    # Convex loss. Tangent at low bounds the minimum on [low, high].
    def derivative(t):
        return ((1/(1+np.exp(-base-t*residual))-y)*residual).mean()

    def loss(z):
        return np.logaddexp(0, (1-2*y)*z).mean()

    lo, hi = 0., 16.
    assert derivative(hi) > 0
    if derivative(0) >= 0:
        hi = 0.
    for _ in range(50):
        mid = (lo+hi)/2
        if derivative(mid) < 0:
            lo = mid
        else:
            hi = mid
    best = loss(base+lo*residual)
    assert best + min(0, derivative(lo))*(hi-lo) > best-1e-10
    return -derivative(0), lo, best, loss(own), loss(own+np.log(1.5)*residual)


def timing(test, own, residual, y):
    """Mean loss across rotations. Each position sees every residual once."""
    runs = []
    for b, row, a, _ in test:
        i = start = index[b][row]
        t = tags[b]
        while start and t.u[start-1] and t.z[start-1] >= 20:
            start -= 1
        runs.append((a, b, start, i-start))
    result = []
    for offset in [None, 0, 1, 2, 3, 4]:
        parts = defaultdict(list)
        for i, (a, b, start, age) in enumerate(runs):
            block = 0 if offset is None else (age + offset)//5
            parts[a, b, start, block].append(i)
        total = 0.
        for ids in parts.values():
            logits = own[ids, None] + np.log(1.5)*residual[ids]
            total += np.logaddexp(0, logits*(1-2*y[ids, None])).mean(axis=1).sum()
        result.append(total/len(y))
    return result


index = {b: {int(v): k for k, v in enumerate(r.row)} for b, r in tags.items()}
profiles, rotations, fixed_q = [], [], []
for guard in [30, 90]:
    raw = [s for s in lines if s and s[0] == "row" and float(s[2]) == guard]
    by_key = {(s[5], int(s[6]), s[3], int(s[4])): s[7:] for s in raw}
    sets = [dataset(names, guard) for names in samples]
    assert len(raw) == len(by_key) == sum(map(len, sets))
    for i, test in enumerate(sets):
        train = {k: v for d in sets[:3] if d is not test for k, v in d.items()}
        own = predict(train, test, 8, -1)
        base = predict(train, test, 17, -1)
        q = 1/(1+np.exp(-predict(train, test, 17, -2)))
        x, y = np.array(list(test.values()))[:, -2:].T
        cue = base + np.log(1.5)*(x-q)
        p, b, c = 1/(1+np.exp(-np.array([own, base, cue])))
        saved = np.log(np.where(y, c/b, (1-c)/(1-b)))
        expected = np.array([by_key[k] for k in test], dtype=float)
        np.testing.assert_allclose(np.column_stack([x,y,p,b,c,q,saved]), expected, rtol=0, atol=1e-9)
        if guard == 30 and i >= 3:
            values = profile(base, own, x-q, y)
            print("slope/best weight/best loss/B/B+cue", *samples[i], *values)
            profiles.append(values)
            rotations.append(timing(test, own, x-q, y))
            print("rotated B+cue run/offset 0..4", *rotations[-1])
            fixed_q.append(timing(test, own-np.log(1.5)*q, x, y))
            print("rotated X alone run/offset 0..4", *fixed_q[-1])
            first = reader["first_run"]
            initial = np.array([first(tags[a], index[a][ra]) and first(tags[b], index[b][rb])
                                for b, rb, a, ra in test])
            for label, keep in [("initial", initial), ("later", ~initial)]:
                if keep.any():
                    print(label, keep.sum(), "B/context/cue",
                          *(np.logaddexp(0, (1-2*y[keep])*v[keep]).mean() for v in (own, base, cue)))
    print("verified", guard, len(raw), "forecasts")
print("mean slope and losses", *np.mean(profiles, axis=0)[[0, 2, 3, 4]])
print("mean rotated losses", *np.mean(rotations, axis=0))
print("mean rotated X alone", *np.mean(fixed_q, axis=0))
