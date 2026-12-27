#!/usr/bin/env python3
"""Asked after the count, without a verdict: could the last click be an echo of the one before it? Then a call without any slowing would look like a right forecast with nothing left.

    python3 echoed.py read KEEP calls.csv echoed.csv      needs what listen.py has read
    python3 echoed.py echoed.csv > echoed.txt

An echo off the surface or off the ground follows every click of a call at the same delay. So we take the last gap of a call as the delay and ask after how many of the up to twelve clicks before
it something else arrives at that delay, within 1 ms. The same with the delay moved by 5 to 25 ms to either side says how many do so by chance.
"""
import collections, csv, pathlib, pickle, sys
import numpy as np

SEAS = dict(gulf="Gulf of Mexico", pacific="Pacific Islands")


def read(keep, calls, out):
    want = {(r["deployment"], r["file"], r["start"]): r for r in csv.DictReader(open(calls)) if r["place"] in ("right", "no forecast")}; o = {}
    for q in sorted(pathlib.Path(keep).glob("*_??.pkl")):
        s = q.stem.split("_")
        for c in pickle.load(open(q, "rb")):
            r = want.get(("_".join(s[:-3]), "_".join(s[-3:-1]), f"{c['t'][0]:.4f}"))
            if r is None or len(c["t"]) != int(r["clicks"]): continue
            t = np.asarray(c["t"]); a = np.asarray(c["around"])[:, 0]; a = a[np.abs(a[:, None] - t).min(1) > 1e-4]; D = t[-1] - t[-2]; near = lambda x: float(np.mean([len(a) > 0 and np.abs(a - u - x).min() <= .001 for u in t[:-2][-12:]]))
            by = [near(D + e) for e in np.r_[-.025:-.004:.002, .005:.026:.002] if D + e > .02]; o[r["sea"], r["deployment"], r["file"], r["start"]] = (r["place"], r["left"], f"{1e3 * D:.1f}", f"{near(D):.3f}", f"{np.mean(by):.3f}", f"{np.mean([x >= .5 for x in by]):.3f}")
    with open(out, "w", newline="") as g: w = csv.writer(g, lineterminator="\n"); w.writerow("sea deployment file start word left last_gap_ms at_this_delay by_chance half_by_chance".split()); w.writerows((*k, *v) for k, v in sorted(o.items()))


def main(table):
    F = collections.defaultdict(list); [F[r["sea"], r["word"], r["left"]].append(r) for r in csv.DictReader(open(table))]; col = lambda Q, c: np.array([float(r[c]) for r in Q])
    for (sea, word, left), Q in sorted(F.items()):
        x = col(Q, "at_this_delay"); print(f"{SEAS[sea]}, {word}{', ' + left + ' left' if left else ''}: {len(Q)} calls. After {100 * x.mean():.1f} of 100 clicks before the last gap something else arrives at that delay, {100 * col(Q, 'by_chance').mean():.1f} by chance. Calls in which this is so after half of the clicks or more: {(x >= .5).sum()}, by chance {col(Q, 'half_by_chance').sum():.1f}")


if __name__ == "__main__": read(*sys.argv[2:5]) if sys.argv[1] == "read" else main(sys.argv[1])
