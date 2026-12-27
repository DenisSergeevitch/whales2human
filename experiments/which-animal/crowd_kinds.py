"""Do sperm whales off Virginia to Florida click faster in company, or do other animals make it? See "Third step" in plan.md.

    python3 crowd_kinds.py count      whales and days by kind and company. No pace
    python3 crowd_kinds.py power      how often the effect would last if as many days of like size were left out at random. No kind but its days
    python3 crowd_kinds.py score

The table is ../crowd-pace/atlantic.csv.gz and the slope that of ../crowd-pace/crowd.py, both unchanged."""
import csv
import gzip
import sys
from collections import Counter

import numpy as np

import which

sys.path.insert(0, str(which.HERE.parent / "crowd-pace"))
import crowd  # noqa: E402

COAST, SETS, SIZES = "Off Virginia to Florida", 1000, (2, 3, 6, 11)                # whales of a day: 1, 2, 3 to 5, 6 to 10, more


def read():
    """log interval, others in the recording, recorder, day, even or not, kind of day, pilot whales marked, called other"""
    rows = list(csv.DictReader(gzip.open(crowd.HERE / "atlantic.csv.gz", "rt")))
    even = [float(r["unevenness"] or "nan") for r in csv.DictReader(gzip.open(crowd.HERE / "atlantic-even.csv.gz", "rt"))]
    c = Counter((r["recorder"], r["recording"]) for r in rows)
    table, out = which.kinds(), []
    for r, e in zip(rows, even, strict=True):
        if r["region"] != COAST:
            continue
        date = r["recording"].split(".")[1][:8]
        day = r["recorder"][:3] + "".join(q for q in r["recorder"][3:] if q.isdigit()) + date
        at = [k for k in table.get((day[:3], date), []) if k["recorder"].endswith(day[3:-8])]
        out.append((np.log(float(r["interval"])), c[r["recorder"], r["recording"]] - 1, r["recorder"], r["recorder"] + r["day"], e, which.kind(day, table) if at else "none",
                    any(float(k["jasco_pilot"] or 0) > 0 for k in at), any(k["kind"] == "other" for k in at)))
    return [np.array(v) for v in zip(*out)]


def size(day):
    d, i, c = np.unique(day, return_inverse=True, return_counts=True)
    return d, i, np.digitize(c, SIZES)


def random_days(unit, day, out, rng):
    """as many days left out in every recorder and class of size, drawn at random"""
    d, i, s = size(day)
    first = np.unique(i, return_index=True)[1]
    cell = np.array([f"{unit[f]} {q}" for f, q in zip(first, s)])
    gone = out[first]
    for _ in range(SETS):
        o = gone.copy()
        for c in np.unique(cell[gone]):
            k = np.flatnonzero(cell == c)
            o[k] = rng.permutation(gone[k])
        yield ~o[i]


def count():
    y, n, unit, day, e, kind, pilot, other = read()
    for k in ("sure", "open", "doubtful", "none"):
        m = kind == k
        print(f"{k:9s} {m.sum():5d} whales on {len(set(day[m])):3d} days, others in the recording: " + ", ".join(f"{a} {((np.minimum(n, 7) == a) & m).sum()}" for a in range(8)))
    print(f"doubtful for JASCO's pilot whales {len(set(day[pilot]))} days, {pilot.sum()} whales; called other {len(set(day[other]))} days, {other.sum()} whales; both {len(set(day[pilot & other]))} days")
    for u in np.unique(unit):
        m = unit == u
        print(f"  {u:12s} {m.sum():5d} whales, doubtful {(m & (kind == 'doubtful')).sum():4d}, no kind {(m & (kind == 'none')).sum():4d}")


def point(y, n, unit):
    """the slope of crowd.py without its interval"""
    x, u = np.log2(1 + n), np.unique(unit, return_inverse=True)[1]
    c = np.bincount(u)
    x, y = x - (np.bincount(u, x) / c)[u], y - (np.bincount(u, y) / c)[u]
    return 100 * np.expm1((x @ y) / (x @ x))


def power():
    y, n, unit, day, e, kind, *_ = read()
    r = np.array([crowd.slope(y[m], n[m], unit[m], day[m], 98.33, 300)[:3] for m, _ in zip(random_days(unit, day, np.isin(kind, ["doubtful"]), np.random.default_rng(1)), range(200))])
    print(f"as many days of like size left out at random, 200 times: {np.median(r[:, 0]):+.1f}% for each doubling (95% of draws {np.percentile(r[:, 0], 2.5):+.2f} to {np.percentile(r[:, 0], 97.5):+.2f}), below 0 as a whole in {(r[:, 2] < 0).mean():.0%}")


def score():
    y, n, unit, day, e, kind, pilot, other = read()
    even = e < 0.10
    t = lambda m: crowd.slope(y[m], n[m], unit[m], day[m], 98.33)
    all_, (a, lo, hi, *_), bad = crowd.say("all days, as published", t(kind != "")), t(kind != "doubtful"), kind == "doubtful"
    crowd.say("PLANNED  without doubtful days", (a, lo, hi, (~bad).sum(), len(set(day[~bad]))))
    print("  ->", "DOES NOT REST ON OTHER ANIMALS" if hi < 0 and a <= all_[0] / 2 else "LEANS ON OTHER ANIMALS")
    r = np.array([point(y[m], n[m], unit[m]) for m in random_days(unit, day, bad, np.random.default_rng(1))])
    print(f"  so weak or weaker after {(r >= a).mean():.3f} of random choices of days of like size in the same recorder, so strong or stronger after {(r <= a).mean():.3f}")
    print("Without a vote")
    crowd.say("  doubtful days alone", t(bad))
    crowd.say("  sure days alone", t(kind == "sure"))
    crowd.say("  without days with JASCO's pilot whales", t(~pilot))
    crowd.say("  without days called other", t(~other))
    crowd.say("  even tracks, all days", t(even))
    crowd.say("  even tracks, without doubtful days", t(even & ~bad))
    for q, name in enumerate(("alone", "with one other", "with 2 to 4", "with 5 or more")):
        m = np.digitize(n, (1, 2, 5)) == q
        print(f"  {name:15s} middle interval on sure days {np.exp(np.median(y[m & (kind == 'sure')])):.3f} s, on doubtful days " + (f"{np.exp(np.median(y[m & bad])):.3f} s ({(m & bad).sum()} whales)" if (m & bad).any() else "none"))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
