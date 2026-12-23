"""T-881. Hide click two in completed four-click codas."""
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HASHES = {
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}


def read(name, path):
    if sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(path)
    rows, counts = [], Counter()
    with path.open(encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["total"] += 1
            if r["nclicks"] != "4":
                continue
            counts["four"] += 1
            if name == "S02":
                try:
                    day = date.fromisoformat(r["date"])
                except ValueError:
                    counts["bad dates"] += 1
                    continue
                key, kind = r["grpvar"], r["coda_type"]
            else:
                day = date(int(r["year"]), int(r["month"]), int(r["day"]))
                key, kind = r["file"], r["codatype"]
            if any(x in ("", "NA", "#N/A") for x in (r["loc"], key, kind)):
                counts["missing"] += 1
                continue
            a, b, c = (Decimal(r["ICI"+str(j)]) for j in range(1, 4))
            assert min(a, b, c) > 0 and all(v.is_finite() for v in (a, b, c))
            if a == b:
                counts["ties"] += 1
                continue
            rows.append(((day.year, r["loc"], day, key), i, int(kind),
                         float(a+b), float(c), 1 if b > a else -1))
    print(name, dict(counts), "usable", len(rows))
    return rows


def score(rows):
    keys, lines, labels, spans, tails, signs = zip(*rows)
    kinds, y = np.array(labels), np.array(signs)
    x = np.log(np.column_stack((spans, tails)))
    years, areas = (np.array(q) for q in list(zip(*keys))[:2])
    for year, area in sorted(set(zip(years, areas))):
        train = (years != year) & (areas != area)
        types = sorted(t for t, n in Counter(kinds[train]).items() if n >= 5)
        pool = train & np.isin(kinds, types)
        if len(types) < 2 or pool.sum() < 25:
            continue
        centers = np.array([np.median(x[train & (kinds == t)], axis=0) for t in types])
        votes = {t: np.sign(y[train & (kinds == t)].sum()) for t in types}
        prior = np.sign(y[train].sum())
        past = (years < year) & (areas == area)
        local = np.sign(y[past].sum()) if past.sum() >= 25 else None
        library, answers = x[pool], y[pool]
        for i in np.flatnonzero((years == year) & (areas == area)):
            t = types[np.argmin(((centers-x[i])**2).sum(axis=1))]
            order = np.argsort(((library-x[i])**2).sum(axis=1), kind="stable")
            direct = np.sign(answers[order[:25]].sum())
            guesses = [votes[t], direct, prior, votes.get(kinds[i]), local]
            yield keys[i], lines[i], [(1+p*y[i])/2 if p is not None else None for p in guesses]


def summarize(rows, cols, label, verbose=False):
    items = [(k, np.array([v[j] for j in cols])) for k, i, v in rows
             if all(v[j] is not None for j in cols)]
    print(label, "calls, units, visits, dates, years", len(items),
          *(len(set(k[:j] for k, v in items)) for j in (4, 3)),
          len(set(k[2] for k, v in items)), len(set(k[0] for k, v in items)))
    for n in (4, 3, 1):
        cells = defaultdict(list)
        for k, value in items:
            cells[k[:n]].append(value)
        items = [(k, np.mean(v, axis=0)) for k, v in sorted(cells.items())]
        if n == 3 and verbose:
            for area in sorted(set(k[1] for k, v in items)):
                scores = defaultdict(list)
                for (year, a, d), v in items:
                    if a == area:
                        scores[year].append(v)
                print("area", area, len(scores), np.mean([np.mean(s, axis=0)
                                                          for s in scores.values()], axis=0))
    if verbose:
        for (yr,), v in items:
            print("year", yr, v)
    matrix = np.array([v for k, v in items])
    print(label, "mean", matrix.mean(axis=0))
    for j in range(1, len(cols)):
        delta = matrix[:, 0]-matrix[:, j]
        means = np.random.default_rng(3881).choice(delta, (9999, len(delta))).mean(axis=1)
        omit = (delta.sum()-delta)/(len(delta)-1)
        print("delta", delta.mean(), "wins", sum(delta > 1e-12),
              "interval", np.quantile(means, [.025, .975]), "omit", omit.min(), omit.max())


if __name__ == "__main__":
    for name, file in zip(HASHES, sys.argv[1:], strict=True):
        rows = read(name, Path(file))
        cases = list(score(rows))
        summarize(cases, [0, 1, 2], "inferred/direct/global", True)
        summarize(cases, [3, 2, 0, 1], "supplied/global/inferred/direct")
        summarize(cases, [0, 4], "inferred/local")
        print("inferred vs direct", Counter((float(v[0]), float(v[1])) for _, _, v in cases))
        print("example misses", [i for _, i, v in cases if v[:2] == [0, 1]][:3])
        print("year counts", dict(sorted(Counter(k[0] for k, i, v in cases).items())))
        top, size = Counter(r[0][:3] for r in rows).most_common(1)[0]
        print("post hoc refit without largest visit", top[:2], size)
        keep = [r for r in rows if r[0][:3] != top]
        summarize(list(score(keep)), [0, 1, 2], "refit")
