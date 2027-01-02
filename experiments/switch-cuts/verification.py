"""Independent reconstruction from the T-3891 plan. NumPy, SciPy, Python 3.10+."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
from math import sqrt
from pathlib import Path

import numpy as np
from scipy.special import expit
from scipy.stats import binomtest


def table(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def rows(dialogues, retagged, root):
    data = table(dialogues, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    labels = table(retagged, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    pairs = table(root/"tools/coda-pairs.csv",
                  "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    tags = table(root/"experiments/behaviour-labels/deployments.csv",
                 "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    banned = {int(r[x]) for r in pairs if r["table"] == "dialogues" for x in ("line", "other_line")}
    window = {r["tag"][-4:]: (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in tags}
    starts, spans, vectors, types = (defaultdict(list) for _ in range(4))
    intervals = defaultdict(lambda: defaultdict(list))

    def gaps(r, n):
        return tuple(float(r[f"ICI{i}"] or 0) for i in range(1, n))

    for r in labels:
        tag, n, t, b = r["Tag"].lower(), int(r["nClicks"]), float(r["TsTo"]), int(r["Bout"])
        starts[tag].append((n, t, b))
        intervals[tag][b].append(t)
        if 3 <= n <= 29:
            vectors[n].append(gaps(r, n))
            types[n].append((r["guy_coda_type"], r["decision_tree_coda_type"]))
    for tag in intervals:
        spans[tag] = [(min(ts), max(ts), b) for b, ts in intervals[tag].items()]
    vectors = {n: np.asarray(xs) for n, xs in vectors.items()}
    episodes, retained, kept = defaultdict(set), defaultdict(list), []
    for i, row in enumerate(data, 2):
        rec, n, t = row["REC"], int(row["nClicks"]), float(row["TsTo"])
        tag = rec[:6]
        u = t - (7446.3 if tag == "sw133a" else 0)
        tol = .1 if tag == "sw133a" else .002
        hit = [(k != n, abs(u-v), b) for k, v, b in starts[tag] if abs(u-v) < tol]
        b = min(hit)[2] if hit else min((max(lo-u, u-hi, 0), b) for lo, hi, b in spans[tag])[1]
        episodes[rec].add(b)
        g = gaps(row, n)
        if n < 3 or min(g) <= 0:
            continue
        prior = retained[rec[:5], n]
        if any((other[:6] != tag or (other == rec and abs(t-v) < .5))
               and all(abs(a-z) < .002 for a, z in zip(g, h)) for other, v, h in prior):
            continue
        prior.append((rec, t, g))
        distance = np.max(abs(vectors[n]-g), axis=1)
        j = distance.argmin()
        fallback = "11" if n > 10 else str(n) + ("R" if max(g) < 1.5*min(g) else
            "".join("L" if x > sqrt(max(g)*min(g)) else "s" for x in g))
        values = tuple(x if distance[j] < .002 and x else fallback+"?" for x in types[n][j])
        lo, hi = window[tag[-4:]]
        start = t - (7446.3355 if tag == "sw133a" else 0)
        clean = (i not in banned and min(g) >= .015 and tag[-4:] not in ("091a", "078c", "133b")
                 and lo <= start and start + sum(g) <= hi)
        kept.append((rec, int(row["Whale"]), b, t, values, clean))
    for rec, k, b, t, kinds, clean in kept:
        if k != 1 and len(episodes[rec]) > 1:
            k += 1000*(b+1)
        yield rec, k, t, kinds, clean


def design(data, variant):
    series = defaultdict(list)
    for rec, k, t, kinds, clean in data:
        if variant != "restricted" or clean:
            series[rec, k].append((t, kinds[variant == "tree"]))
    times, rotations, seen, fixed = [], [], set(), []
    for (rec, k), seq in series.items():
        if len(seq) < 4:
            continue
        obs = sorted(seq, key=lambda pair: pair[0])
        v = len(rotations)
        t, labels = map(np.array, zip(*obs))
        assert min(np.diff(t)) > 0
        times.extend((rec, v, j, t[j], t[j+1]) for j in range(len(obs)-1))
        rolls = [np.roll(labels, r) for r in range(len(obs))]
        rotations.append(np.array([x[:-1] != x[1:] for x in rolls]))
        fixed.append(rec not in seen)
        seen.add(rec)
    recs, voices, order, a, b = map(np.array, zip(*times))
    paired = []
    for rec in seen:
        indices = np.where(recs == rec)[0]
        for i, j in combinations(indices, 2):
            if voices[i] != voices[j] and 2*(min(b[i],b[j])-max(a[i],a[j])) > min(b[i]-a[i], b[j]-a[j]):
                paired.append((i, j))
    left, right = np.array(sorted(paired)).T
    return (np.array([r[:5] for r in recs]), voices, np.log(b-a), order < 3,
            rotations, np.array(fixed), left, right)


def evaluate(design, rolls, omit=None):
    days, voice, duration, early, rings, _, i, j = design
    switches = [ring[k] for ring, k in zip(rings, rolls)]
    y = np.concatenate(switches).astype(float)
    counts = np.bincount(voice, weights=y)
    odds = (counts+.5)/(np.bincount(voice)-counts+.5)
    x = np.column_stack([np.ones_like(y), duration, early, np.log(odds[voice])])
    active = (days != omit).astype(float)
    beta = np.zeros(4)
    ridge = .001*np.eye(4)
    for _ in range(12):
        prob = expit(x @ beta)
        hessian = x.T @ ((active*prob*(1-prob))[:, None]*x) + ridge
        beta += np.linalg.solve(hessian, x.T @ (active*(y-prob)) - ridge @ beta)
    prob = expit(x @ beta)
    var = prob*(1-prob)
    keep = active[i] > 0
    err = y - prob
    scale = sqrt(var[i[keep]].mean()*var[j[keep]].mean())
    return (err[i]*err[j])/scale, y[i]*y[j]


def observed(design):
    days, voice, _, _, rings, fixed, i, j = design
    rolls = np.zeros(len(rings), int)
    scores, simultaneous = evaluate(design, rolls)
    print("steps voices shifts pairs both observed", len(days), len(rings), sum(~fixed),
          len(i), int(sum(simultaneous)), scores.mean())
    daily = []
    for d in np.unique(days):
        mask = days[i] == d
        if mask.sum() >= 20:
            daily.append(scores[mask].mean())
        print(d, sum(days==d), mask.sum(), int(sum(simultaneous[mask])),
              scores[mask].mean() if mask.any() else None,
              evaluate(design, rolls, d)[0][~mask].mean(), scores[~mask].mean())
    print("balanced", np.mean(daily))
    return scores.mean()


def shifts(ring, rule):
    if rule == "positive":
        return np.arange(1, len(ring))
    if rule == "all":
        return np.arange(len(ring))
    # Conditioning on the linear count is equivalent to conditioning
    # on the omitted edge, as the circular total is fixed.
    return np.flatnonzero(ring.sum(axis=1) == ring[0].sum())


def controls():
    checked = 0
    for n in range(4, 9):
        for labels in product("01", repeat=n):
            ring = np.asarray([[a != b for a, b in zip(x[:-1], x[1:])]
                               for j in range(n) for x in [labels[-j:]+labels[:-j]]])
            feasible = shifts(ring, "count")
            for j in feasible:
                local = shifts(np.roll(ring, -j, axis=0), "count")
                assert np.array_equal(np.sort((local+j) % n), feasible)
            checked += 1
    print("reindex binary rings", checked)
    ring = np.array([[0, 1, 0], [1, 0, 1]] * 2)
    hit = lambda z: sum(v % 2 == 0 for v in z)
    for rule in ("positive", "all", "count"):
        rejected = 0
        for origin in product(range(4), repeat=4):
            opts = [tuple((j+shifts(np.roll(ring, -j, axis=0), rule)) % 4) for j in origin]
            scores = [hit(x) for x in product(*opts)]
            rejected += 20*sum(t >= hit(origin) for t in scores) <= len(scores)
        print("0011", rule, rejected, "of 256")


def simulate(design, rule, count, rng, anchors=True, by_date=False):
    days, _, _, _, rings, fixed, i, _ = design
    free = np.flatnonzero(~fixed) if anchors else np.arange(len(rings))
    allowed = [shifts(rings[v], rule) for v in free]
    choices = rng.integers(0, list(map(len, allowed)), size=(count, len(free)))
    rolls = np.zeros((count, len(rings)), dtype=int)
    for j, (v, options) in enumerate(zip(free, allowed)):
        rolls[:, v] = options[choices[:, j]]
    obs = evaluate(design, np.zeros(len(rings), int))[0]
    exceed = 0
    masks = {d: days[i] != d for d in np.unique(days)} if by_date else {}
    omitted = dict.fromkeys(masks, 0)
    for draw in rolls:
        change = evaluate(design, draw)[0] - obs
        exceed += int(change.mean() >= -1e-12)
        for d, keep in masks.items():
            omitted[d] += int(change[keep].mean() >= -1e-12)
    ci = binomtest(exceed, count).proportion_ci(method="exact")
    print(rule, "anchored" if anchors else "free", exceed, "of", count,
          "p+", (exceed+1)/(count+1), ci)
    if by_date:
        print("fixed fits omit pairs", {str(k): (v+1)/(count+1) for k, v in omitted.items()})


def compare(d, variant, simulate_null):
    observed(d)
    _, _, _, _, rings, fixed, _, _ = d
    free = [r for r, held in zip(rings, fixed) if not held]
    movable = sum(len(np.unique(r[shifts(r, "count")], axis=0)) > 1 for r in free)
    print("movable", movable, "expected count changes",
          sum((r.sum(axis=1) != r[0].sum()).mean() for r in free))
    if not simulate_null:
        return
    independent = np.random.Generator(np.random.Philox(38912026))
    if variant == "primary":
        simulate(d, "positive", 2000, np.random.default_rng(1))
        simulate(d, "all", 39999, independent, by_date=True)
        simulate(d, "positive", 9999, independent)
        simulate(d, "count", 9999, independent)
        simulate(d, "count", 9999, independent, anchors=False)
    else:
        simulate(d, "all", 9999, independent)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("dialogues", type=Path)
    p.add_argument("retagged", type=Path)
    p.add_argument("--simulate", action="store_true")
    args = p.parse_args()
    controls()
    data = list(rows(args.dialogues, args.retagged, Path.cwd()))
    for variant in ("primary", "tree", "restricted"):
        print(variant)
        compare(design(data, variant), variant, args.simulate)
