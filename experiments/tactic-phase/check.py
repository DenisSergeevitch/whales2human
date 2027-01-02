"""Retrospective buzz labels. No inference about real-time availability."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.special import expit

DSWP = "390cceb2dd5bf21c4d41544200f6036419ca21ff27c7c35ec318c9fbd7cbcc74"
CETI = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"
VEL = "pre_buzz_vertical_velocity_m_s"


def checked(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(path)


def read(path, ceti):
    checked(path, DSWP)
    checked(ceti, CETI)
    with ceti.open(encoding="utf8", newline="") as f:
        headers = set(next(csv.reader(f)))
    with path.open(encoding="utf8", newline="") as f:
        source = csv.DictReader(f)
        shared = headers.intersection(source.fieldnames)
        print("shared fields", *sorted(shared))
        print("unavailable in CETI", *sorted(set(source.fieldnames)-headers))
        assert not {"buzz_type", "buzz_start_s", "buzz_end_s"}.intersection(headers)
        dives = defaultdict(list)
        for r in source:
            dives[r["deployment_id"], r["dive_id"]].append(r)
    assert len(dives) == 243 and len({k[0] for k in dives}) == 34
    assert len({g[0]["individual_id"] for g in dives.values()}) == 20
    out = []
    for key in sorted(dives):
        g = sorted(dives[key], key=lambda r: float(r["buzz_start_s"]))
        times = [float(r["buzz_start_s"]) for r in g]
        assert all(map(math.isfinite, times)) and len(set(times)) == len(g)
        assert len({r["individual_id"] for r in g}) == 1
        out.append(g)
    return out


def agreement(count, size):
    return Fraction(count*(count-1) + (size-count)*(size-count-1), size*(size-1))


def inputs(dives):
    code = {"A": 0, "B": 1, "?": -1}
    z = np.array([code[r["buzz_type"]] for g in dives for r in g])
    assert len(z) == 3686 and sum(z == -1) == 1198
    i = 0
    phase, movable, cells, owners = {}, [], [], set()
    edges, labels, end, covariates = [], [], [], []
    global_mean = Fraction()
    negatives = Counter()
    for g in dives:
        who = g[0]["individual_id"]
        marks = [float(r["buzz_start_s"]) for r in g]
        local = defaultdict(list)
        old = len(edges)
        for j, r in enumerate(g):
            if z[i+j] < 0:
                continue
            key = (j//6, r["vertical_direction_before"] or "missing")
            if j == 0 or j == len(g)-1:
                key = ("fixed", j)
            local[key].append(i+j)
            if j == 0 or z[i+j-1] < 0:
                continue
            edges.append(i+j)
            labels.append(who)
            end.append(j == len(g)-1)
            prev = g[j-1]
            def number(row, field):
                val = float(row[field] or "nan")
                return val if math.isfinite(val) else math.nan
            def gap(k):
                if not k:
                    return math.nan
                pause = marks[k] - number(g[k-1], "buzz_end_s")
                if pause < 0:
                    negatives["current" if k == j else "earlier"] += 1
                return pause
            values = [j, marks[j]-marks[0], gap(j), gap(j-1),
                      sum(t >= marks[j]-120 for t in marks[:j]),
                      number(prev, "buzz_duration_s"), number(prev, "n_clicks"),
                      number(prev, "median_click_rate_hz")]
            covariates.append([math.log1p(max(x, 0)) for x in values] +
                              [number(prev, "avg_depth_m"), number(prev, VEL), number(r, VEL)])
        if len(edges) > old:
            zz = z[i:i+len(g)]
            global_mean += (len(edges)-old)*agreement(int(sum(zz == 1)), int(sum(zz >= 0)))
        for ids in local.values():
            n, b = len(ids), int(z[ids].sum())
            for idx in ids:
                phase[idx] = (len(cells), Fraction(b, n), n, b)
            cells.append(ids)
            if 0 < b < n:
                movable.append(np.array(ids))
                owners.add(who)
        i += len(g)
    edges = np.array(edges)
    pairs = np.bincount(2*z[edges-1]+z[edges], minlength=4)
    assert pairs.tolist() == [535, 375, 383, 359] and round(float(global_mean), 2) == 851.54
    print("AA AB BA BB", *pairs, "agreements", pairs[0]+pairs[-1])
    print("expected dive", f"{float(global_mean):.8f}")
    local_mean = Fraction()
    for idx in edges:
        a, p, n, b = phase[idx-1]
        c, q, _, _ = phase[idx]
        local_mean += agreement(b, n) if a == c else p*q + (1-p)*(1-q)
    print("expected local", local_mean, f"{float(local_mean):.8f}")
    print("typed cells", len(cells), "mixed", len(movable), "positions",
          sum(map(len, movable)), "individuals", len(owners))
    print("negative gap inputs current earlier", negatives["current"], negatives["earlier"])
    x = np.array(covariates)
    print("missing feature counts", *np.isnan(x).sum(axis=0))
    return z, edges, x, np.array(labels), np.array(end), movable, len(owners)


def prepare(x, owners):
    for who in sorted(set(owners)):
        test = owners == who
        train = ~test
        valid = np.isfinite(x)
        xx = np.zeros_like(x)
        for i in range(x.shape[1]):
            sample = x[train & valid[:, i], i]
            if len(sample) and sample.min() != sample.max():
                xx[:, i] = (np.where(valid[:, i], x[:, i], sample.mean()) - sample.mean()) / sample.std()
        # Constant missing indicators can be left in with zero slopes.
        a = np.column_stack([np.ones(len(x)), xx, ~valid])
        yield who, train, test, a


def fit(x, y, train):
    a = x[train]
    b = np.zeros(a.shape[1])
    penalty = np.eye(a.shape[1])
    penalty[0, 0] = 0
    for _ in range(50):
        p = expit(a @ b)
        grad = (p-y[train]) @ a + penalty @ b
        if np.max(abs(grad)) < 1e-9:
            return x[~train] @ b
        b -= np.linalg.solve(a.T @ ((p*(1-p))[:, None]*a) + penalty, grad)
    raise ValueError("No convergence")


def losses(z, e, folds, check=False):
    y = z[e]
    prev = z[e-1]
    for who, train, test, a in folds:
        old = fit(a, y, train)
        new = fit(np.column_stack((a, prev)), y, train)
        if check:
            null = fit(np.column_stack((a, np.zeros(len(prev)))), y, train)
            assert np.max(abs(old-null)) < 1e-9
        losses = [np.mean(np.logaddexp(0, v)-y[test]*v) for v in (old, new)]
        yield who, int(test.sum()), *losses, losses[0]-losses[1]


def report(label, results):
    gain = np.array([r[-1] for r in results])
    print("\n" + label, "individual edges baseline augmented gain gain_without")
    for who, count, a, b, g in results:
        print(who, count, *(f"{x:.9f}" for x in (a, b, g, (gain.sum()-g)/(len(gain)-1))))
    print("overall", sum(r[1] for r in results),
          *(f"{x:.9f}" for x in np.mean([r[2:] for r in results], axis=0)))
    print("positive individuals", sum(gain > 0), "of", len(gain))
    return gain


def main(events, ceti):
    z, e, x, owners, final, cells, support = inputs(read(events, ceti))
    folds = list(prepare(x, owners))
    g = report("primary", list(losses(z, e, folds, True)))
    rest = ~final
    reduced_folds = list(prepare(x[rest], owners[rest]))
    reduced = report("omit final", list(losses(z, e[rest], reduced_folds, True)))
    rng = np.random.Generator(np.random.PCG64(187))
    ref, internal = [], []
    flat = np.concatenate(cells)
    limits = np.cumsum([0] + list(map(len, cells)))[:-1]
    counts = np.add.reduceat(z[flat], limits)
    for _ in range(199):
        trial = z.copy()
        for group in cells:
            trial[group] = rng.permutation(z[group])
        assert np.array_equal(trial < 0, z < 0)
        assert np.array_equal(np.add.reduceat(trial[flat], limits), counts)
        ref.append(np.mean([r[-1] for r in losses(trial, e, folds)]))
        # After review: same shuffles, restricted targets and fresh fits.
        internal.append(np.mean([r[-1] for r in losses(trial, e[rest], reduced_folds)]))
    k = sum(v >= g.mean() for v in ref)
    print("\nshuffled gains min mean max", *(f"{s:.9f}" for s in (min(ref), np.mean(ref), max(ref))))
    print("at least observed", k, "of 199, adjusted fraction", (k+1)/200)
    passed = g.mean() > 0 and g.sum() > g.max() and (g > 0).mean() > .5 and (k+1)/200 <= .05
    print("ABSTAIN" if len(g) < 10 or support < 2 else "PASS" if passed else "FAIL")

    j = sum(v >= reduced.mean() for v in internal)
    print("post hoc omit final: shuffled gains min mean max",
          *(f"{s:.9f}" for s in (min(internal), np.mean(internal), max(internal))))
    print("at least observed", j, "of 199, adjusted fraction", (j+1)/200)
    for label, obs, null, subset in (
        ("all", g, ref, owners), ("omit final", reduced, internal, owners[rest])
    ):
        _, weights = np.unique(subset, return_counts=True)
        print(label, "gain minus own null", f"{obs.mean()-np.mean(null):.9f}",
              "pair-weighted gain", f"{np.average(obs, weights=weights):.9f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path)
    parser.add_argument("ceti", type=Path)
    args = parser.parse_args()
    main(args.events, args.ceti)
