'''Independent exact-clock and Newton recount for PR #2344.'''
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import math
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np
from scipy.special import expit

Q = Fraction(1, 4)
H = Fraction(1, 2)
DATE = dict(zip(
    ("106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b "
     "091a 091b 097a 100a 100b 115b 134a").split(),
    ("2014-04-16 2014-04-16 2014-04-24 2014-04-24 2014-04-29 2014-04-29 "
     "2015-03-02 2015-03-19 2015-03-19 2015-03-19 2015-03-26 2015-03-31 "
     "2015-03-31 2015-04-01 2015-04-01 2015-04-07 2015-04-10 2015-04-10 "
     "2016-04-24 2016-05-13").split(),
))
EXPECTED = {
    "2014-04-16": (63, .034053, .033158), "2014-04-24": (19, -.044236, -.044236),
    "2014-04-29": (84, .012953, .012953), "2015-03-02": (158, .032923, .032902),
    "2015-03-19": (74, -.008070, -.016125), "2015-03-26": (150, .010217, .009947),
    "2015-03-31": (130, .072165, .072123), "2015-04-01": (78, .097682, .097682),
    "2015-04-07": (9, .043401, .043401), "2015-04-10": (31, .131355, .131355),
    "2016-04-24": (5, .171198, .171198), "2016-05-13": (13, .027771, .027771),
}


def number(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def open_table(path, digest, retagged):
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != digest:
        raise ValueError(f"Unexpected input version: {path.name}")
    scans = defaultdict(list)
    for row in csv.DictReader(blob.decode("utf-8").splitlines()):
        rec = row["REC"]
        if rec[2:6] not in DATE or (retagged and row["Tag"] != rec[:6]):
            continue
        start = number(row["TsTo"])
        if start is not None and start >= 0:
            scans[rec].append((start, row))
    return scans


def end_of(t, row):
    count = number(row["nClicks"])
    if count is None or count.denominator != 1 or not 2 <= count <= 41:
        return None
    intervals = [number(row[f"ICI{i}"]) for i in range(1, int(count))]
    if any(ici is None or ici <= 0 for ici in intervals):
        return None
    return t + sum(intervals)


def classify(scans):
    starts_0, starts_1 = [[s for s, _ in rows] for rows in scans]
    minimum = max(min(starts_0), min(starts_1))
    maximum = min(max(starts_0), max(starts_1))
    unique = []
    for rows in scans:
        counts = Counter(s for s, _ in rows)
        unique.append({s: row for s, row in rows if minimum <= s <= maximum and counts[s] == 1})
    left, right = unique
    roles = {}
    for t, row in left.items():
        label = number(row["Whale"])
        roles[t] = label if label is not None and label.denominator == 1 and label > 0 else None
    focal = {t: number(row["Focal"]) for t, row in right.items()}
    common = sorted(roles.keys() & focal.keys())
    calibration = [t for t in common if focal[t] == 1][:2]
    if len(calibration) != 2:
        return None
    earlier, ready = calibration
    role = roles[earlier]
    if role is None or roles[ready] != role:
        return None
    if any(t <= ready and roles[t] == role and focal[t] == 0 for t in common):
        return None
    time_keys = sorted({t for t in starts_0 + starts_1 if minimum <= t <= maximum})
    counts_0 = Counter(starts_0)
    counts_1 = Counter(starts_1)
    wearer = []
    both_other = []
    other_0, other_1, unknown = [], [], []
    for t in time_keys:
        if counts_0[t] > 1 or counts_1[t] > 1:
            unknown.append(t)
        elif t in roles and t in focal:
            if roles[t] == role and focal[t] == 1:
                wearer.append(t)
            elif roles[t] is not None and roles[t] != role and focal[t] == 0:
                both_other.append(t)
            else:
                unknown.append(t)
        elif t in roles and roles[t] not in (None, role):
            other_0.append(t)
        elif t in focal and focal[t] == 0:
            other_1.append(t)
        else:
            unknown.append(t)
    return ready, wearer, unknown, other_0 + both_other, other_1 + both_other, right


def direct_cue(times, t, shift=Fraction(0)):
    return int(any(s < t and 0 < t-s-shift <= H for s in times))


def extract(s01, s19):
    rows = []
    shifted_gaps = [set() for _ in range(4)]
    shifts = [Fraction(i, 1000) for i in (-50, -25, 25, 50)]
    for rec in sorted(s01.keys() & s19.keys()):
        roles = classify((s01[rec], s19[rec]))
        if roles is None:
            continue
        ready, wearer, unknown, alternate, reference, source = roles
        ends = {t: end_of(t, source[t]) for t in wearer}
        for i in range(1, len(wearer)-1):
            old, p, q = wearer[i-1:i+2]
            if p < ready or ends[p] is None or any(p <= t <= q for t in unknown):
                continue
            origin = ends[p] + Q
            if q <= origin or q-origin > 30:
                continue
            prev = p-ends[old] if ends[old] is not None and old >= ready else None
            if prev is None or not 0 < prev <= 30 or any(old <= t <= p for t in unknown):
                prev = None
            t = origin
            gap_id = (rec, p)
            while t < q:
                age = sum(t-origin >= edge for edge in (H, 1, 2, 4, 8))
                prior_ref = [s for s in reference if s < t]
                prior_alt = [s for s in alternate if s < t]
                prior_self = [s for s in wearer if s < t]
                b_rate = sum(s >= t-60 for s in prior_self)
                a_rate = sum(s >= t-30 for s in prior_ref)
                features = [math.log(float(number(source[p]["nClicks"]))),
                            math.log(float(max(ends[p]-p, Fraction(1, 1000)))),
                            math.log(float(prev)) if prev else 0., int(prev is None),
                            math.log1p(b_rate), math.log1p(a_rate), int(a_rate == 0)]
                ref = direct_cue(reference, t)
                alt = direct_cue(alternate, t)
                assert (ref, alt) == (direct_cue(prior_ref, t), direct_cue(prior_alt, t))
                assert b_rate == sum(t-60 <= s < t for s in wearer)
                assert a_rate == sum(t-30 <= s < t for s in reference)
                for j, shift in enumerate(shifts):
                    bit = direct_cue(reference, t, shift)
                    assert bit == direct_cue(prior_ref, t, shift)
                    if bit != ref:
                        shifted_gaps[j].add(gap_id)
                rows.append((DATE[rec[2:6]], gap_id, age, features, ref, alt, int(q <= t+Q)))
                t += Q
    print("Causal shift changed gaps:", [len(gaps) for gaps in shifted_gaps])
    assert [len(gaps) for gaps in shifted_gaps] == [50, 27, 53, 105]
    return rows


def fit_newton(train, ages, raw, y):
    design_age = ages.copy()
    while True:
        levels = sorted(set(design_age))
        deficient = next((j for j in levels if len(set(y[train & (design_age == j)])) < 2), None)
        if deficient is None:
            break
        if len(levels) < 2:
            raise ValueError("Only one outcome class")
        i = levels.index(deficient)
        dst = levels[i-1] if i else levels[1]
        design_age[design_age == deficient] = dst
    intercepts = np.equal.outer(design_age, sorted(set(design_age)))
    train_raw = raw[train]
    spread = np.sqrt(np.mean((train_raw - train_raw.mean(0))**2, axis=0))
    spread[spread == 0] = 1
    design = np.column_stack((intercepts, (raw - train_raw.mean(0)) / spread))
    x = design[train]
    labels = y[train]
    penalty = np.ones(x.shape[1])
    penalty[:intercepts.shape[1]] = 0
    weights = np.zeros(x.shape[1])
    for _ in range(80):
        eta = x @ weights
        mu = expit(eta)
        gradient = x.T @ (mu - labels) + penalty * weights
        if np.max(np.abs(gradient)) < 1e-8:
            return design @ weights, weights[-1] / spread[-1]
        curvature = x.T @ ((mu*(1-mu))[:, None] * x) + np.diag(penalty)
        direction = np.linalg.solve(curvature, gradient)

        def objective(w):
            u = x @ w
            return np.sum(np.logaddexp(0, u) - labels*u) + .5*np.sum(penalty*w*w)

        current = objective(weights)
        step = 1.
        while objective(weights - step*direction) > current + 1e-10:
            step /= 2
            if step < 1e-8:
                raise ValueError("Newton line search stalled")
        weights -= step*direction
    raise ValueError("Newton fit did not converge")


def recount(rows, banned=None):
    dates = np.array([r[0] for r in rows])
    age = np.array([r[2] for r in rows])
    features = np.array([r[3] for r in rows])
    ref, alt, binary = np.array([r[4:] for r in rows]).T
    full = np.column_stack((features, ref))
    loss = lambda eta: (np.logaddexp(0, eta) - binary*eta) / math.log(2)
    result = {}
    for date in sorted(set(dates) - {banned}):
        train = dates != date
        if banned is not None:
            train &= dates != banned
        base, _ = fit_newton(train, age, features, binary)
        actual, increment = fit_newton(train, age, full, binary)
        new = actual + increment * (alt-ref)
        base_loss = loss(base)
        gaps = defaultdict(lambda: [0., 0.])
        for i, gains in enumerate(zip(base_loss-loss(actual), base_loss-loss(new))):
            if dates[i] == date:
                bucket = gaps[rows[i][1]]
                bucket[0] += gains[0]
                bucket[1] += gains[1]
        result[date] = (len(gaps), *np.mean(list(gaps.values()), axis=0))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s01", type=Path, required=True)
    parser.add_argument("--s19a", type=Path, required=True)
    args = parser.parse_args()
    left = open_table(args.s01, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", False)
    right = open_table(args.s19a, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", True)
    assert direct_cue([H], Fraction(1)) == 1
    assert direct_cue([Fraction(1), Fraction(1001, 1000)], Fraction(1), -Fraction(1, 40)) == 0
    assert direct_cue([Fraction(39, 40)], Fraction(1), Fraction(1, 40)) == 0
    assert Q < Fraction(1, 2) <= Q+Q
    rows = extract(left, right)
    changed = {r[1] for r in rows if r[4] != r[5]}
    assert len(rows) == 13439 and len({r[1] for r in rows}) == 814
    assert len(changed) == 6 and len({DATE[r[0][2:6]] for r in changed}) == 5
    assert len({r[1] for r in rows if r[4]}) == 302
    values = recount(rows)
    assert values.keys() == EXPECTED.keys()
    for date, (n, ref, replaced) in values.items():
        exp_n, exp_ref, exp_replaced = EXPECTED[date]
        print(f"{date} {n:3d} {ref:+.7f} {replaced:+.7f}")
        assert n == exp_n and abs(ref-exp_ref) < .001 and abs(replaced-exp_replaced) < .001
    full = np.mean([r[1:] for r in values.values()], axis=0)
    without = np.mean([r[1:] for r in recount(rows, "2015-03-02").values()], axis=0)
    print(f"S19A / S01: {full[0]:+.7f} / {full[1]:+.7f} bits/gap")
    print(f"Without largest date, refit: {without[0]:+.7f} / {without[1]:+.7f}")
    assert np.max(np.abs(without - [.050889, .049930])) < .001
    print("Recount passed; natural substitution misses the 12-gap gate.")


if __name__ == "__main__":
    main()
