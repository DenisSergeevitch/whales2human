#!/usr/bin/env python3
"""Does the distance to the nearest calls measure timing spread? Made-up calls only.

Reads counts (group, click count, type) from the three tables of T-3550 and writes
knn_sim.json. Rules: knn_plan.md. Needs NumPy. Usage:
  python3 -B knn_sim.py --s02 FILE --s782m FILE --s01 FILE --out knn_sim.json
"""

import os

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")

import argparse
import collections
import csv
import json
import multiprocessing
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score

SEED, SETS, SHUFFLES = 20261227, 100, 199
SPREADS = (0.005, 0.02, 0.035, 0.055)
TRUTHS = {"equal": 0.0, "looser": 0.25}
KS, SHARES, RADII, ASKED = (3, 10, 30), (0.2, 0.5), (0.05, 0.10), 200
DRAWS, SAMPLE, MIN_N, MIN_T = 50, score.RAREFY_K, score.MIN_TYPE_N, score.MIN_COHORT_TYPES
MEASURES = (
    [f"k = {k}" for k in KS]
    + [f"k = {s:.0%} of the type" for s in SHARES]
    + ["samples of 10 in true types"]
    + [f"samples of 10 in regions, radius {r:.2f}" for r in RADII]
)


def square_distances(a, b, d):
    """Squared distance per free direction."""
    out = -2.0 * (a @ b.T)
    out += (a * a).sum(1)[:, None]
    out += (b * b).sum(1)[None, :]
    return np.maximum(out, 0.0, out=out) / d


def kth_nearest(d2, ks):
    """Distance to the k-th nearest other point. The point itself is place 0 in d2."""
    ks = [min(k, d2.shape[1] - 1) for k in ks]
    part = np.partition(d2, sorted(set(ks)), axis=1)
    return [np.sqrt(part[:, k]) for k in ks]


def sample_spread(rng, x, d):
    """Mean over draws of the log root mean square pair distance in 10 calls."""
    pick = np.argpartition(rng.random((DRAWS, len(x))), SAMPLE - 1, axis=1)[:, :SAMPLE]
    y = x[pick]
    return float(np.mean(np.log(2.0 * y.var(axis=1, ddof=1).sum(axis=1) / d)) / 2)


def regions(d2, radius):
    near, free, out = d2 <= radius**2, np.ones(len(d2), bool), []
    counts = near.sum(1)
    while True:
        best = int(np.argmax(np.where(free, counts, 0)))
        took = near[best] & free
        if took.sum() < MIN_N:
            return out
        out.append(np.flatnonzero(took))
        free &= ~took
        counts = counts - near[:, took].sum(1)


def group_points(rng, classes, s, power):
    """For one group: rows (click count, log usage, value) for each measure."""
    rows = {m: [] for m in MEASURES}
    for clicks, sizes in classes:
        d, xs = clicks - 2, []
        for n in sizes:
            noise = rng.standard_normal((n, d + 1)) * s * (n / 100) ** power
            xs.append(rng.dirichlet(np.ones(d + 1)) + noise - noise.mean(1, keepdims=True))
        x = np.concatenate(xs)
        d2, start = square_distances(x, x, d), 0
        for n, own in zip(sizes, xs):
            ks = list(KS) + [max(1, round(q * n)) for q in SHARES]
            asked = d2[start : start + min(n, ASKED)]
            for m, dist in zip(MEASURES, kth_nearest(asked, ks)):
                rows[m].append((clicks, np.log(n), np.log(dist).mean()))
            rows[MEASURES[5]].append((clicks, np.log(n), sample_spread(rng, own, d)))
            start += n
        for m, r in zip(MEASURES[6:], RADII):
            for idx in regions(d2, r):
                rows[m].append((clicks, np.log(len(idx)), sample_spread(rng, x[idx], d)))
    return rows


def partial_rs(rng, rows):
    """Partial correlation, first with the real order, then with shuffled usage."""
    clicks, usage, value = np.array(rows).T
    design = np.column_stack([np.ones(len(clicks)), clicks]) if np.ptp(clicks) else np.ones((len(clicks), 1))
    q = np.linalg.qr(design)[0]
    orders = np.argsort(rng.random((SHUFFLES, len(usage))), axis=1)
    u = np.vstack([usage, usage[orders]])
    u, v = u - (u @ q) @ q.T, value - q @ (q.T @ value)
    return (u @ v) / np.sqrt((u * u).sum(1) * (v @ v))


def one_condition(job):
    groups, i, s, truth = job
    rng = np.random.default_rng([SEED, i])
    got = {m: [] for m in MEASURES}
    for _ in range(SETS):
        per = {m: [] for m in MEASURES}
        for classes in groups.values():
            for m, rows in group_points(rng, classes, s, TRUTHS[truth]).items():
                if len(rows) >= MIN_T:
                    per[m].append(partial_rs(rng, rows))
        for m, rs in per.items():
            if rs:
                mean = np.mean(rs, axis=0)
                p = (1 + np.sum(np.abs(mean[1:]) >= abs(mean[0]))) / (SHUFFLES + 1)
                got[m].append((mean[0], p, len(rs)))
    out = {}
    for m, v in got.items():
        r, p, n = np.array(v).T if v else (np.zeros(0),) * 3
        out[m] = {
            "sets": len(v),
            "mean_groups": round(float(n.mean()), 1) if v else None,
            "mean_r": round(float(r.mean()), 3) if v else None,
            "min_r": round(float(r.min()), 3) if v else None,
            "max_r": round(float(r.max()), 3) if v else None,
            "negative_p05": int(np.sum((p < 0.05) & (r < 0))),
            "positive_p05": int(np.sum((p < 0.05) & (r > 0))),
        }
    return out


def known_answers():
    rng, out = np.random.default_rng([SEED, 999]), {}
    for n in (50, 800):
        means = []
        for _ in range(200):
            a = 2 * np.pi * rng.random(n)
            xy = np.column_stack([np.cos(a), np.sin(a)])
            chord = kth_nearest(square_distances(xy, xy, 1), [10])[0]
            means.append(np.mean(np.arcsin(np.minimum(chord / 2, 1)) / np.pi))
        out[f"circle, n = {n}, k = 10"] = {"exact": 10 / (2 * n), "program": round(float(np.mean(means)), 5)}
    for d in (1, 3, 8):
        squares = []
        for _ in range(50):
            noise = rng.standard_normal((1000, d + 1)) * 0.02
            x = noise - noise.mean(1, keepdims=True)
            squares.append(square_distances(x, x, d)[np.triu_indices(1000, 1)].mean())
        pairs = np.mean(squares) ** 0.5
        out[f"pair distance, s = 0.02, {d} free directions"] = {
            "exact": round(0.02 * 2**0.5, 5),
            "program": round(float(pairs), 5),
        }
    for name, v in out.items():
        assert abs(v["program"] / v["exact"] - 1) < 0.03, name
    return out


def works(res, m):
    ok = True
    for s in SPREADS:
        e, l = res[str(s)]["equal"][m], res[str(s)]["looser"][m]
        ok &= e["sets"] == l["sets"] == SETS and abs(e["mean_r"]) <= 0.10
        ok &= e["negative_p05"] + e["positive_p05"] <= 0.10 * SETS and l["positive_p05"] >= 0.80 * SETS
    return bool(ok)


def named_whales(path):
    """Raw S01 rows with one clear whale number. Counts only."""
    types, dates = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            who, kind = row["IDN"].strip(), row["CodaType"].strip()
            if who.isdigit() and who not in ("0", "9999") and score.is_valid_type(kind):
                types[who][kind] += 1
                dates[who].add(score.parse_s01_date(row["Date"]))
    both = {w: c for w, c in types.items() if min(c["1+1+3"], c["5R1"]) >= 10}
    return {
        "named_whales": len(types),
        "with_10_of_both_1+1+3_and_5R1": len(both),
        "their_counts": [
            {"1+1+3": c["1+1+3"], "5R1": c["5R1"], "dates": len(dates[w] - {None})}
            for w, c in sorted(both.items(), key=lambda x: (-min(x[1]["1+1+3"], x[1]["5R1"]), x[0]))
        ],
        "with_5_types_of_15_calls": sum(sum(n >= MIN_N for n in c.values()) >= MIN_T for c in types.values()),
    }


def main():
    ap = argparse.ArgumentParser()
    for name in ("s02", "s782m", "s01", "out"):
        ap.add_argument(f"--{name}", type=pathlib.Path, required=True)
    args = ap.parse_args()
    groups = {}
    for sid, path, load in (
        ("S02", args.s02, score.load_s02),
        ("S782M", args.s782m, score.load_s782m),
        ("S01", args.s01, score.load_s01),
    ):
        if score.sha256_file(path) != score.EXPECTED_SHAS[sid]:
            raise SystemExit(f"unexpected version of {sid}")
        counts = collections.Counter((c["cohort"], c["nclicks"], c["coda_type"]) for c in load(path)[0])
        for (group, clicks, _), n in counts.items():
            if n >= MIN_N:
                groups.setdefault(group, {}).setdefault(clicks, []).append(n)
    groups = {g: [(c, sorted(v[c], reverse=True)) for c in sorted(v)] for g, v in sorted(groups.items())}

    known = known_answers()
    conditions = [(s, t) for s in SPREADS for t in TRUTHS]
    with multiprocessing.Pool(min(5, os.cpu_count() or 1)) as pool:
        done = pool.map(one_condition, [(groups, i, s, t) for i, (s, t) in enumerate(conditions)], chunksize=1)
    res = {str(s): {} for s in SPREADS}
    for (s, t), r in zip(conditions, done):
        res[str(s)][t] = r
    out = {
        "seed": SEED,
        "sets": SETS,
        "groups": len(groups),
        "types": sum(len(n) for v in groups.values() for _, n in v),
        "calls": sum(sum(n) for v in groups.values() for _, n in v),
        "known_answers": known,
        "results": res,
        "works": {m: works(res, m) for m in MEASURES},
        "single_callers_s01": named_whales(args.s01),
    }
    args.out.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
