"""T-806. Conditional archive forecasts for returning four-digit codes."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, islice
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple
import sys

import openpyxl

SHA = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
TYPES = ("1+1+3", "2+3", "5R1", "5R2", "5R3")


class Mark(NamedTuple):
    key: int
    rec: str
    who: str
    five: bool
    label: str
    seconds: float


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected Results.xlsx as in S82R")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    stream = book["allcodas"].values
    h = next(stream)
    rows, cnt = [], Counter()
    for k, line in enumerate(islice(stream, 4930), 1):
        r = dict(zip(h, line))
        assert r["codaNUM2018"] == k
        d, u, n = r["Date"].date(), r["Unit"], r["nClicks"]
        g = tuple(round((r[f"ICI{i}"] or 0)*1e7) for i in range(1, n))
        if min(g) <= 0:
            continue
        cnt[d, g] += 1
        token = r["ELKI2name"].split()[-1] if n == 5 else ""
        assert token in TYPES + ("", "NOISE") and u and r["REC"]
        rows.append((d, u, g, Mark(k, r["REC"], str(r["IDN"]), n == 5, token, sum(g)/1e7)))
    book.close()
    assert k == 4930
    print("complete, repeated", len(rows), sum(n for n in cnt.values() if n > 1))
    for restore in (False, True):
        data = defaultdict(list)
        for d, u, g, x in rows:
            if len(x.who) == 4 and x.who.isdecimal() and (restore or cnt[d, g] == 1):
                data[d, u].append(x)
        print("restored", restore, "rows, unit-days, codes", sum(map(len, data.values())),
              len(data), len({x.who for v in data.values() for x in v}))
        yield data


def group(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return out


def average(vectors):
    return tuple(map(mean, zip(*vectors)))


def targets(h, rows):
    if h in (1, 4):
        return rows
    return [x for x in rows if x.label in (TYPES if h == 2 else ("1+1+3",))]


def predict(h, hist):
    if h == 1:
        return (mean(x.five for x in hist),)
    if h == 2:
        c = Counter(x.label for x in hist)
        return tuple(c[t]/len(hist) for t in TYPES)
    return (median(x.seconds for x in hist),)


def loss(h, truth, prediction):
    if h == 3:
        return abs(truth.seconds - prediction[0])
    return sum((a-b)**2 for a, b in zip(predict(h, [truth]), prediction))


def date_check(h, dates, units, gains):
    """Paired target-date resampling after review. Hold libraries fixed."""
    from random import Random
    from statistics import quantiles

    daily = [average(v for (day, u), v in units.items() if day == d) for d in dates]
    if h < 4:
        for d, values in zip(dates, daily):
            print(f"H{h} date", d, *(f"{value:.8f}" for value in values))
    else:
        for d, (product, delayed) in zip(dates, daily):
            names = "/".join(sorted(u for day, u in units if day == d))
            print("H4 date", d, names, f"{product:.8f}", f"{delayed:.8f}",
                  f"{product-delayed:.8f}")
        print("H4 positive vs zero, delayed", sum(a > 0 for a, b in daily),
              sum(a > b for a, b in daily), "of", len(daily))
        i = [d.isoformat() for d in dates].index("2005-02-07")
        other = average(daily[:i] + daily[i+1:])
        print("H4 2005-02-07 fraction", daily[i][0]/sum(a for a, b in daily),
              "others", other, "gains", gains(other))

    labels = (("own", "peers", "combined", "equal", "vs_peers", "vs_combined", "vs_equal")
              if h < 4 else ("product", "delayed", "vs_zero", "vs_delayed"))
    rng = Random(80600 + h)
    samples = [[] for label in labels]
    n = len(daily)
    for _ in range(100_000):
        draw = rng.choices(daily, k=n)
        means = tuple(sum(col)/n for col in zip(*draw))
        for series, value in zip(samples, means + gains(means), strict=True):
            series.append(value)
    result = average(daily)
    for name, point, series in zip(labels, result + gains(result), samples, strict=True):
        cuts = quantiles(series, n=40, method="inclusive")
        print("bootstrap", h, name, f"{point:.8f}", f"{cuts[0]:.8f}", f"{cuts[-1]:.8f}")


def score(data, h, check_dates=False):
    history, lag = defaultdict(list), {}
    units, counts, examples = {}, Counter(), []
    for d, u in sorted(data):
        past, now = history[u], targets(h, data[d, u])
        previous = group(past, lambda x: x.who)
        current = group(now, lambda x: x.who)
        scores = []
        if h < 4:
            for who, cases in current.items():
                own = previous[who]
                peers = [x for x in past if x.who != who]
                if min(len(own), len(peers)) < 3:
                    continue
                equal = average(predict(h, v) for v in group(peers, lambda x: x.who).values())
                forecasts = [predict(h, v) for v in (own, peers, past)] + [equal]
                for x in cases:
                    value = tuple(loss(h, x, f) for f in forecasts)
                    examples.append((value[1]-value[0], x.key, value))
                scores.append(average(v for _, _, v in examples[-len(cases):]))
                counts["marks"] += len(cases)
                counts["code-days"] += 1
        else:
            def residual(w, v):
                return predict(1, v)[0] - predict(1, previous[w])[0]

            for rec, rows in group(now, lambda x: x.rec).items():
                errors = {w: residual(w, v) for w, v in group(rows, lambda x: x.who).items()
                          if len(v) >= 2 and (u, w) in lag and len(previous[w]) >= 3}
                pairs = []
                for a, b in combinations(errors, 2):
                    v, w = errors[a], errors[b]
                    delayed = (v*lag[u, b] + w*lag[u, a])/2
                    pairs.append((v*w, delayed))
                    examples.append((v*w-delayed, (rec, a, b), pairs[-1]))
                if pairs:
                    scores.append(average(pairs))
                    counts["pairs"] += len(pairs)
                    counts["recordings"] += 1
            for w, v in current.items():
                if len(v) >= 2 and len(previous[w]) >= 3:
                    lag[u, w] = residual(w, v)
        if scores:
            units[d, u] = average(scores)
        past.extend(now)
    print("H", h, dict(counts), "unit-days", len(units))
    if not units:
        return
    print("lowest/highest advantage", min(examples), max(examples))
    dates = sorted({k[0] for k in units})
    whales = sorted({k[1] for k in units})

    def aggregate(drop_day=None, drop_unit=None):
        groups = group([(d, v) for (d, u), v in units.items()
                        if d != drop_day and u != drop_unit], lambda r: r[0])
        if not groups:
            return ()
        return average(average(v for _, v in z) for z in groups.values())

    def gains(v):
        if h == 4:
            return v[0], v[0]-v[1]
        return tuple((b-v[0])/(b if h == 3 else 1) for b in v[1:])

    result = aggregate()
    margins = ((.01, 0), (.02, 0), (.05, .05), (.01, .01))[h-1]
    print("dates units", len(dates), len(whales), "means", result, "gains", gains(result))
    skips = [gains(aggregate(drop_day=d)) for d in dates if len(dates) > 1]
    print("omit date ranges", [(min(c), max(c)) for c in zip(*skips)])
    for u in whales:
        v = aggregate(drop_unit=u)
        print("omit unit", u, gains(v) if v else "empty")
    print("support", len(dates) >= 6 and len(whales) >= 2,
          "margins", all(a >= b and a > 0 for a, b in zip(gains(result), margins)),
          "deletions", bool(skips) and all(min(v[:2]) > 0 for v in skips))
    if check_dates:
        date_check(h, dates, units, gains)


if __name__ == "__main__":
    for index, dataset in enumerate(load(Path(sys.argv[1]))):
        for task in range(1, 5):
            score(dataset, task, check_dates=(index == 0))
