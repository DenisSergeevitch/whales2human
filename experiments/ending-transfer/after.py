"""Checks added after both scores were seen. They change no decision. See README.md."""

import argparse
from collections import Counter
from pathlib import Path

import numpy as np

import second
import transfer as t


def local(target, banned, x=None):
    r = target["r"]
    x = target["x"] if x is None else x
    return {"local full": t.crps(r[t.nearest(x, x, t.K, banned)], r),
            "local none": t.crps_all(r, r, banned),
            "local tempo": t.crps(r[t.nearest(target["span"], target["span"], t.K, banned)], r)}


def show(label, d, score):
    for base in ("local none", "local tempo"):
        print(t.line(f"{label}, against {base}", t.gain(d, score, "local full", base)))


def same(values):
    return values[:, None] == values[None, :]


def samples(name, target):
    """Eligible calls, and those on dates of 10 or more that enter the date average."""
    dates, count = np.unique(target["date"], return_counts=True)
    print(f"{name}: {len(target['date'])} eligible calls on {len(dates)} dates; "
          f"{int(count[count >= t.MIN_DATE].sum())} calls on {int((count >= t.MIN_DATE).sum())} dates "
          f"enter the date average")


def dates(d, score, show_n=3):
    """Dates where the forecast learned on other dates wins and loses, with the extremes."""
    names, a = t.by_date(d, score["local full"])
    _, b = t.by_date(d, score["local none"])
    size = dict(zip(*np.unique(d, return_counts=True)))
    change = 100 * (1 - a / b)
    print(f"Dates: better on {int((a < b).sum())}, worse on {int((a > b).sum())}, "
          f"median gain {np.median(change):+.1f}%")
    order = np.argsort(change)
    for label, picks in (("worst", order[:show_n]), ("best", order[::-1][:show_n])):
        for i in picks:
            print(f"  {label}: {names[i]}, {size[names[i]]} calls, {a[i]:.4f} against {b[i]:.4f} s, "
                  f"gain {change[i]:+.1f}%")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s19a", "s28v", "s02", "s782m", "s03"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    caribbean, pacific = second.read_s28v(args.s28v), t.read_s02(args.s02)
    tables = (("S28V Caribbean", caribbean, "loc"), ("S02 Pacific", pacific, "area"),
              ("S782M Mediterranean", t.read_s782m(args.s782m), "area"))
    print("== Samples")
    for name, target, _ in tables:
        samples(name, target)
    samples("S03 Galápagos 2023", t.read_s03(args.s03))
    groups = Counter(zip(caribbean["strata"]["place"], caribbean["strata"]["loc"]))
    print("S28V place groups (LocName, eligible calls):",
          {g: {loc: n for (grp, loc), n in sorted(groups.items()) if grp == g}
           for g in sorted({k[0] for k in groups})})
    for name, target, area in tables:
        d = target["date"]
        year = np.array([x[:4] for x in d])
        place = target["strata"][area]
        print(f"\n== {name}: {len(d)} calls, {len(set(year))} years, {len(set(place))} places")
        dates(d, local(target, same(d)))
        show("Learned from other years", d, local(target, same(year)))
        show("Learned from other places (first version: own date not left out)", d,
             local(target, same(place)))
        show("Learned from other places and other dates", d, local(target, same(place) | same(d)))
        moved = target["x"][np.random.default_rng(t.SEED).permutation(len(d))]
        show("Openings moved inside the table", d, local(target, same(d), moved))
    # Pacific clans, after a review comment: known calls never of the same date or place.
    named = pacific["strata"]["clan"] != "#N/A"
    part = t.subset(pacific, named)
    d, clan, place = part["date"], part["strata"]["clan"], part["strata"]["area"]
    away = same(d) | same(place)
    print(f"\n== S02 Pacific, calls with a named clan: {len(d)} calls, {len(set(clan))} clans")
    for label, banned in (("same clan", away | ~same(clan)), ("other clans", away | same(clan)),
                          ("any clan", away)):
        ok = (~banned).sum(axis=1) >= t.K
        with np.errstate(all="ignore"):
            score = {k: v[ok] for k, v in local(part, banned).items()}
        print(f"Other places and dates, {label}: {int(ok.sum())} calls with {t.K} known calls or more")
        show(f"Other places and dates, {label}", d[ok], score)


if __name__ == "__main__":
    main()
