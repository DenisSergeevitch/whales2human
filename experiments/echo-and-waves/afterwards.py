#!/usr/bin/env python3
"""What we looked at after the test, without a vote: the weather of other hours and days, what explains what, and the mean echo on calm and on rough days.

    python3 afterwards.py > afterwards.txt                 waves.csv, noise.csv, weather.csv and lags.csv beside it
    python3 afterwards.py shapes pieces.pkl shapes.csv     mean echo, for the figure
"""
import csv
import pathlib
import pickle
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import rankdata

import compare as c

HERE = pathlib.Path(__file__).resolve().parent


def read(name):
    return list(csv.DictReader(open(HERE / name)))


def days(rows, names):
    U = c.join(rows, names)
    g = np.array([u["deployment"] for u in U])
    k = np.array([np.sum(g == q) > 1 for q in g])
    return {n: np.array([u[n] for u, q in zip(U, k) if q]) for n in names}, np.unique(g[k], return_inverse=True)[1]


def held(a, b, group, *others):
    """How well a and b go together on days that are alike in the others."""
    r = lambda x: c.centred(rankdata(x), group)
    Z = np.stack([r(z) for z in others], 1)
    less = lambda y: y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    a, b = less(r(a)), less(r(b))
    return (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())


def table():
    noise, weather, lags = ({r["call"]: r for r in read("noise.csv")}, {r["call"]: r for r in read("weather.csv")}, defaultdict(dict))
    for r in read("lags.csv"):
        lags[r["call"]][int(r["hours"])] = r
    H = sorted(next(iter(lags.values())))
    rows = [{**r, "noise": noise[r["call"]]["noise"], "wind": weather[r["call"]]["wind"], "height": weather[r["call"]]["height"], "day": np.datetime64(r["time"]).astype(float) / 86400,
             **{f"{k}{h}": lags[r["call"]][h][k] for h in H for k in ("wind", "height")}} for r in read("waves.csv")]
    x, g = days(rows, ["value", "click", "noise", "wind", "height", "day", "loud", "delay"] + [f"{k}{h}" for h in H for k in ("wind", "height")])
    print("1. The weather of other hours: how well it goes with the tail of the echo and with that of the click itself\n")
    print("hours from the encounter   wind  height of the waves | click and wind")
    for h in H:
        print(f"{h:+24d}  {c.tie(x['value'], x[f'wind{h}'], g):+.2f}  {c.tie(x['value'], x[f'height{h}'], g):+19.2f} | {c.tie(x['click'], x[f'wind{h}'], g):+.2f}")
    v = x["value"]
    print("\n2. What explains what\n")
    print(f"tail and wind {c.tie(v, x['wind'], g):+.2f}, on days with waves of the same height {held(v, x['wind'], g, x['height']):+.2f}")
    print(f"tail and height of the waves {c.tie(v, x['height'], g):+.2f}, on days of the same wind {held(v, x['height'], g, x['wind']):+.2f}")
    print(f"on days of the same noise: wind {held(v, x['wind'], g, x['noise']):+.2f}, height {held(v, x['height'], g, x['noise']):+.2f}")
    print(f"on days when the clicks stand out equally: wind {held(v, x['wind'], g, x['loud']):+.2f}, height {held(v, x['height'], g, x['loud']):+.2f}")
    t = [np.where(g == i, x["day"] - x["day"][g == i].mean(), 0.) for i in range(g.max() + 1)]
    line = np.stack([rankdata(q) for q in t], 1)
    line = [c.centred(line[:, i], g) * (g == i) for i in range(line.shape[1])]
    a, b, d = (c.centred(rankdata(q), g) for q in (v, x["wind"], x["height"]))
    Z = np.stack(line, 1)
    less = lambda y: y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    f = lambda p, q: (p * q).sum() / np.sqrt((p * p).sum() * (q * q).sum())
    print(f"less a steady change over the months of a recorder: wind {f(less(a), less(b)):+.2f}, height {f(less(a), less(d)):+.2f}")
    print(f"tail and the delay of the echoes heard that day {c.tie(v, x['delay'], g):+.2f}, delay and height of the waves {c.tie(x['delay'], x['height'], g):+.2f}")
    print("\n3. How wide an echo is, 120 to 300 ms after its click (shapes.csv, energy from 1 ms before its beginning to 20 ms after)\n")
    for sea in ("calm", "rough"):
        S = [r for r in read("shapes.csv") if r["sea"] == sea and -1 <= float(r["ms"]) <= 20]
        ms, part = np.array([float(r["ms"]) for r in S]), np.cumsum([float(r["middle"]) for r in S])
        print(f"{sea} sea, waves of {S[0]['height']} m, {S[0]['days']} encounters: half of the energy in the first {np.interp(.5, part / part[-1], ms):.1f} ms, nine tenths in {np.interp(.9, part / part[-1], ms):.1f} ms")


def shapes(pieces, out):
    """Mean echo of the calmest and of the roughest third of the days, echoes 120 to 300 ms after the click."""
    height = {r["call"]: float(r["height"]) for r in read("weather.csv")}
    lo, hi = np.quantile(list(height.values()), [1 / 3, 2 / 3])
    X = np.arange(-58, 132) / (197368 / 48) * 1e3
    by = defaultdict(list)
    for z in pickle.load(open(pieces, "rb")):
        if z["call"] in height and z["out"] >= 15 and 120 <= z["ms"] < 300 and .35 < z["T"] < 25:
            p = np.interp(X, X - z["shift"], z["echo"].astype(float), left=np.nan, right=np.nan)
            by[z["call"]].append((p - np.nanmedian(np.r_[p[(X > -10) & (X < -3)], p[X > 26]])) / z["echo"].max())
    with open(out, "w") as f:
        f.write("sea,days,height,ms,low,middle,high\n")
        for sea, ok in (("calm", lambda h: h <= lo), ("rough", lambda h: h >= hi)):
            M, H = [], []
            for call, g in sorted(by.items()):
                if ok(height[call]) and len(g) >= 8:
                    m = np.nanmean(g, 0)
                    M.append(m / np.convolve(m[(X > -2) & (X < 25)], np.ones(5) / 5, "same").max())
                    H.append(height[call])
            for x, q in zip(X, np.nanquantile(np.array(M), [.25, .5, .75], axis=0).T):
                if -3 < x < 21:
                    f.write(f"{sea},{len(M)},{np.median(H):.2f},{x:.2f},{q[0]:.3f},{q[1]:.3f},{q[2]:.3f}\n")


if __name__ == "__main__":
    if sys.argv[1:]:
        shapes(*sys.argv[2:4])
    else:
        table()
