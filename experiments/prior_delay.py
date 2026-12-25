"""T-647. Predict the next credited wearer after a paired coda."""
import argparse
from collections import Counter, defaultdict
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

    support = defaultdict(lambda: defaultdict(list))
    for pair, seq in direct.items():
        found = dates[pair[0]]+dates[pair[1]]
        found.pop("unmatched", None)
        day, = found
        count = Counter()
        for j, cue in enumerate(seq):
            # Index both earlier and later links in the current caller's order.
            def ordered(link):
                x, y = rows[link["ra"]], rows[link["rb"]]
                return (x, y) if cue["s"] == 1 else (y, x)

            a, b = ordered(cue)
            def prior(same_record):
                for link in reversed(seq[:j]):
                    if link["s"] == cue["s"]:
                        continue
                    old = ordered(link)
                    if same_record and any(s["rec"] != r["rec"] for s, r in zip(old, (a, b))):
                        continue
                    if all(v["clicks"][-1] < r["t"] <= v["t"]+60
                           for v, r in zip(old, (a, b))):
                        return old, None
                    return None, "old or overlapping B"
                return None, "no B"

            earlier, reason = prior(True)
            if reason:
                count[reason] += 1

            if j+1 == len(seq):
                if not reason:
                    count["last"] += 1
                continue
            u, v = ordered(seq[j+1])
            if not all(r["rec"] == w["rec"] and r["clicks"][-1] < w["t"] <= r["t"]+8
                       for r, w in ((a, u), (b, v))):
                if not reason:
                    count["follow-up"] += 1
                continue
            if any(r["tag"] == m["tag"] and r["t"] < m["t"] < w["t"]
                   for r, w in ((a, u), (b, v)) for m in data):
                if not reason:
                    count["intervening"] += 1
                continue
            ha, hb = history(a), history(b)
            if ha is None or hb is None:
                if not reason:
                    count["depth"] += 1
                continue
            key = tuple(rows[cue[k]]["rec"] for k in ("ra", "rb"))
            for label, before in (("all", None), ("same", earlier), ("across", prior(False)[0])):
                if before or label == "all":
                    support[label][key].append((int(v["wearer"]), before[0]["row"] if before else None,
                                                seq[j+1]["ra"]))
            if reason:
                continue
            x, y = earlier
            count["kept"] += 1
            def lag(k):
                return 1000*((b["clicks"][k]-y["clicks"][k]) -
                             (a["clicks"][k]-x["clicks"][k]))
            features = ha+hb+[b["t"]-y["t"], int(seq[j-1]["s"] != cue["s"]),
                              a["n"], a["clicks"][-1]-a["t"]]
            yield day, (a["tag"], b["tag"]), key, [
                r["row"] for r in (x, y, a, b, u, v)], features, lag(0), lag(-1), int(v["wearer"])
        print(day, screening[pair], count)


    for label, groups in support.items():
        mixed = 0
        for key, group in groups.items():
            y, _, _ = zip(*group)
            mixed += len(set(y)) == 2
            print("support", label, *key, len(y), sum(y))
        targets, prev, after = zip(*(case for group in groups.values() for case in group))
        print(label, "n, B, records, mixed, prior, next", len(targets), sum(targets),
              len(groups), mixed, len(set(prev)-{None}), len(set(after)))


def score(cases, rows):
    dates, pairs, keys, ids, X, start, end, target = zip(*cases)
    X, start, end, target = map(np.asarray, (X, start, end, target))
    days = sorted(set(dates))
    folds = [np.array(dates) == d for d in days]
    if len(days) < 2:
        print("No held-date comparison", Counter(dates))
        return

    def fit(x):
        pred, slope = np.empty(len(x)), []
        for test in folds:
            train = x[~test]
            sd = train.std(0)
            z = (x-train.mean(0))/np.where(sd > 0, sd, 1)
            m = target[~test].mean()
            a = z[~test]
            beta = np.linalg.solve(a.T@a+np.eye(a.shape[1]), a.T@(target[~test]-m))
            pred[test] = np.clip(m+z[test]@beta, 0, 1)
            slope.append(beta[-1])
        return pred, np.array(slope)

    def errors(p):
        return np.array([np.mean((target[t]-p[t])**2) for t in folds])

    base, _ = fit(X)
    full, slopes = fit(np.c_[X, start])
    late, _ = fit(np.c_[X, end])
    gain = errors(base)-errors(full)
    blocks, records = defaultdict(list), defaultdict(list)
    for i, (pair, key) in enumerate(zip(pairs, keys)):
        blocks[pair].append(i)
        records[key].append(i)
        if rows:
            print("case", dates[i], *ids[i], *X[i], start[i], end[i], target[i],
                  base[i], full[i], late[i])
    for d, t in zip(days, folds):
        print(d, "n, B", t.sum(), target[t].sum())
    for name, p in zip(("persist", "alternate", "base", "start", "end"),
                       (np.zeros(len(X)), X[:, 7], base, full, late)):
        print(name, errors(p), errors(p).mean())
    print("slopes", slopes, "gain", gain, gain.mean(), "omit",
          (gain.sum()-gain)/(len(days)-1))
    carry = X[:, 7].copy()
    for key, idx in records.items():
        carry[idx[1:]] = target[idx[:-1]]
        centered = (target[idx]-target[idx].mean()) @ (start[idx]-start[idx].mean())
        print("centered", *key, centered)
        print("record", *key, len(idx), target[idx].sum(), ((target[idx]-base[idx])**2-(target[idx]-full[idx])**2).mean())
    print("carry", errors(carry), errors(carry).mean())
    rng = np.random.default_rng(640)
    null = []
    for _ in range(499):
        shuffled = start.copy()
        for idx in blocks.values():
            if len(idx) > 1:
                shuffled[idx] = np.roll(start[idx], rng.integers(1, len(idx)))
        null.append((errors(base)-errors(fit(np.c_[X, shuffled])[0])).mean())
    print("rotation p95, >=gain", np.quantile(null, .95), sum(null >= gain.mean()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    cases = list(sample(args.root))
    if cases:
        score(cases, args.rows)
