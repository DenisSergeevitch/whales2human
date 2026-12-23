"""T-663. Rank switches against repeats from the same recording."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from statistics import median
from math import floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_range as pr


def sample(root):
    data = pr.read(root)
    dates = pr.dates(root, data)
    links, report, marks = pr.link(data)
    direct, screening = pr.direct(links, marks)
    rows = {r["row"]: r for r in data}
    depth = {tag: pr.load_depth(root, tag) for tag in pr.S06}
    print(len(rows), report)

    def history(r):
        p = depth.get(r["tag"])
        end = r["clicks"][-1]
        k = floor(10*end)
        if p is None or k < 100 or k >= len(p) or not np.isfinite(p[k-100:k+1]).all():
            return None
        count = sum(v["rec"] == r["rec"] and v["wearer"] and
                    end-30 <= v["clicks"][-1] <= end for v in data)
        return [p[k], p[k]-p[k-100], count]

    def ratio(r):
        return r["gaps"][-1]/median(r["gaps"][:-1])

    for pair, seq in direct.items():
        found = dates[pair[0]]+dates[pair[1]]
        found.pop("unmatched", None)
        day, = found
        count = Counter()
        for j, cue in enumerate(seq):
            # Index both links in the current caller's order.
            def ordered(link):
                x, y = rows[link["ra"]], rows[link["rb"]]
                return (x, y) if cue["s"] == 1 else (y, x)

            a, b = ordered(cue)
            if j+1 == len(seq):
                count["last"] += 1
                continue
            u, v = ordered(seq[j+1])
            if not all(r["rec"] == w["rec"] and r["clicks"][-1] < w["t"] <= r["t"]+8
                       for r, w in ((a, u), (b, v))):
                count["follow-up"] += 1
                continue
            if any(r["tag"] == m["tag"] and r["t"] < m["t"] < w["t"]
                   for r, w in ((a, u), (b, v)) for m in data):
                count["intervening"] += 1
                continue
            ha, hb = history(a), history(b)
            if ha is None or hb is None:
                count["depth"] += 1
                continue
            key = tuple(rows[cue[k]]["rec"] for k in ("ra", "rb"))
            past = [link for link in seq[:j]
                    if tuple(rows[link[k]]["rec"] for k in ("ra", "rb")) == key
                    and all(m["t"] < n["t"] for m, n in zip(ordered(link), (a, b)))]
            turn = (int(bool(past)), int(bool(past) and past[-1]["s"] != cue["s"]))
            count["used"] += 1
            features = ha+hb+[a["n"], a["clicks"][-1]-a["t"]]
            yield (day, key, a["tag"], [r["row"] for r in (a, b, u, v)],
                   features, ratio(a), ratio(b), int(v["wearer"]), turn)
        print(day, screening[pair], count)


def ranks(groups, dates, values, target):
    # Each component lists all possible sums of pair wins for one stratum.
    components, observed, totals = [], defaultdict(float), Counter()
    for idx in groups.values():
        n = int(sum(target[idx]))
        if n == 0 or n == len(idx):
            continue
        day = dates[idx[0]]
        totals[day] += n*(len(idx)-n)

        def wins(positive):
            return sum(1 if values[i]-values[j] > 1e-9 else
                       .5 if abs(values[i]-values[j]) <= 1e-9 else 0
                       for i in positive for j in idx if j not in positive)

        observed[day] += wins([i for i in idx if target[i]])
        components.append((day, [wins(c) for c in combinations(idx, n)]))
    if not totals:
        print("no mixed groups")
        return
    def score(parts):
        return sum(w/totals[d] for (d, _), w in zip(components, parts))/len(totals)
    actual = sum(observed[d]/totals[d] for d in totals)/len(totals)
    null = [score(v) for v in product(*(v for _, v in components))]
    print("mixed", len(components), "wins/pairs",
          [(d, observed[d], totals[d]) for d in totals], "mean", actual,
          "at least observed", sum(v >= actual-1e-12 for v in null), "of", len(null),
          "floor", 1/len(null))


def score(cases, rows):
    dates, keys, caller, ids, X, a, b, target, turns = zip(*cases)
    X, a, b, target = map(np.asarray, (X, a, b, target))
    print("B threshold positives, switches, disagreements", sum(b >= 1.5),
          sum(target[b >= 1.5]), sum((a >= 1.5) != (b >= 1.5)))
    for k in (1, 2, 3, 4):
        groups = defaultdict(list)
        for i, key in enumerate(keys):
            groups[(key, caller[i], X[i, 5] > 0, X[i, 6])[:k]].append(i)
        print("level", k, "groups", len(groups))
        ranks(groups, dates, b, target)
        if k == 3:
            for name, values in (("A", a), ("binary", (b >= 1.5).astype(int))):
                print(name)
                ranks(groups, dates, values, target)
            disagreements = 0
            for key, idx in groups.items():
                for i, j in combinations(idx, 2):
                    if target[i] != target[j]:
                        def order(v):
                            return 0 if abs(v[i]-v[j]) <= 1e-9 else np.sign(v[i]-v[j])
                        disagreements += int(order(a) != order(b))
                if np.ptp(target[idx]):
                    print("mixed rows", key, [(ids[i][0], target[i].item()) for i in idx])

            print("rank disagreements", disagreements)

    days = sorted(set(dates))
    folds = [np.array(dates) == d for d in days]
    if len(days) < 2:
        print("No held-date comparison", Counter(dates))
        return

    def fit(x, keep=np.ones(len(X), bool)):
        pred, slope = np.empty(len(x)), []
        for test in folds:
            train = x[keep & ~test]
            sd = train.std(0)
            z = (x-train.mean(0))/np.where(sd > 0, sd, 1)
            m = target[keep & ~test].mean()
            a = z[keep & ~test]
            beta = np.linalg.solve(a.T@a+np.eye(a.shape[1]), a.T@(target[keep & ~test]-m))
            pred[test] = np.clip(m+z[test]@beta, 0, 1)
            slope.append(beta[-1])
        return pred, np.array(slope)

    def errors(p):
        return np.array([np.mean((target[t]-p[t])**2) for t in folds])

    base, _ = fit(X)
    full, slopes = fit(np.c_[X, b])
    gain = errors(base)-errors(full)
    if rows:
        for i, day in enumerate(dates):
            print("case", day, *ids[i], *X[i], a[i], b[i], target[i], base[i], full[i])
    for d, t in zip(days, folds):
        print(d, "n, B", t.sum(), target[t].sum())
    for name, p in (("repeat", np.zeros(len(X))), ("base", base), ("ratio", full)):
        print(name, errors(p), errors(p).mean())
    print("slopes", slopes, "gain", gain, gain.mean(), "omit",
          (gain.sum()-gain)/(len(days)-1))


    # Post-score controls retain the original date splits.
    def refit(keep):
        p, q = fit(X, keep)[0], fit(np.c_[X, b], keep)[0]
        delta = (target-p)**2-(target-q)**2
        return np.mean([delta[t & keep].mean() for t in folds if (t & keep).any()])

    records, direction = defaultdict(list), defaultdict(list)
    for i, key in enumerate(keys):
        records[key].append(i)
        direction[key, caller[i]].append(i)
    avg = b.copy()
    for idx in direction.values():
        avg[idx] = b[idx].mean()
    prevalence = np.empty(len(X))
    for test in folds:
        prevalence[test] = target[~test].mean()
    extra = np.c_[X, turns]
    for name, pred in (("A ratio", fit(np.c_[X, a])[0]),
                       ("block mean", fit(np.c_[X, avg])[0]),
                       ("prevalence", prevalence), ("turn", np.array(turns)[:, 1]),
                       ("extra", fit(extra)[0]), ("extra + B", fit(np.c_[extra, b])[0])):
        print(name, errors(pred), errors(pred).mean())
    print("remove >=1.5", refit(b < 1.5))
    omissions = [(refit(~np.isin(np.arange(len(X)), idx)), key) for key, idx in records.items()]
    print("record omissions", min(omissions), max(omissions))
    rng = np.random.default_rng(663)
    null = []
    for _ in range(999):
        rotated = b.copy()
        for idx in direction.values():
            rotated[idx] = np.roll(b[idx], rng.integers(len(idx)))
        null.append((errors(base)-errors(fit(np.c_[X, rotated])[0])).mean())
    print("rotated median, p95, >= observed", np.quantile(null, [.5, .95]),
          sum(null >= gain.mean()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    cases = list(sample(args.root))
    if cases:
        score(cases, args.rows)
