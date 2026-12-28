"""Supplement only. Certify the practical gain threshold on both candidate lists."""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from hashlib import sha256

import certify
import filters
from guard import FLOOR, S, STEP, TOL, shapes
from motion import select
from triples import inventory, key


@cache
def vectors(d):
    # Recheck vertex enumeration independently, then use twice the
    # lengths in integer ticks so every dot product below is exact.
    certify.distinct(d)
    return [certify.integers(a, b) for a, b in shapes(d)[0]]


def lower(arms, w):
    mat = certify.equalities(arms)
    pivots = certify.reduce_rows(mat)
    for digits in (12, 18, 24):
        den, rows = certify.reconstruct(mat, pivots, w, digits)
        low = min(sum(x*y for x, y in zip(row, v))
                  for a, row in zip(arms, rows) for v in vectors(a.d))
        value = Q(low, 2*S*den)
        if value >= Q(10001, 10**8):
            return digits, value
    return None, value


def upper(arms, z, u):
    # All denominators from the binary solver coefficients are powers of two.
    ratios = [float(x).as_integer_ratio() for x in (*z, *u)]
    den = max(d for _, d in ratios)
    coeffs = [x*(den//d) for x, d in ratios]
    weights, eq = coeffs[:len(z)], coeffs[len(z):]
    assert min(weights) >= 0 and sum(weights) > 0
    assert len(eq) == 61+3*14
    mass = sum(weights)
    # The common factor den drops out against the total vertex weight.
    bound, start = 0, 0
    for i, arm in enumerate(arms):
        a = 61+14*i
        local = eq[a:a+14]
        residual = [2*S*(eq[j]+local[0]) + 2*STEP*(15+j)*local[1] for j in range(61)]
        ctrls = [certify.integers(3*S-h*STEP, 3*S+h*STEP) for h in range(5, 16)]
        ctrls.append(certify.integers(arm.p+2*S, arm.p+4*S))
        vertices = vectors(arm.d)
        end = start+len(vertices)
        for mult, row in zip(local[2:]+weights[start:end], ctrls+vertices, strict=True):
            if mult:
                for j, x in enumerate(row):
                    residual[j] += mult*x
        bound += max(map(abs, residual))
        start = end
    assert start == len(weights)
    return Q(bound, 2*S*mass)


def part(calls, rows, label):
    print("Primary audit", label, len(rows), flush=True)
    checked, lower_bounds, upper_bounds = Counter(), [], []
    digest = sha256()
    def verify(ids, m, w, bound, z, u):
        arms = [calls[i] for i in ids]
        if m >= FLOOR:
            digits, value = lower(arms, w)
            if digits is None:
                print("Unverified pass", key(calls, ids), value)
                return
            checked[digits] += 1
            lower_bounds.append(value)
        elif bound < FLOOR:
            value = upper(arms, z, u)
            if value >= Q(1, 10000) or abs(float(value)-bound) > TOL:
                print("Unverified rejection", key(calls, ids), value)
                return
            checked["zero" if value == 0 else "small"] += 1
            upper_bounds.append(value)
        else:
            return
        digest.update(("%d,%d,%d " % key(calls, ids) + str(value)+"\n").encode("ascii"))

    kept = filters.run(calls, rows, "primary", audit=verify)
    complete = sum(checked.values()) == len(rows)
    print("Certified passes at 12 18 24 digits", *(checked[d] for d in (12, 18, 24)))
    print("Exact upper bounds zero, positive below floor", checked["zero"], checked["small"])
    print("Unresolved decisions", len(rows)-sum(checked.values()))
    print("Digest of checked lines and bounds", digest.hexdigest())
    for name, values, extreme in (("Minimum pass", lower_bounds, min),
                                  ("Maximum rejection", upper_bounds, max)):
        if values:
            v = extreme(values)
            print(name, v, f"{float(v):.12g}")
    return kept, complete


def support(calls, kept, label):
    print(label, "qualifying", len(kept))
    if kept:
        select(calls, kept)
    else:
        print("No qualifying triples. Zero distinct calls, dates, groups and disjoint triples.")


def census(calls, links):
    original, rest = inventory(calls, links, complete=True)
    prior, a = part(calls, original, "original")
    more, b = part(calls, rest, "extension")
    print("All primary decisions certified", a and b)
    certify.challenge(calls, more, "primary")
    certify.clipping_limit(calls, more)
    for test in ("all_paces", "half", "arbitrary"):
        alt = filters.run(calls, [r.ids for r in more], test)
        certify.challenge(calls, alt, test)

    total = prior+more
    for label, hits in (("original", prior), ("extension", more), ("union", total)):
        num = sum(1074 in key(calls, r.ids) for r in hits)
        print(label, "passes with, without 1074", num, len(hits)-num)
    without = [r for r in total if 1074 not in key(calls, r.ids)]
    if without:
        best = min(without, key=lambda r: (-r.m, key(calls, r.ids)))
        print("Strongest counterexample", key(calls, best.ids), best.m)
        certify.exact(calls, [best])
    support(calls, total, "Union")
    support(calls, without, "After deleting 1074")
