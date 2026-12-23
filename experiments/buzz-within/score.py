"""T-547. Split the #339 contrast and test a forecast using earlier data only."""

import argparse
import itertools
import runpy
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


# Same digest checks, 0.1 s clock grid and original minute pairs as T-368.
source = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-direction/score.py"))
EARLY, LATE = source["EARLY"], source["LATE"]
logistic = source["logistic"]


def runs(tag):
    """Index of first row in B's current uninterrupted baseline depth band."""
    valid = tag.base & np.isfinite(tag.z)
    deep = tag.z >= 20
    linked = valid[1:] & valid[:-1] & (deep[1:] == deep[:-1])
    return np.maximum.accumulate(np.where(np.r_[False, linked], 0, np.arange(len(valid))))


def components(cells, rng=None):
    # Sum (X-Xbar)(Y-Ybar) and (X-Xbar)^2 over all cells.
    cross = squares = mixed = 0
    by_run = Counter()
    null = np.zeros(999)
    for key, pairs in cells.items():
        if len(pairs) < 2:
            continue
        x, y = np.array(pairs).T
        n = len(x)
        if x.min() == x.max():
            continue
        mixed += n
        offset = x.sum() * y.sum() / n
        product = x @ y - offset
        cross += product
        squares += x.sum() * (n - x.sum()) / n
        if rng is not None:
            by_run[key[-1]] += product
            # Each rotation is equally likely, including zero.
            hits = np.array([np.roll(x, k) @ y for k in range(n)])
            null += rng.choice(hits, size=len(null)) - offset
    return cross, squares, mixed, by_run, null


def audit(tags, group, members):
    names = ("254a", *members, "255d") if group == "255" else members
    pairs, _, num, den = source["contrast"](tags, names)
    start = {b: runs(tags[b]) for b in names}
    original, within, local = (defaultdict(list) for _ in range(3))
    counts = Counter()
    for (a, j, b, i), xy in sorted(pairs.items()):
        rec = tags[b]
        step = rec.z[i] - rec.z[i-1]
        key = (a, b, *rec.mark[i-2:i], rec.z[i] >= 20, int(step > 10) - int(step < -10))
        first = start[b][i]
        run = (*key, (b, first))
        original[key].append(xy)
        within[run].append(xy)
        local[(*run, (i-first)//5)].append(xy)
        counts[xy] += 1

    n, d, m, *_ = components(original)
    assert np.allclose([n, d], [num, den], rtol=0, atol=1e-9)
    w, v, mixed, contributions, null = components(within, np.random.default_rng(7301))
    h, z, short, *_ = components(local)
    tail = (1 + np.count_nonzero(null >= w - 1e-10)) / 1000
    omitted = [w - x for x in contributions.values()] + [w]
    print("audit", group, "pairs/targets", len(pairs), len({(b, i) for _, _, b, i in pairs}),
          "00/01/10/11", *(counts[x, y] for x in range(2) for y in range(2)))
    print("terms", group, "N D mixed / within / five", n, d, m, w, v, mixed, h, z, short)
    print("split", group, "total within between refit", n/d, w/d, (n-w)/d, w/v if v else None,
          "five", h/d, "rotation tail", tail, "mixed runs", len(contributions),
          "omit N range", min(omitted), max(omitted))
    if group == "241":
        for a in members:
            cells = {k: p for k, p in within.items() if k[0] == a}
            r, s, t, *_ = components(cells)
            u, f, *_ = components({k: p for k, p in original.items() if k[0] == a})
            print("caller", a, "total within refit mixed", u/f, r/f, r/s, t)
        print("largest contribution B/run first row/N",
              *[(b, tags[b].row[i].item(), float(c))
                for (b, i), c in sorted(contributions.items(), key=lambda p: -abs(p[1]))[:3]])
    return np.array([n, d, w, v]), (mixed, w >= n/2, tail <= .05 and min(omitted) > 0)


def complete(tag, end):
    s = slice(end-5, end)
    return (end >= 5 and tag.base[s].all() and np.isfinite(tag.z[s]).all()
            and np.isfinite(tag.stroke[s]).all() and np.isfinite(tag.mark[s]).all())


def trials(tags, members, guard):
    """Yield forecasts keyed by original row names. Use no later A record."""
    examples, excluded = {}, Counter()
    for a, b in itertools.permutations(members, 2):
        donor, rec = tags[a], tags[b]
        for i, t in enumerate(rec.t):
            j = donor.before(t, guard)
            if not complete(rec, i) or not np.isfinite(rec.z[i]):
                excluded["B history"] += 1
            elif rec.z[i] < 20:
                excluded["shallow"] += 1
            elif not complete(donor, j+1) or t - donor.t[j] >= guard + 1200:
                excluded["A history"] += 1
            elif not rec.base[i]:
                excluded["outside baseline"] += 1
            elif not np.isfinite(rec.mark[i]):
                excluded["unknown outcome"] += 1
            else:
                lag = (t - donor.t[j] - 600) / 10
                assert guard <= 10*lag < guard + 600
                rz, rs, rb = rec.z[i-5:i+1], rec.stroke[i-5:i], rec.mark[i-5:i]
                az, ast = donor.z[j-4:j+1], donor.stroke[j-4:j+1]
                ab = donor.mark[j-4:j]
                features = (rz[-1], rz[-1]-rz[-2], rz[-1]-rz[0], rs[-1], rs.mean(),
                            rb[-1], rb[-2], rb.sum(), az[-1], az[-1]-az[-2],
                            az[-1]-az[0], ast[-1], ast.mean(), ab.sum(), ab[-1],
                            abs(rz[-1]-az[-1]), lag)
                key = (b, int(rec.row[i]), a)
                examples[key] = (features, int(donor.mark[j]), int(rec.mark[i]), int(donor.row[j]))
    assert sum(excluded.values()) + len(examples) == (len(members)-1)*sum(len(tags[b].t) for b in members)
    print("screen", *members, guard/10, dict(excluded), "pairs/targets", len(examples),
          len({k[:2] for k in examples}))
    return examples

def weights(data):
    count = Counter(key[:2] for key in data)
    return np.array([1/count[key[:2]] for key in data])


def fit(train, test, columns, target):
    x = np.array([r[0][:columns] for r in train.values()])
    y = np.array([r[target] for r in train.values()])
    wt = weights(train)
    mu = np.average(x, axis=0, weights=wt)
    sd = np.sqrt(np.average((x-mu)**2, axis=0, weights=wt))
    sd[sd < 1e-10] = 1
    design = np.column_stack([np.ones(len(x)), (x-mu)/sd])
    beta = np.zeros(design.shape[1])
    penalty = np.diag([0.] + [10.] * (len(beta)-1))
    for _ in range(50):
        p = logistic(design @ beta)
        gradient = design.T @ (wt * (p-y)) + penalty @ beta
        h = (design.T * (wt * p * (1-p))) @ design + penalty
        change = np.linalg.solve(h, gradient)
        beta -= change
        if abs(change).max() < 1e-10:
            z = np.array([r[0][:columns] for r in test.values()])
            return beta[0] + ((z-mu)/sd) @ beta[1:]
    raise ArithmeticError("Fit did not converge")


def evaluate(all_data, group, guard, details):
    train = {k: r for g in EARLY if g != group for k, r in all_data[g].items()}
    test = all_data[group]
    x, y = np.array([r[1:3] for r in test.values()]).T
    own = fit(train, test, 8, 2)
    base = fit(train, test, 17, 2)
    q = logistic(fit(train, test, 17, 1))
    logits = np.array([own, base, base + np.log(1.5)*(x-q)])
    losses = np.logaddexp(0, logits*(1-2*y))
    wt = weights(test)
    means = np.average(losses, axis=1, weights=wt)
    gain = losses[1] - losses[2]
    quiet = np.array([sum(r[0][5:7]) == 0 for r in test.values()])
    print("forecast", group, guard/10, "B starts after X=0,1",
          *(f"{y[x==k].sum()}/{(x==k).sum()}" for k in (0, 1)),
          "B/context/cue", *means, "wins/ties/losses", (gain>0).sum(), (gain==0).sum(), (gain<0).sum())
    print("prior zeros", group, guard/10, "starts/rows", y[quiet].sum(), quiet.sum(),
          "saved", np.average(gain[quiet], weights=wt[quiet]),
          "lag range", min(r[0][-1] for r in test.values()), max(r[0][-1] for r in test.values()))
    if details:
        for i, ((b, rb, a), (_, xi, yi, ra)) in enumerate(test.items()):
            print("row", group, guard/10, a, ra, b, rb, xi, yi, *logistic(logits[:, i]), q[i], gain[i])
    support = len(y) >= 100 and min(x.sum(), len(x)-x.sum()) >= 20
    return means, dict(zip(test, gain)), support


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--details", action="store_true", help="print each forecast, including misses")
    args = parser.parse_args()
    groups = EARLY if args.dev else EARLY | LATE
    tags = source["read"](args.folder, args.dev)
    audits = {g: audit(tags, g, m) for g, m in groups.items()}
    n, d, w, v = sum(r[0] for r in audits.values())
    print("pooled total within between refit", n/d, w/d, (n-w)/d, w/v)
    if args.details:
        print("fields group guard A row B row X Y own context cue q gain")
    results = {}
    for guard in (300, 900):  # tenths of a second
        data = {g: trials(tags, m, guard) for g, m in groups.items()}
        results[guard] = {g: evaluate(data, g, guard, args.details) for g in groups}
    for g in groups:
        actual, older = (results[k][g][1] for k in (300, 900))
        keys = sorted(actual.keys() & older.keys())
        print("matched", g, len(keys), "gains", *(np.mean([d[k] for k in keys]) for d in (actual, older)))
    if args.dev:
        return

    scores = np.array([results[300][g][0] for g in LATE])
    means = scores.mean(axis=0)
    gain = scores[:, 1] - scores[:, 2]
    omissions = (gain.sum()-gain)/3
    boot = np.mean(list(itertools.product(gain, repeat=4)), axis=1)
    print("equal groups B/context/cue", *means, "saved", gain.mean(),
          "omissions", *omissions, "resamples", *np.quantile(boot, [.025, .975]))
    mixed, half, robust = audits["241"][1]
    focus, actual, supported = results[300]["241"]
    older = results[900]["241"][1]
    common = actual.keys() & older.keys()
    lead = sum(actual[k] - older[k] for k in sorted(common)) > 0
    if mixed < 100 or not supported:
        print("INCONCLUSIVE on coverage")
    elif not half or focus[2] >= focus[1]:
        print("RETIRE")
    elif (robust and focus[2] <= .99*min(focus[:2]) and means[2] <= .99*min(means[:2])
          and (gain > 0).sum() >= 3 and min(omissions) > 0 and lead):
        print("CANDIDATE on reused groups")
    else:
        print("INCONCLUSIVE on controls")


if __name__ == "__main__":
    main()
