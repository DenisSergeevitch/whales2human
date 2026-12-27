"""Independent geometry, exact reconstruction and challenges to all retained filters."""
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import gcd, lcm

import numpy as np
from scipy.linalg import block_diag

from check import direct, independent
from filters import solve
from guard import K, S, STEP, TOL, shapes
from identity import reason
from triples import key


def abstract():
    # Two choices per arm. Every pair shares a unit vector.
    eye = np.eye(3)
    template = [[0, 1], [1, 2], [0, 2]]
    weights = np.array([[1, 1, -2], [-2, 1, 1], [1, -2, 1]])/4
    assert all(set(a) & set(b) for a, b in combinations(template, 2))
    x = np.tile(eye, 3)
    assert not (x @ weights.ravel()).any()
    assert (np.abs(weights).sum(1) == 1).all()
    f = block_diag(*[eye[v] for v in template])
    assert np.min(f @ weights.ravel()) == .25
    g = block_diag(*[eye[[0, i]] for i in range(3)])
    free = np.ones((3, 3), bool)
    pos, neg = (solve(x, a, free, 1.)[0]+1e-8 for a in (f, g))
    assert abs(pos-.25) < TOL and abs(neg) < TOL
    print("Abstract pairwise overlaps and common control", f"{pos:.5f} {neg:.5f}")


def integers(a, b):
    # Twice the intersection length, in the 10^-16 s lattice.
    assert b-a >= S
    return [min(2*S, max(0, b-a+S-abs(2*k*STEP-a-b))) for k in range(15, 76)]


def equalities(arms):
    # Single-arm homogeneous constraints in integer arithmetic.
    mat = [[int(j % 61 == i) for j in range(183)] for i in range(61)]
    ctrl = [[1]*61, list(range(15, 76))]
    ctrl += [integers(3*S-k*STEP, 3*S+k*STEP) for k in range(5, 16)]
    for j, arm in enumerate(arms):
        for row in ctrl + [integers(arm.p+2*S, arm.p+4*S)]:
            mat.append([0]*(61*j) + row + [0]*(61*(2-j)))
    return mat


def reduce_rows(mat):
    # Keep sparse pivot rows in exact reduced echelon form.
    rows = [{i: Q(x) for i, x in enumerate(line) if x} for line in mat]
    pivots = {}
    for col in range(len(mat[0])):
        pivot = next((r for r in rows if col in r), None)
        if pivot is None:
            continue
        rows.remove(pivot)
        norm = pivot[col]
        pivot = {k: v/norm for k, v in pivot.items()}
        for r in [*rows, *pivots.values()]:
            if col in r:
                mul = r[col]
                for k, v in pivot.items():
                    r[k] = r.get(k, 0) - mul*v
                    if not r[k]:
                        del r[k]
        pivots[col] = pivot
    return pivots


def reconstruct(mat, pivots, w, digits):
    v = [round(Q(float(x)), digits) for x in w.ravel()]
    for i, coefs in pivots.items():
        v[i] = -sum(t*v[j] for j, t in coefs.items() if i != j)
    den = lcm(*(x.denominator for x in v))
    a = [int(den*x) for x in v]
    den = max(den, *(sum(map(abs, a[k:k+61])) for k in range(0, 183, 61)))
    fac = gcd(den, *a)
    den, a = den//fac, [x//fac for x in a]
    assert all(sum(x*y for x, y in zip(a, row)) == 0 for row in mat)
    rows = [a[k:k+61] for k in range(0, 183, 61)]
    assert max(sum(map(abs, row)) for row in rows) <= den
    return den, rows


def exact(calls, kept):
    r = min(kept, key=lambda r: (-r.m, key(calls, r.ids)))
    arms = [calls[i] for i in r.ids]
    print("Top lines", *key(calls, r.ids), "pair reasons",
          *(reason(a, b) for a, b in combinations(arms, 2)))
    mat = equalities(arms)
    pivots = reduce_rows(mat)
    print("Exact rank", len(pivots), "of", len(mat))
    certified = False
    for digits in (12, 18, 24):
        den, rows = reconstruct(mat, pivots, r.w, digits)
        gains = []
        for row, arm in zip(rows, arms):
            gains.append(min(Q(sum(x*y for x, y in zip(row, integers(a, b))), 2*S*den)
                             for a, b in shapes(arm.d)[0]))
        print("Digits", digits, "min", min(gains), f"{float(min(gains)):.12g}")
        if min(gains) > 0 and not certified:
            text = str(den)+"\n"+"".join(" ".join(map(str, row))+"\n" for row in rows)
            print("Integer witness SHA-256", sha256(text.encode("ascii")).hexdigest())
            print("Common denominator", den)
            for call, row, gain in zip(arms, rows, gains):
                print("Line", call.line, "gain", gain, "mass", sum(map(abs, row)))
            certified = True
    print("Positive rational certificate", certified)
    return certified


@cache
def distinct(d):
    h = independent(d)  # Generic determinants and center distances, pinned #3381.
    assert np.max(abs(h-shapes(d)[1])) < TOL
    return h


def challenge(calls, kept, test):
    rng = np.random.default_rng(3381)
    noise = np.random.default_rng(3382)
    err = np.zeros(4)
    n = 100
    for r in kept:
        arms = [calls[i] for i in r.ids]
        common = noise.normal(size=(n, len(K)))
        residual = np.zeros(n)
        minima = []
        for w, arm in zip(r.w, arms):
            u = w - .5*np.maximum(0., w) if test == "half" else w
            h = distinct(arm.d)
            minima.append(min(h @ u))
            widths = rng.uniform(1., 3., n)
            offsets = rng.uniform(-.15, .15, n)
            random = direct(3+arm.d/S+offsets, widths)
            err[1] = max(err[1], r.m - min(random @ u))
            # Independent constant, trend, continuous onset width and pace terms.
            level, slope, amp = noise.normal(size=(3, n, 1))
            profile = common + level + slope*K + amp*direct(3., np.linspace(1., 3., n))
            for pace in arms if test == "all_paces" else [arm]:
                profile += noise.normal(size=(n, 1))*direct(3+pace.p/S, 2)
            residual += profile @ w
            if test == "arbitrary":
                support = abs(np.arange(15, 76)*STEP - 3*S - arm.d) < 215*S//100
                err[3] = max(err[3], max(-w[support]))
        err[0] = max(err[0], abs(min(minima)-(r.m+1e-8)))
        err[2] = max(err[2], max(abs(residual)))
    print(test, len(kept)*n*3, "interior shapes. Max vertex, shortfall, nuisance, sign errors",
          *(f"{v:.3g}" for v in err))
    assert np.all(err <= TOL)


def clipping_limit(calls, kept):
    counts = [0, 0, 0]
    ticks = np.arange(15, 76)*STEP
    for r in kept:
        arms = [calls[i] for i in r.ids]
        d = [a.d for a in arms]
        radius = 215*S//100
        if max(d)-min(d) <= 13*S//10:
            pulse = abs(ticks-3*S-min(d)-15*S//100) < S
            assert all(np.all(abs(ticks[pulse]-3*S-x) < radius) for x in d)
            counts[0] += 1
        elif any(abs(a.d-a.p) <= 65*S//100 for a in arms):
            a = min(arms, key=lambda a: abs(a.d-a.p))
            delta = max(-15*S//100, min(15*S//100, a.p-a.d))
            pace = abs(ticks-3*S-a.p) < 3*S//2
            pulse = abs(ticks-3*S-a.d-delta) < S
            assert np.all(abs(ticks[pace]-3*S-a.d) < radius) and np.all(pace[pulse])
            counts[1] += 1
        else:
            counts[2] += 1
    print("Arbitrary clipping exact exclusions by range then pace, unresolved", *counts)
