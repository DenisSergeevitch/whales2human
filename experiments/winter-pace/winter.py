"""Do hunting whales at station 16 click faster by day in winter too? See plan.md.

  python3 winter.py count   recordings and weeks by day and in the evening. Prints no pace
  python3 winter.py power   the whole rule with the hours of every week turned at random and a difference planted
  python3 winter.py score   once, after the plan is public

Reads the two committed tables of T-4020 (@cheack) in ../pace-hours-canada. Needs numpy.
"""
import csv
import gzip
import hashlib
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

TABLES = Path(__file__).resolve().parent.parent / "pace-hours-canada"
SHA = {"clean-trains.csv.gz": "dc8f888fab2b47df3691eaba3c0afd9d3e32879f94eaafbe6064923749c08203",
       "clear-trains.csv.gz": "a0cbb036d43407d423218cb950f0feb8206fab4b03dd94fc28235656ee8a4fee"}
EAST = {"AMAR384_stn16": -53.27441, "AMAR510_stn16": -53.27477}  # longitudes, from the plan of T-4060
NEAR, FEW = 180.0, 5  # hours (7.5 days) and the fewest other recordings for the usual pace
SUMMER = np.log(0.90)  # the difference of T-4060 at station 16
WEEKS, DRAWS = 10, 4000


def winter(t):
    """15 November to 16 May: no recording of T-4060 lies there."""
    return (t.month, t.day) >= (11, 15) or (t.month, t.day) <= (5, 16)


def load(name):
    """One row for each recording: mean log pace of its trains, and mean log pulse spacing if the table has it."""
    raw = (TABLES / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA[name], name
    files = {}
    for r in csv.DictReader(gzip.decompress(raw).decode().splitlines()):
        if r["recorder"] in EAST and winter(datetime(2015, 1, 1) + timedelta(hours=float(r["hour"]))):
            files.setdefault((r["recorder"], float(r["hour"])), []).append(
                (np.log(float(r["pace"])), np.log(float(r["spacing"])) if "spacing" in r else 0.0))
    keys = sorted(files)
    rec, h = np.array([k[0] for k in keys]), np.array([k[1] for k in keys])
    y, s = np.array([np.mean(files[k], 0) for k in keys]).T
    near = (rec[:, None] == rec[None]) & (abs(h[:, None] - h[None]) <= NEAR)
    np.fill_diagonal(near, False)
    n = near.sum(1)
    ok = n >= FEW
    usual = lambda v: (v - near @ v / np.maximum(n, 1))[ok]
    solar = ((h + np.array([EAST[r] for r in rec]) / 15) % 24)[ok]
    week = np.unique([f"{r} {int(x // 168)}" for r, x in zip(rec[ok], h[ok])], return_inverse=True)[1]
    c = s - s.mean()
    return dict(y=usual(y), size=np.column_stack([usual(c), usual(c ** 2)]), solar=solar, week=week, rec=rec[ok], left_out=int((~ok).sum()))


def sides(solar):
    return (solar >= 6) & (solar < 15), solar >= 18


def contrast(d, y=None, solar=None, size=False, draws=DRAWS, seed=0):
    """Log pace by day less evening, with its 95% interval from draws of whole weeks. size: pulse spacing held fixed by least squares."""
    y, solar = d["y"] if y is None else y, d["solar"] if solar is None else solar
    day, evening = sides(solar)
    X = np.column_stack([day, evening, ~(day | evening), *(d["size"].T if size else ())]).astype(float)
    m, k = d["week"].max() + 1, X.shape[1]
    A, b = np.zeros((m, k, k)), np.zeros((m, k))
    np.add.at(A, d["week"], X[:, :, None] * X[:, None, :])
    np.add.at(b, d["week"], X * y[:, None])

    def fit(w):
        q = np.linalg.pinv(np.tensordot(w, A, 1)) @ np.tensordot(w, b, 1)[..., None]
        return q[..., 0, 0] - q[..., 1, 0]

    w = np.random.default_rng(seed).multinomial(m, np.ones(m) / m, size=draws).astype(float)
    return float(fit(np.ones((1, m)))[0]), np.percentile(fit(w), [2.5, 97.5]), fit(w)


def answer(ci):
    lo, hi = ci
    if hi < 0:
        return "HOLDS IN WINTER" + (", BUT SMALLER THAN 10%" if lo > SUMMER else "")
    if lo > 0:
        return "THE OPPOSITE"
    return "NOT THERE AT THE SIZE OF SUMMER" if lo > SUMMER else "NOT CLEAR"


def percent(v):
    return f"{100 * (np.exp(v) - 1):+.1f}%"


def say(label, r):
    print(f"{label}: {percent(r[0])} ({percent(r[1][0])} to {percent(r[1][1])}), log {r[0]:+.5f} ({r[1][0]:+.5f} to {r[1][1]:+.5f})")


def count(d):
    day, evening = sides(d["solar"])
    wd, we = set(d["week"][day]), set(d["week"][evening])
    print(f"{len(day)} recordings, {d['week'].max() + 1} weeks, {d['left_out']} left out for too few neighbours")
    print(f"by day {day.sum()} in {len(wd)} weeks, evening {evening.sum()} in {len(we)} weeks, {len(wd & we)} weeks with both")
    print("fullest week:", np.bincount(d["week"][day | evening]).max(), "recordings by day or in the evening")
    for r in EAST:
        k = d["rec"] == r
        print(f"  {r}: by day {(day & k).sum()}, evening {(evening & k).sum()}")
    return min(len(wd), len(we)) >= WEEKS


def power(d, size=False, runs=500):
    rng = np.random.default_rng(1)
    for planted in (0, 3, 5, 7, 10, 13):
        out = {}
        for _ in range(runs):
            solar = (d["solar"] + rng.uniform(0, 24, d["week"].max() + 1)[d["week"]]) % 24
            y = d["y"] + np.where(sides(solar)[0], np.log(1 - planted / 100), 0)
            a = answer(contrast(d, y, solar, size, draws=500, seed=rng.integers(2 ** 31))[1])
            out[a] = out.get(a, 0) + 1
        print(f"  {planted}% faster by day:", ", ".join(f"{a.lower()} {100 * n / runs:.0f}%" for a, n in sorted(out.items())))


if __name__ == "__main__":
    step = sys.argv[1]
    every, sized = load("clean-trains.csv.gz"), load("clear-trains.csv.gz")
    if step == "count":
        for label, d in (("MAIN, every clean train", every), ("SIZE, trains with a clear pulse spacing", sized)):
            print(label)
            print("enough weeks:", count(d))
    if step == "power":
        print("MAIN")
        power(every)
        print("SIZE, spacing held fixed")
        power(sized, True)
    if step == "score":
        main = contrast(every)
        say("MAIN  by day less evening", main)
        print("  ->", answer(main[1]))
        raw, held = contrast(sized), contrast(sized, size=True)
        say("SIZE  the same recordings, spacing not used", raw)
        say("SIZE  spacing held fixed", held)
        say("SIZE  the second less the first", (held[0] - raw[0], np.percentile(held[2] - raw[2], [2.5, 97.5])))
        print("\nWithout a vote")
        for r in EAST:
            k = every["rec"] == r
            part = {n: v[k] for n, v in every.items() if n != "left_out"}
            part["week"] = np.unique(part["week"], return_inverse=True)[1]
            say(f"  {r}", contrast(part))
        day, evening = sides(every["solar"])
        k = every["week"] != np.argmax(np.bincount(every["week"][day | evening]))
        part = {n: v[k] for n, v in every.items() if n != "left_out"}
        part["week"] = np.unique(part["week"], return_inverse=True)[1]
        say("  without the fullest week", contrast(part))
        print("  by solar hour:", " ".join(f"{a}-{a + 3}h {percent(every['y'][(every['solar'] >= a) & (every['solar'] < a + 3)].mean())}" for a in range(0, 24, 3)))
