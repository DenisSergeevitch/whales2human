"""Looked at after both steps, without a vote.

    python3 after.py TRACKS"""
import sys
from pathlib import Path

import numpy as np

import updown
import which

moves = updown.moves


def line(name, w, n):
    a, lo, hi = which.drawn(w, n)
    print(f"  {name:62s} {a:+.3f} ({lo:+.3f} to {hi:+.3f}), {len(w)} days")


table = which.kinds()
only = lambda r, k: bool(r) and any(k(x) for x in r)
for season, names in updown.SEASONS.items():
    files = [f for f in moves.vertical.load([str(Path(sys.argv[1]) / f"{n}.pkl") for n in names.split()]) if len(f["whales"])]
    moves.usual(files)
    rows = moves.pairs(files)
    day, w, n = updown.by_day(rows)
    k = np.array([which.kind(d, table) for d in day])
    print(season)
    print("  days with the largest sums: " + ", ".join(f"{day[i]} {k[i]} {n[i] / n.sum():+.0%}" for i in np.argsort(-abs(n))[:6]))
    at = [[r for r in table.get((d[:3], d[-8:]), []) if r["recorder"].endswith(d[3:-8])] for d in day]
    other = np.array([only(r, lambda x: x["kind"] == "other") for r in at])
    pilot = np.array([only(r, lambda x: float(x["jasco_pilot"] or 0) > 0) for r in at])
    many = np.array([only(r, lambda x: int(x["whales"]) >= 3) for r in at])
    line("without the days that #2986 calls other", w[~other], n[~other])
    line("without the days on which JASCO marks pilot whales", w[~pilot], n[~pilot])
    line("without doubtful days of three or more whales", w[~((k == "doubtful") & many)], n[~((k == "doubtful") & many)])
    for i in np.argsort(-n * (k == "doubtful"))[:3]:
        m = np.arange(len(n)) != i
        line(f"all days but {day[i]}", w[m], n[m])
    # the size of the movements themselves, and the likeness as a share of it: 1 is the same movement whatever its size
    rate = {q: np.concatenate([r[np.isfinite(r)] for f in files if (which.kind(f["day"], table) == "doubtful") == q for r in f["rate"]]) for q in (False, True)}
    print(f"  usual size of a movement up or down (1 is that of all days together): doubtful days {np.sqrt(np.mean(rate[True] ** 2)):.2f}, middle value {np.median(abs(rate[True])):.2f}; "
          f"the others {np.sqrt(np.mean(rate[False] ** 2)):.2f}, {np.median(abs(rate[False])):.2f}")
