"""Cross-check only the generated arrays. Run: python3 -I -B recount.py DRAW_DIRECTORY"""
from pathlib import Path
import argparse
import csv
import json
import math
import statistics

import numpy as np


ROOT = Path(__file__).resolve().parent
PROBES = (0, 17, 1000, 1999)


def replay(world, stress=0, repeat=None):
    """Reconstruct latent inputs independently, using risks in integer percent."""
    ordinary = repeat is None
    n = 8192 if ordinary else 6144
    key = [29120508, 5 if ordinary else 6, 2 if world == 4 else world,
           stress, 0 if ordinary else repeat + 1]
    rng = np.random.Generator(np.random.PCG64(key))

    def signs():
        return np.array([-1, 1], dtype=int)[rng.integers(2, size=n, dtype='i1')]

    h, env, z = signs(), signs(), signs()
    x, movement, third = (h * np.where(rng.random(n) < f, -1, 1)
                           for f in (.35, .15, .25))
    sent = signs() if world == 9 else h
    arm = np.zeros(n, dtype='i1')
    if not ordinary:
        arm[:] = np.arange(n) % 6
        for row in arm.reshape(-1, 6):
            rng.shuffle(row)
    # Look up the three characteristics of each treatment separately.
    keep = (rng.random(n) >= .10) if stress else np.ones(n, dtype=bool)
    received = sent * np.array([1, 0, 0, -1, 1, 0])[arm] * keep
    train_risk = np.array([16, 0, 0, 16, 20, 0])[arm] * keep
    sound_risk = np.array([16, 0, 0, 16, 20, 16])[arm] * keep
    bump = (train_risk, 11*received, sound_risk, 11*h, -11*h,
            h*(10 + 5*env), 13*movement, 15*third, 11*z,
            10*h + 11*received)[world-1]
    percent = 46 + 8*x + 4*env + bump
    assert np.all((0 <= percent) & (percent <= 100))
    outcome = rng.random(n)*100 < percent
    if ordinary:
        return np.column_stack((x, env, sent, outcome))
    measured = sent
    if stress:
        measured = sent * np.where(rng.random(n) < .05, -1, 1)
        replace = rng.random(n) < .1
        measured[replace] = signs()[replace]
        mismatch = rng.random(n) < .1
        outcome[mismatch] = (rng.random(n) < .46)[mismatch]
    return np.column_stack((arm, measured, received, outcome)).reshape(-1, 6, 4)


def recount(folder, passive):
    assert passive.shape == (10, 8192, 4) and passive.dtype == np.int8
    for i, world in enumerate(passive):
        np.testing.assert_array_equal(world, replay(i+1))
    np.testing.assert_array_equal(passive[1], passive[3])
    print("PASS 10 passive worlds replayed, all 8192 observed rows identical in 2 and 4")
    verdict = json.loads((ROOT / "verdict.json").read_text())
    passive_check(passive, verdict)
    summaries = read_csv("contrasts.csv")
    families = read_csv("decisions.csv")
    assert len(summaries) == len(families) == 20
    assert len(verdict["gates"]) == 2
    for stress in (0, 1):
        hits, false, limits, passed = [], [], [], []
        for world in range(1, 11):
            a = np.load(folder / f'r{world}_{stress}.npy', mmap_mode='r', allow_pickle=False)
            assert a.shape == (2000, 1024, 6, 4) and a.dtype == np.int8
            for i in PROBES:
                np.testing.assert_array_equal(a[i], replay(world, stress, i))
            if world == 4:
                paired = np.load(folder / f'r2_{stress}.npy', mmap_mode='r', allow_pickle=False)
                np.testing.assert_array_equal(a[..., :3], paired[..., :3])
            batches = []
            for start in range(0, 2000, 100):
                arm, sent, received, seen = np.moveaxis(a[start:start+100], -1, 0)
                assert np.all((arm >= 0) & (arm < 6))
                assert np.all(np.bitwise_or.reduce(1 << arm, axis=-1) == 63)
                assert np.all(abs(sent) == 1) and np.all(abs(received) <= 1)
                assert np.all((seen == 0) | (seen == 1))
                nominal = sent * np.array([1, 0, 0, -1, 1, 0], dtype='i1')[arm]
                if stress:
                    assert not np.any((nominal == 0) & (received != 0))
                else:
                    np.testing.assert_array_equal(received, nominal)
                batches.append(block_stats(arm, sent, received, seen))
            raw = np.vstack(batches)
            for i in PROBES:
                np.testing.assert_allclose(raw[i, :12], scalar_stats(a[i]), atol=1e-12, rtol=0)
            key = (world, stress)
            check_summary(raw, summaries[key], world, stress)
            check_decisions(raw, families[key], world, hits, false, limits, passed)
        gate = verdict["gates"][stress]
        assert gate["stress"] == stress and gate["passed"] == all(passed)
        assert gate["min_correct"] == min(hits) and gate["max_null"] == max(false)
        assert abs(gate["largest_union_bound"] - max(limits)) < 1e-12
        print(f"PASS stress={stress}: all 20000 decisions, bounds and gate. "
              f"Min correct={min(hits)}, max null union={max(false)}")
    print("PASS assignments across 20 settings, 80 full repetitions replayed with latent inputs")


def read_csv(name):
    with (ROOT / name).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    data = {(int(r["world"]), int(r.get("stress", 0))): r for r in rows}
    assert len(rows) == len(data)
    return data


def close_values(row, keys, values):
    np.testing.assert_allclose([float(row[k]) for k in keys.split()], values,
                               atol=1e-12, rtol=0)


def passive_check(passive, verdict):
    # Regress on 16 distinct cells weighted by frequency. Conditional information
    # follows from the four joint entropies, without fitting Bernoulli models.
    source = read_csv("observational.csv")
    assert len(source) == len(verdict["passive"]) == 10
    x, e, f, y = np.indices((2, 2, 2, 2)).reshape(4, -1)
    design = np.array([np.ones(16), 2*x-1, 2*e-1, 2*f-1]).T

    def entropy(counts):
        p = counts[counts > 0] / counts.sum()
        return -p @ np.log2(p)

    for w, data in enumerate(passive, 1):
        pos = (data > 0) @ np.array([8, 4, 2, 1])
        a, b = [np.bincount(v, minlength=16) for v in np.split(pos, 2)]

        def gain(train, evaluate):
            def loss(k):
                d = design[:, :k]
                coef = np.linalg.solve((d.T*train) @ d, d.T @ (train*y))
                return np.average((y-d@coef)**2, weights=evaluate)
            return loss(3) - loss(4)

        held = gain(a, b)
        joint = (a+b).reshape(4, 2, 2)
        xf, xy = joint.sum(2), joint.sum(1)
        info = entropy(xf)+entropy(xy)-entropy(joint)-entropy(xf.sum(1))
        rates = joint[:, :, 1]/xf
        match = np.average(rates[:, 1]-rates[:, 0], weights=xf.sum(1))
        row = source[w, 0]
        close_values(row, "linear_gain held_gain conditional_bits matched remain0 remain10 remain20 remain30",
                     [gain(a+b, a+b), held, info, match] +
                     [max(0, abs(match)-i/10) for i in range(4)])
        yes = bool(held > .005)
        assert verdict["passive"][w-1] == dict(predictive=yes, cause="unresolved",
            finding="prediction_only" if yes else "insufficient", rival="common_cause_compatible")
    print("PASS 10 passive comparisons and all passive verdicts")


def block_stats(arm, sent, received, seen):
    # Sum signed weights in the original row order. All arithmetic prior to
    # producing means and SEs is integral, including the two threshold tests.
    n = arm.shape[1]
    oriented = np.array([1, 0, 0, -1, 0, 0], dtype='i1')[arm]*sent
    p2 = (np.array([1, -2, 0, 1, 0, 0], dtype='i1')[arm]*seen).sum(2)
    q2 = (oriented*(2*seen-1)).sum(2)
    first = (oriented*received).sum((1, 2))/n
    assert np.all(abs(first) >= .1)
    estimates, signs, exclusions = [], [], []
    for twice in (p2, q2):
        s = twice.sum(1)
        delta = n*(twice**2).sum(1)-s*s
        width = 6*n-25*abs(s)
        signs.append(np.sign(s)*((delta > 0) & (s*s*(n-1) > 9*delta)))
        exclusions.append((delta > 0) & (width > 0) & (width**2*(n-1) > 5625*delta))
        estimates.extend([s/(2*n), np.sqrt(delta/(n-1))/(2*n)])
    bins = arm + np.arange(len(arm))[:, None, None]*6
    means = np.bincount(bins.ravel(), weights=seen.ravel()).reshape(-1, 6)/n
    return np.column_stack([*estimates, first, estimates[2]/first, means,
                            *signs, exclusions[0] & exclusions[1]])


def scalar_stats(draw):
    # Independent by-block path used for four full repetitions per setting.
    p, q, first, total = [], [], [], [0]*6
    for block in draw.tolist():
        by_arm = {a: (f, r, y) for a, f, r, y in block}
        for a in range(6):
            total[a] += by_arm[a][2]
        f, r, y = by_arm[0]
        g, t, z = by_arm[3]
        p.append((y+z)/2 - by_arm[1][2])
        q.append(f*(y-.5)-g*(z-.5))
        first.append(f*r-g*t)
    avg = statistics.mean
    n = len(draw)
    return [avg(p), statistics.stdev(p)/math.sqrt(n), avg(q), statistics.stdev(q)/math.sqrt(n),
            avg(first), avg(q)/avg(first), *[t/n for t in total]]


def check_summary(data, row, world, stress):
    close_values(row, "P seP Q seQ first_stage wald original mute late inverted louder other",
                 data[:, :12].mean(0))
    # Erasure and outcome replacement each multiply P and Q by .9.
    # Sign noise and replacement further multiply Q by (.95-.05)*.9.
    expected_p = .16 * (.81 if stress else 1) if world in (1, 3) else 0
    expected_q = .22 * (.81**2 if stress else 1) if world in (2, 10) else 0
    for index, target in [(0, expected_p), (2, expected_q), (4, 1.458 if stress else 2)]:
        v = data[:, index]
        assert abs(v.mean()-target) <= 6*v.std(ddof=1)/math.sqrt(len(v)) + 1e-12


def check_tail(n, k, upper, edge, alpha):
    # At the reported confidence endpoint, the one-sided binomial tail is alpha.
    # Use the small count of failures for successful positive controls.
    if not upper:
        k, edge = n-k, 1-edge
    prob = math.fsum(math.comb(n, j)*edge**j*(1-edge)**(n-j) for j in range(k+1))
    assert abs(prob-alpha) < 1e-12


def check_decisions(data, row, world, hits, false, limits, passed):
    n = len(data)
    signs = data[:, 12:14]
    detect = (signs != 0).any(1)
    k = int(detect.sum())
    exclude = int(data[~detect, 14].sum())
    close_values(row, "detects excludes inconclusive", [k, exclude, n-k-exclude])
    for name, active, sign in zip(("P", "Q"), (world in (1, 3), world in (2, 10)), signs.T):
        pos, neg = int((sign > 0).sum()), int((sign < 0).sum())
        close_values(row, f"{name}_plus {name}_minus", [pos, neg])
        edge = float(row[name+"_bound"])
        check_tail(n, pos if active else pos+neg, not active, edge, .05/40)
        if active:
            hits.append(pos)
        passed.append(edge >= .8 if active else edge <= .05)
        assert int(row[name+"_pass"]) == passed[-1]
    if world in range(4, 10):
        edge = float(row["false_union_upper"])
        check_tail(n, k, True, edge, .05/12)
        false.append(k)
        limits.append(edge)
        passed.append(edge <= .05)
        assert int(row["union_pass"]) == passed[-1]
    else:
        assert row["union_pass"] == row["false_union_upper"] == ""


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("folder", type=Path)
    folder = args.parse_args().folder
    passive = np.load(ROOT / 'passive.npy', allow_pickle=False)
    recount(folder, passive)


if __name__ == '__main__':
    main()
