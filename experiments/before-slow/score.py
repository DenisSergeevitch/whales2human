"""Cross-deployment scores on action-time pairs versus isolated singles."""
import csv
from pathlib import Path
import sys
import numpy as np

YEARS = ("2022", "2023", "2024")


def load(root, key="cases", first=False):
    seasons, files, weeks, values = [], [], [], []
    for year in YEARS:
        seen = set()
        with (root/f"{key}-{year}.csv").open() as f:
            for name, week, *v in csv.reader(f):
                if first and name in seen:
                    continue
                seen.add(name)
                seasons.append(year)
                weeks.append(week)
                files.append(name)
                values.append(list(map(float, v)))
    return np.array(seasons), np.array(files), np.array(weeks), np.array(values)


def predict(x, y, training, test):
    assert training.sum() >= 100
    a = x[training]
    avg, sd = a.mean(0), a.std(0)
    z = (x-avg)/np.where(sd < 1e-10, 1, sd)
    b = y[training]
    w = z[training]
    slopes = np.linalg.solve(w.T@w+100*np.eye(w.shape[1]), w.T@(b-b.mean()))
    return np.maximum(b.mean()+z[test]@slopes, 0)


def forecasts(seasons, v):
    pair = v[:, 4].astype(bool)
    issued = []
    assert v.shape[1] == 72
    for j in (0, 1):
        x, y = v[:, 8+32*j:40+32*j], v[:, 6+j]
        p = np.zeros(len(x))
        for yr in YEARS:
            test = seasons == yr
            p[test] = predict(x, y, ~test & ~pair, test)
        issued.append(p)
    return issued


def aggregate(pair, y, p):
    s = np.where(pair, (p-y)**2-(.906*p-y)**2, 0)
    return np.column_stack((s, pair, pair*y, pair*p, ~pair*y, ~pair*p))


def measures(totals):
    saved, n, y, p, a, b = totals.T
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.array([saved/n, y/p-a/b])


def fmt(*v):
    return " ".join(f"{z:.6f}" for z in v)


def describe(pair, y, p):
    actual, base = y[pair], p[pair]
    dot = base@actual/(base@base)
    mse = lambda k, a=actual: np.mean((k*base-a)**2)
    a, b = mse(1), mse(.906)
    adjusted = measures(aggregate(pair, y, p).sum(0))[1]
    shift = mse(1, .8*actual)-mse(.906, .8*actual)
    print(fmt(actual.mean(), base.mean(), a, b, 100*(1-b/a), a-b, dot, mse(dot),
              actual.mean()/base.mean()-1, y[~pair].mean()/p[~pair].mean()-1, adjusted, shift))


def boot(seasons, weeks, values):
    rng = np.random.default_rng(3274)
    draws = np.zeros((10000, 12))
    for yr in YEARS:
        keep = seasons == yr
        unique, ids = np.unique(weeks[keep], return_inverse=True)
        sums = np.zeros((len(unique), 12))
        np.add.at(sums, ids, values[keep])
        chosen = rng.integers(len(unique), size=(10000, len(unique)))
        draws += sums[chosen].sum(1)
    (a, x), (b, z) = measures(draws[:, :6]), measures(draws[:, 6:])
    for name, vec in zip(("saving", "adjusted", "pre_saving", "pre_adjusted", "adjusted_less_pre"),
                         (a, x, b, z, x-z)):
        print(name, np.isfinite(vec).sum(), fmt(*np.nanpercentile(vec, [2.5, 97.5])))


def report(data, bootstrap=False):
    yr, files, weeks, v = data
    pair = v[:, 4].astype(bool)
    linked = v[:, 5].astype(bool)
    issued = forecasts(yr, v)
    print("group singles pairs pair_files pair_dates pair_weeks matched_singles matched_pairs")
    allrows = np.ones(len(yr), bool)
    for name, keep in [("all", allrows)]+[(s, yr == s) for s in YEARS]:
        group = pair & keep
        print(name, (~pair & keep).sum(), group.sum(), len(set(files[group])),
              len({f[:8] for f in files[group]}), len(set(weeks[group])),
              (keep & ~pair & linked).sum(), (group & linked).sum())
    for j, p in enumerate(issued):
        y = v[:, 6+j]
        print(("after", "before")[j], "pair_y p mse updated gain% saving best_factor best_mse pair_bias single_bias adjusted artificial_saving")
        groups = [("all", allrows)]+[(s, yr == s) for s in YEARS]+[("omit"+s, yr != s) for s in YEARS]
        for name, keep in groups:
            print(name, end=" ")
            describe(pair[keep], y[keep], p[keep])
    if bootstrap:
        boot(yr, weeks, np.column_stack([aggregate(pair, v[:, 6+j], p) for j, p in enumerate(issued)]))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for key, first in [("cases", False), ("float", False), ("cases", True)]:
        print(key, "first", first)
        report(load(root, key, first), key == "cases" and not first)
