"""Do the likenesses we found between hunting whales rest on days when other animals clicked? See plan.md.

    python3 which.py count      days and weight of every test by the kind of day. No score
    python3 which.py power      how often a test would stand if as much weight were left out on days drawn at random. Knows no kind but its weight
    python3 which.py score      the tests

days.csv: for every published score its weight and its sum by station-day. Score: all sums over all weights.
kinds.csv: which animals clicked on that day at that place, from #2986 by @lemonleks. With numpy."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DRAWS, WORLDS, SEEDS, SETS = 10000, 4000, 9, 2000


def kinds():
    out = defaultdict(list)
    for r in csv.DictReader(open(HERE / "kinds.csv")):
        out[r["recorder"][:3].lower(), r["day"]].append(r)
    return out


def kind(day, table):
    """doubtful, sure or open. A station-day such as sav50920190417 names its recorder, ble20200113 only the place"""
    rows = [r for r in table.get((day[:3], day[-8:]), []) if r["recorder"].endswith(day[3:-8])]
    share = lambda r, k: float(r[k] or 0)
    if any(r["kind"] == "other" or share(r, "jasco_pilot") > 0 for r in rows):
        return "doubtful"
    return "sure" if any(r["kind"] == "sperm" or share(r, "jasco_sperm") > 0 for r in rows) else "open"


def tests():
    out = defaultdict(list)
    for r in csv.DictReader(open(HERE / "days.csv")):
        out[r["test"]].append((r["station_day"], float(r["weight"]), float(r["sum"])))
    table = kinds()
    for name, rows in out.items():
        yield name, np.array([kind(d, table) for d, *_ in rows]), *np.array([r[1:] for r in rows]).T, -1 if name.startswith("side") else 1


def drawn(w, n, reps=DRAWS):
    k = np.random.default_rng(0).multinomial(len(w), np.full(len(w), 1 / len(w)), size=reps)
    return n.sum() / w.sum(), *np.percentile((k @ n) / (k @ w), [2.5, 97.5])


def factor(w):
    """how much longer the arms must be with few unequal days, the rule of #2716 by @cheack as in ../upright/days.py"""
    light, out = np.minimum(w.mean() / w, 100), []
    light /= light.mean()
    k = np.random.default_rng(6).multinomial(len(w), np.full(len(w), 1 / len(w)), size=2000) * w
    for seed in range(5, 5 + SEEDS):
        rng, worst = np.random.default_rng(seed), 0
        for skewed in (False, True):
            for own in (1, .5, 0):
                e = rng.normal(size=(WORLDS, len(w)))
                if skewed:
                    e = (e * (.4 * e + np.sqrt(.84) * rng.normal(size=e.shape)) - .4) / np.sqrt(1.16)
                e *= np.sqrt(own + (1 - own) * light)
                m, (lo, hi) = e @ w / w.sum(), np.percentile(e @ (k / k.sum(1, keepdims=True)).T, [2.5, 97.5], axis=1)
                worst = max(worst, np.quantile(np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12)), .95))
        out.append(worst)
    return max(1.0, float(np.median(out)))


def random_sets(w, out, rng):
    """as much weight left out, or a little more, on days drawn at random"""
    for _ in range(SETS):
        o = rng.permutation(len(w))
        keep = np.ones(len(w), bool)
        keep[o[:np.searchsorted(np.cumsum(w[o]), out) + 1]] = False
        if keep.sum() >= 3:
            yield keep


def main(what):
    for name, k, w, n, sign in tests():
        if what == "count":
            print(f"{name:58s} " + ", ".join(f"{q} {(k == q).sum()} days {w[k == q].sum() / w.sum():.0%}" for q in ("sure", "open", "doubtful")))
            continue
        for rule, keep in (("without doubtful days", k != "doubtful"), ("sure days only", k == "sure")):
            out = w[~keep].sum()
            if not out:
                continue
            r = [(n[m].sum() / w[m].sum(), sign * np.sort(sign * np.array(drawn(w[m], n[m], 1000)[1:]))[0]) for m in random_sets(w, out, np.random.default_rng(1))]
            s, ends = np.array(r).T
            if what == "power":
                print(f"{name:58s} {rule:22s} leaves out {out / w.sum():4.0%}. On random days instead it would stand in {(sign * ends > 0).mean():.0%}")
                continue
            a, lo, hi = drawn(w[keep], n[keep])
            f, worth = factor(w[keep]), w[keep].sum() ** 2 / (w[keep] ** 2).sum()
            all_, x = n.sum() / w.sum(), (n[~keep].sum() / out)
            print(f"{name:58s} {rule:22s} {a:+.3f} ({lo:+.3f} to {hi:+.3f}), {keep.sum()} days worth {worth:.1f}, widened {a - f * (a - lo):+.3f} to {a + f * (hi - a):+.3f}   all days {all_:+.3f}, those left out {x:+.3f}"
                  f"   as low after random days {(sign * s <= sign * a).mean():.2f}   {'STANDS' if min(sign * lo, sign * hi) > 0 else 'DOES NOT STAND'}{', lost more than half' if sign * a < sign * all_ / 2 else ''}")


if __name__ == "__main__":
    main(sys.argv[1])
