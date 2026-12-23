"""T-1208. Split T-547's forecast error into count and placement within stretches."""

import csv
import itertools
import runpy
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np


parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-within/score.py"))
source = parent["source"]
logistic = parent["logistic"]
BETA = np.log(1.5)
MODELS = "H C D F R".split()


def placement(z, y):
    """Log of the size-k elementary symmetric sum of odds, less observed log weight."""
    k = int(y.sum())
    if k == 0 or k == len(y):
        return np.zeros(z.shape[1])
    log_weight = np.full((k+1, z.shape[1]), -np.inf)
    log_weight[0] = 0
    for row in z:
        log_weight[1:] = np.logaddexp(log_weight[1:], log_weight[:-1] + row)
    return log_weight[k] - y @ z


def self_test():
    y = np.array([1, 0, 1, 0, 0])
    z = np.array([-2., 1., .5, .2, -.9])
    exact = np.log(sum(np.exp(z[i]+z[j]) for i, j in itertools.combinations(range(5), 2)))
    both = np.column_stack([z, z + 40])
    np.testing.assert_allclose(placement(both, y), exact - y @ z, atol=1e-12)
    assert not placement(both, y*0).any() and not placement(both, y*0+1).any()


def forecast_inputs(r, d, i, j, shift):
    """Only completed histories and B's first depth. Mirror T-547's feature order."""
    z, s, m = r.z[i-5:i+1], r.stroke[i-5:i], r.mark[i-5:i]
    a, f, x = d.z[j-4:j+1], d.stroke[j-4:j+1], d.mark[j-4:j+1]
    lag = (r.t[i] - d.t[j] - 600)/10 - shift
    assert 30 <= lag < 90
    return ((z[5], z[5]-z[4], z[5]-z[0], s[4], s.mean(), m[4], m[3], m.sum(),
             a[4], a[4]-a[3], a[4]-a[0], f[4], f.mean(), x[:4].sum(), x[3],
             abs(z[5]-a[4]), lag), int(x[4]))


def sample(tags, members, shift):
    data, metadata, screen = {}, [], Counter()
    complete = parent["complete"]
    for a, b in itertools.permutations(members):
        d, r = tags[a], tags[b]
        previous = -2
        for i, t in enumerate(r.t):
            # Shifting A forward raises the guard on the original table clock.
            guard = 300 + 10*shift
            j = d.before(t, guard)
            if not complete(r, i) or not np.isfinite(r.z[i]):
                screen["B history"] += 1
            elif r.z[i] < 20:
                screen["shallow"] += 1
            elif not complete(d, j+1) or t - d.t[j] >= guard + 1200:
                screen["A history"] += 1
            else:
                features, x = forecast_inputs(r, d, i, j, shift)
                # Hide remaining marks on each timeline, including B's target.
                assert forecast_inputs(replace(r, mark=r.mark[:i]), replace(d, mark=d.mark[:j+1]),
                                       i, j, shift) == (features, x)
                if not r.base[i] or not np.isfinite(r.mark[i]):
                    screen["off mask" if not r.base[i] else "missing", x] += 1
                    continue
                h = r.before(d.t[j] + shift*10, 0)
                assert i-5 <= h < i
                if i != previous+1:
                    first = int(r.row[i])
                previous = i
                key = (b, int(r.row[i]), a)
                data[key] = features, x, int(r.mark[i]), int(d.row[j])
                metadata.append((first, int(r.mark[h])))
    assert sum(screen.values()) + len(data) == sum(len(tags[b].t) for b in members)
    if shift == 0:
        assert data == parent["trials"](tags, members, 300)
    print("screen", shift, *members, dict(screen), "kept", len(data))
    return data, np.array(metadata).T


def blocks(labels):
    cuts = np.flatnonzero(np.any(labels[1:] != labels[:-1], axis=1)) + 1
    return np.split(np.arange(len(labels)), cuts)


def report(group, shift, train, data, metadata, writer):
    first, pre = metadata
    features = np.array([v[0] for v in data.values()])
    x, y, arows = np.array([v[1:] for v in data.values()]).T
    # Row names are unique within this R table.
    runs = blocks(first[:, None])
    reverse = np.concatenate([x[idx][::-1] for idx in runs])
    fit = parent["fit"]
    h = fit(train, data, 8, 2)
    c = fit(train, data, 17, 2)
    q = logistic(fit(train, data, 17, 1))
    update = BETA*(x-q)
    z = np.column_stack([h, c, h+update, c+update, h+BETA*(reverse-q)])
    probs = logistic(z)
    errors = np.logaddexp(0, (1-2*y[:, None])*z)
    misses = (probs >= .5) != y[:, None]
    locators = {}
    for i, (b, rb, a) in enumerate(data):
        writer.writerow([shift, group, a, arows[i], b, rb, first[i], x[i], y[i], q[i],
                         *probs[i], *misses[i].astype(int), pre[i], features[i, -1]])
        locators[b, rb] = arows[i], x[i], int(probs[i, 2] >= .5), probs[i, 2]

    mixed = [u for u in runs if 0 < y[u].sum() < len(u)]
    total = errors.mean(axis=0)
    places = np.array([placement(z[u], y[u]) for u in runs])
    within = places.sum(axis=0)/len(y)
    print("pair", shift, group, "rows/starts/runs/mixed/rows in mixed",
          len(y), y.sum(), len(runs), len(mixed), sum(map(len, mixed)))
    print("ordinary", total, "placement", within, "count", total-within)
    if not shift:
        print("misses", misses.sum(axis=0), "lag", *[f(features[:, -1]) for f in (min, max)])
        for flag in (0, 1):
            which = x == flag
            print("X, rows, pre, target", flag, which.sum(), pre[which].sum(), y[which].sum())
        split = blocks(np.column_stack([first, features[:, 5]]))
        quiet = [u[features[u, 5:7].sum(axis=1) == 0] for u in runs]
        for name, parts in (("previous", split), ("two zeros", quiet)):
            n = sum(map(len, parts))
            score = sum(placement(z[u], y[u]) for u in parts)
            print(name, "rows/mixed/gain", n, sum(0 < y[u].sum() < len(u) for u in parts),
                  (score[0]-score[2])/n if n else None)
        delta = places[:, 0] - places[:, 2]
        for j in (delta.argmin(), delta.argmax()):
            u = runs[j]
            print("extreme run first/n/k/saving", first[u[0]], len(u), y[u].sum(), delta[j])
    return within, total, len(mixed), locators


def main(folder, output):
    self_test()
    tags = source["read"](folder, False)
    train = {k: v for members in parent["EARLY"].values()
             for k, v in parent["trials"](tags, members, 300).items()}
    print("training rows / B minutes", len(train), len({k[:2] for k in train}))
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["shift", "group", "A", "a_row", "B", "b_row", "first", "X", "Y",
                         "q", *MODELS, *["miss_"+m for m in MODELS], "pre", "lag"])
        print("model order", *MODELS)
        gains = []
        for shift in (0, -15, 15):
            results = [report(g, shift, train, *sample(tags, names, shift), writer)
                       for g, names in parent["LATE"].items()]
            within, total, counts, rows = zip(*results)
            w, t = np.mean(within, axis=0), np.mean(total, axis=0)
            print("equal pairs", shift, "ordinary", t, "placement", w, "count", t-w)
            gain = np.array(within)[:, 0] - np.array(within)[:, 2]
            gains.append(gain.mean())
            print("H-D placement by pair / mean", gain, gain.mean())
            here = {k: v for mapping in rows for k, v in mapping.items()}
            if not shift:
                original = here
                support = sum(counts) >= 20 and sum(n > 0 for n in counts) >= 3
                wins = (gain > 0).sum()
                omitted = (gain.sum()-gain)/3
                draws = np.mean(list(itertools.product(gain, repeat=4)), axis=1)
                print("omit", omitted, "resample", np.quantile(draws, [.025, .975]))
                controls = [w[1]-w[3], w[4]-w[2]]
                print("C-F and R-D placement", *controls)
            else:
                common = original.keys() & here.keys()
                print("common/dropped/added, changed A row/X/D choice/D probability", len(common),
                      len(original)-len(common), len(here)-len(common),
                      *(sum(abs(here[k][j]-original[k][j]) > 1e-12 for k in common)
                        for j in range(4)))
    if not support:
        print("Inconclusive on coverage")
    elif gains[0] <= 0 or wins < 3:
        print("Retire")
    elif gains[0] >= .0008 and min(*controls, *omitted, *gains) > 0:
        print("Candidate on reused records")
    else:
        print("Inconclusive on controls")


if __name__ == "__main__":
    np.set_printoptions(precision=9)
    main(*map(Path, sys.argv[1:]))
