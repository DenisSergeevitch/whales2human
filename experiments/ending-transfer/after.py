"""Checks added after both scores were seen. They change no decision. See README.md."""

import argparse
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s19a", "s28v", "s02", "s782m"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    tables = (("S28V Caribbean", second.read_s28v(args.s28v), "loc"),
              ("S02 Pacific", t.read_s02(args.s02), "area"),
              ("S782M Mediterranean", t.read_s782m(args.s782m), "area"))
    for name, target, area in tables:
        d = target["date"]
        year = np.array([x[:4] for x in d])
        place = target["strata"][area]
        print(f"\n== {name}: {len(d)} calls, {len(set(year))} years, {len(set(place))} places")
        show("Learned from other years", d, local(target, year[:, None] == year[None, :]))
        show("Learned from other places", d, local(target, place[:, None] == place[None, :]))
        same = d[:, None] == d[None, :]
        moved = target["x"][np.random.default_rng(t.SEED).permutation(len(d))]
        show("Openings moved inside the table", d, local(target, same, moved))


if __name__ == "__main__":
    main()
