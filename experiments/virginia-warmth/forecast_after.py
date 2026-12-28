#!/usr/bin/env python3
"""Looks after the score of the forecast for the summer of 2018. None of them was foretold, none changes a verdict.

  forecast_after.py                results/forecast-after.txt
  forecast_after.py FIGURE.png     draws the figure (needs matplotlib)

How many sets of gaps there are, and whether they sound at once, is asked in gap_sets.py."""
import csv
import datetime
import sys

import numpy as np

import after
import forecast as f
import warmth


def by_night(v, night): return np.array([v[night == n].mean() for n in np.unique(night)])


UPPER = 0.02         # where this look parts the longer gaps from the others


def cut(s, k): return {n: np.asarray(v)[k] for n, v in s.items()}


def say(tag, s, c, y=None):
    y = s["gap"] if y is None else y; b, e = f.slope(y, c, warmth.season(s), s["night"]); print(f"  {tag}: {after.text(b, e)}, {len(c)} pieces on {len(set(s['night']))} nights")


def level(tag, s, c, line):
    v = by_night(s["gap"] - line - f.SLOPE * (c - f.WARM), s["night"]); print(f"  {tag}: {100 * v.mean():+.1f}%, {np.exp(line + v.mean()):.2f} ms at {f.WARM:.0f} degrees, {len(v)} nights")


def steps():
    """The step of the row in the published table of the summer plan, whose own rule found these rows"""
    return {r["recording"]: float(r["interval"]) for r in csv.DictReader(open(f.HERE.parent / "virginia-summer/results/night.csv")) if r["recorder"] == f.NEW and int(r["row"]) >= f.ROW}


def name(night): return (datetime.date(2018, 7, 1) + datetime.timedelta(int(night))).strftime("%d %B").lstrip("0")


def level_error(v, block=7):
    """Standard error of the mean over the nights from blocks of 7 nights, the middle one of the 7 nights a block can begin with"""
    got = []
    for first in range(block): b = by_night(v, (np.arange(len(v)) + first) // block); got.append(b.std(ddof=1) / np.sqrt(len(b)))
    return np.median(got)


def draw(s, c, line, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    BLUE, INK, SOFT = "#2a78d6", "#1a1a1a", "#666666"
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 11})
    n = s["night"]; day = [datetime.datetime(2018, 7, 2, 5) + datetime.timedelta(int(k)) for k in np.unique(n)]; told = np.exp(by_night(line + f.SLOPE * (c - f.WARM), n)); seen = np.exp(by_night(s["gap"], n))
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.4), width_ratios=(1.5, 1), sharey=True)
    a.fill_between(day, told * (1 - f.FAR), told * (1 + f.FAR), color="#dddddd", lw=0); a.plot(day, told, color=INK, lw=2); a.scatter([datetime.datetime(1970, 1, 1) + datetime.timedelta(float(t)) for t in s["t"]], np.exp(s["gap"]), s=11, color=BLUE, alpha=0.55, lw=0, zorder=3)
    a.set(title="Summer of 2018, every recording with a row of double clicks", ylabel="gap between the two beats, ms"); a.set_xticks([datetime.datetime(2018, m, d) for m, d in ((7, 1), (7, 15), (8, 1), (8, 15), (8, 31))], ["1 July", "15 July", "1 August", "15 August", "31 August"])
    old = f.table(f.OUT / "known-pieces.csv", f.SAME); w = np.interp(old["t"], *after.water(f.OUT)[f.SAME]); x = np.linspace(9.7, 14, 50); y = np.exp(line + f.SLOPE * (x - f.WARM))
    b.fill_between(x, y * (1 - f.FAR), y * (1 + f.FAR), color="#dddddd", lw=0); b.plot(x, y, color=INK, lw=2, label="foretold, and 2% to either side"); b.scatter(by_night(w, old["night"]), np.exp(by_night(old["gap"], old["night"])), s=26, facecolor="none", edgecolor="#999999", label="nights of spring 2019, known before"); b.scatter(by_night(c, n), seen, s=40, color=BLUE, edgecolor="white", lw=0.8, zorder=3, label="nights of summer 2018, measured after")
    b.set(title="The same nights against the temperature", xlabel="temperature at the sea floor, °C"); b.legend(frameon=False, fontsize=9, loc="upper right"); b.tick_params(labelleft=True); plt.tight_layout(); plt.savefig(target, dpi=110)


if __name__ == "__main__":
    s = f.table(f.OUT / "new-pieces.csv", f.NEW, ("07", "09")); series = f.summer_water(); c = np.interp(s["t"], *series); line, _ = f.forecast(); n = s["night"]; long = {r["recording"]: int(r["row"]) for r in csv.DictReader(open(f.OUT / "new-pieces.csv"))}
    if len(sys.argv) > 1: sys.exit(draw(s, c, line, sys.argv[1]))
    early, warm, rows = n < 31, c > np.median(c), np.array([long[r] for r in s["recordings"]]); mean = lambda v: np.array([v[n == i].mean() for i in n])
    print("the change"); say("all", s, c)
    for tag, k in (("the first 31 nights", early), ("the other nights", ~early), (f"water above {np.median(c):.1f} degrees", warm), ("below", ~warm), ("rows of 20 or more", rows >= 20), ("rows of 12 to 14", rows <= 14)): say(tag, cut(s, k), c[k])
    say("inside one night, each night less its mean", s, c - mean(c), s["gap"] - mean(s["gap"])); say("the means of the nights only", s, mean(c), mean(s["gap"]))
    pace = steps(); k = np.array([r in pace for r in s["recordings"]]); say("the step of the row instead of the gap", cut(s, k), c[k], np.log([pace[r] for r in np.array(s["recordings"])[k]]))
    print("the slope with the temperature read some hours too early or too late, % per degree\n  " + ", ".join(f"{h:+d} h {100 * f.slope(s['gap'], np.interp(s['t'] + h / 24, *series), warmth.season(s), n)[0]:.1f}" for h in (-48, -24, -12, -6, -3, -2, -1, 0, 1, 2, 3, 6, 12, 24, 48)))
    print("the level, how far above the foretold line"); level("all", s, c, line)
    for tag, k in (("the first 31 nights", early), ("the other nights", ~early), ("the warmer half", warm), ("the colder half", ~warm), ("rows of 20 or more", rows >= 20)): level(tag, cut(s, k), c[k], line)
    print(f"  one standard error of this level from blocks of 7 nights: {100 * level_error(by_night(s['gap'] - line - f.SLOPE * (c - f.WARM), n)):.1f}%, that of the foretold line not counted")
    e = s["gap"] - line - f.SLOPE * (c - f.WARM); v = by_night(e, n); m = len(v); best = max(range(7, m - 6), key=lambda k: (v[k:].mean() - v[:k].mean()) ** 2 * k * (m - k))
    print(f"the largest step between two nights: before the night of {name(best)}, from {100 * v[:best].mean():+.1f}% to {100 * v[best:].mean():+.1f}% above the foretold line. The nights scatter by {100 * v[:best].std():.1f}% before and {100 * v[best:].std():.1f}% after it")
    for tag, k in ((f"before {name(best)}", n < best), ("from then on", n >= best)): say(f"change {tag}", cut(s, k), c[k]); say("  inside one night", cut(s, k), (c - mean(c))[k], (s["gap"] - mean(s["gap"]))[k])
    print("pieces by how far they lie from the foretold line, %\n  " + " " * 24 + " ".join(f"{b:+4d}" for b in range(-5, 9)))
    for a, b in ((0, best), (best, best + 1), (best + 2, best + 9), (best + 9, m)): h = np.bincount(np.clip(np.round(100 * e[(n >= a) & (n < b)]).astype(int) + 5, 0, 13), minlength=14); print(f"  {name(a) + ' to ' + name(b - 1):24s}" + " ".join(f"{x:4d}" for x in h))
    up = e > UPPER; print("the warm end and the cold end, 1 to 26 July: recordings more than 2% above the line " + ", ".join(f"{(up & k).sum()} of {k.sum()} {w}" for w, k in (("below 11.75 degrees", (n < best) & (c < 11.75)), ("from 11.75 to 12.75", (n < best) & (c >= 11.75) & (c < 12.75)), ("above", (n < best) & (c >= 12.75)))))
    X = warmth.season(s); d = c - f.WARM; both = np.c_[X, up]; b1, e1 = f.slope(s["gap"], c, both, n); print(f"those above 2% and the others each at its own level, hour and date taken out: {after.text(b1, e1)}"); print("  the warm and the cold half in the same way: " + ", ".join(after.text(*f.slope(s["gap"][k], c[k], both[k], n[k])) for k in (warm, ~warm))); bend, eb = f.slope(s["gap"], (c - c.mean()) ** 2, np.c_[X, d], n); print(f"does the line bend? Square of the temperature beside the line: {100 * bend:+.1f}% per degree squared ({100 * (bend - eb):+.1f} to {100 * (bend + eb):+.1f})")
    old = f.table(f.OUT / "known-pieces.csv", f.SAME); w = np.interp(old["t"], *after.water(f.OUT)[f.SAME]); known = old["gap"] - f.SLOPE * (w - f.WARM); new = s["gap"] - f.SLOPE * d
    print(f"the plan takes the spring's level over recordings and the summer's over nights. Both over nights: {100 * (by_night(new, n).mean() - by_night(known, old['night']).mean()):+.2f}%, both over recordings: {100 * (new.mean() - known.mean()):+.2f}%")
    first, second = ({r["recording"]: (int(r["double"]), max(int(r["row"]), 1), float(r["gap"] or 0)) for r in csv.DictReader(open(f.OUT / k))} for k in ("new-pieces.csv", "new-pieces-second.csv")); print(f"the table of the second program: {len(second)} recordings, {sum(first[r] != second[r] for r in first)} with another number of double pulses, row or gap (a row of 0 or 1 click is the same)")
