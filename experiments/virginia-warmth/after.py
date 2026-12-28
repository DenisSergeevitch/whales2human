#!/usr/bin/env python3
"""Looked at after the score of the plan: attempts to break the answer, and the figure of the page.

after.py TRAINS RESULTS                  prints the checks
after.py TRAINS RESULTS FIGURE.png       draws the figure (needs matplotlib)
"""
import csv
import gzip
import pathlib
import sys

import numpy as np

import warmth

# Hours at the floor. Before and after them the thermometer shows the air on deck: it jumps from 11.7 to 24.1 and from 10.3 to 18.8 degrees
FLOOR = {"VAC2018-510": ("2018111220", "2019071113"), "VAC2019-510": ("2019102122", "2020063016")}
SHIFTS = (-24, -12, -6, 0, 6, 12, 24)
CLOSE = (-3, -2, -1.5, -1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3)
DRAWS = 4000


def water(results):
    out = {}
    for n, (first, last) in FLOOR.items():
        rows = [r for r in csv.DictReader(open(pathlib.Path(results) / f"{n}-floor.csv")) if first <= r["hour"] <= last]
        out[n] = np.array([warmth.days(r["hour"], "%Y%m%d%H") + int(r["minute"]) / 1440 for r in rows]), np.array([float(r["celsius"]) for r in rows])
    return out


def rows(folder, files, keep):
    """Rows of the tables of T-3654, each once, with the same fields as warmth.trains gives"""
    seen = {}
    for f in files:
        for r in csv.DictReader(open(pathlib.Path(folder) / f"{f}-measured.csv")):
            if r["recorder"] in FLOOR and keep(r): seen[r["recorder"], r["recording"], r["first"], r["bearing"]] = r
    out = {}
    for n in FLOOR:
        x = [r for k, r in sorted(seen.items()) if k[0] == n]; t = np.array([warmth.days(r["recording"], "%Y%m%dT%H%M%SZ") + float(r["first"]) / 2880 for r in x]); noon = t - 0.5
        out[n] = dict(t=t, night=np.floor(noon) - np.floor(noon.min()), hour=noon % 1 * 24, bearing=np.array([float(r["bearing"]) for r in x]), rows=x)
    return out


def column(s, name): return np.array([float(r[name]) for r in s["rows"]])


def text(b, e): return f"{100 * b:+.2f}% per degree ({100 * (b - e):+.2f} to {100 * (b + e):+.2f})"


def fit(ys, s, series, shift=0, extra=None, keep=None):
    parts = []
    for n in s:
        a = warmth.season(s[n]); k = np.ones(len(a), bool) if keep is None else keep[n]
        if extra: a = np.c_[a, extra[n]]
        parts.append((ys[n][k], np.interp(s[n]["t"] + shift / 24, *series[n])[k], a[k], s[n]["night"][k]))
    return text(*warmth.slope(parts))


def together(ys, s, series, nights, near):
    """Pairs of trains a given number of nights apart, from one direction or from different ones. Interval from whole nights drawn again"""
    sums, hours, count = {}, [], 0
    for n in s:
        c = np.interp(s[n]["t"], *series[n]); turn = abs((s[n]["bearing"][:, None] - s[n]["bearing"] + 180) % 360 - 180); apart = s[n]["night"][:, None] - s[n]["night"]; later = s[n]["t"][:, None] > s[n]["t"]
        for i, j in zip(*np.nonzero(((turn <= 5) == near) & (apart >= nights[0]) & (apart <= nights[1]) & later)):
            y, x = ys[n][i] - ys[n][j], c[i] - c[j]; old = sums.get((n, s[n]["night"][i]), (0, 0)); sums[n, s[n]["night"][i]] = old[0] + x * y, old[1] + x * x; hours.append(24 * (s[n]["t"][i] - s[n]["t"][j])); count += 1
    v = np.array(list(sums.values())); draw = v[np.random.default_rng(1).integers(0, len(v), (DRAWS, len(v)))].sum(1); low, high = np.percentile(draw[:, 0] / draw[:, 1], [2.5, 97.5]); b = v[:, 0].sum() / v[:, 1].sum()
    return f"{100 * b:+.2f}% per degree ({100 * low:+.2f} to {100 * high:+.2f}), {count} pairs on {len(v)} nights, {np.median(hours):.1f} hours apart in the middle"


def slow(folder):
    out = {}
    for n in FLOOR:
        x = sorted((r for r in csv.DictReader(gzip.open(pathlib.Path(folder) / "trains.csv.gz", "rt")) if r["recorder"] == n and 1.5 <= float(r["interval"]) <= 3 and "03" <= r["recording"][4:6] <= "07"), key=lambda r: (r["recording"], float(r["first"])))
        t = np.array([warmth.days(r["recording"], "%Y%m%dT%H%M%SZ") + float(r["first"]) / 2880 for r in x]); noon = t - 0.5; out[n] = dict(t=t, night=np.floor(noon) - np.floor(noon.min()), hour=noon % 1 * 24, pace=np.log([float(r["interval"]) for r in x]), key=[(r["recording"], r["first"]) for r in x])
    return out


def steps(ys, s, series):
    """From one night to the next, a line through zero, interval from the pairs of nights drawn again"""
    v = []
    for n in s:
        c = np.interp(s[n]["t"], *series[n]); k = np.unique(s[n]["night"]); y, x = (np.array([a[s[n]["night"] == i].mean() for i in k]) for a in (ys[n], c)); near = np.diff(k) == 1; v += list(zip(np.diff(y)[near], np.diff(x)[near]))
    v = np.array(v); one = lambda a: (a[..., 0] * a[..., 1]).sum(-1) / (a[..., 1] ** 2).sum(-1); low, high = np.percentile(one(v[np.random.default_rng(1).integers(0, len(v), (DRAWS, len(v)))]), [2.5, 97.5]); return f"{100 * one(v):+.2f}% per degree ({100 * low:+.2f} to {100 * high:+.2f}), {len(v)} pairs of nights"


def sound(t, salt=35.5, depth=235):
    """Speed of sound in sea water in m/s after Mackenzie 1981"""
    return 1448.96 + 4.591 * t - 5.304e-2 * t**2 + 2.374e-4 * t**3 + 1.340 * (salt - 35) + 1.630e-2 * depth + 1.675e-7 * depth**2 - 1.025e-2 * t * (salt - 35) - 7.139e-13 * t * depth**3


def checks(folder, results):
    series = water(results); double = lambda r: r["role"] != "usual" and float(r["twin"]) > 0.2 and float(r["third"]) < 0.1 and "03" <= r["recording"][4:6] <= "07"
    s = rows(folder, ("virginia", "listed", "fresh"), double); gap = {n: np.log(column(s[n], "twin_ms")) for n in s}; pace = {n: np.log(column(s[n], "interval")) for n in s}
    print("AFTER THE SCORE. None of this was planned, and none of it changes the verdict.\n\nOnly hours at the floor")
    for n, (t, c) in series.items(): print(f"  {n}: {len(t)} hours, {c.min():.1f} to {c.max():.1f} degrees; double trains with the recorder on deck: {((s[n]['t'] < t[0]) | (s[n]['t'] > t[-1])).sum()}")
    for name, ys in (("gap", gap), ("pace", pace)):
        curve, level, alone, low, _, m, v = warmth.judge(ys, s, series); print(f"  {name}: {text(*curve)}, 14 nights {text(*level)}, as low on {low:.2%} of {m} pairs of wrong dates" + (f". {v}" if name == "gap" else ""))
    print("\nOrdinary trains of the same two recorders, most of them sperm whales, the same months and steps")
    u = rows(folder, ("virginia",), lambda r: r["role"] == "usual"); print("  pace:", fit({n: np.log(column(u[n], "interval")) for n in u}, u, series), sum(len(x["t"]) for x in u.values()), "trains")
    p = rows(folder, ("virginia",), lambda r: r["role"] == "usual" and r["clear"] == "1"); print("  spacing of the pulses where it is clear:", fit({n: np.log(column(p[n], "spacing")) for n in p}, p, series), sum(len(x["t"]) for x in p.values()), "trains")
    print("\nGap against the temperature some hours before (-) or after (+) the train")
    for h in SHIFTS: print(f"  {h:+3d} h: {fit(gap, s, series, h)}")
    r = {h: warmth.slope([(gap[n], np.interp(s[n]["t"] + h / 24, *series[n]), warmth.season(s[n]), s[n]["night"]) for n in s])[0] for h in CLOSE}; print("  close by: " + ", ".join(f"{h:+g} h {100 * b:.2f}" for h, b in r.items()))
    print("\nPace of all slow trains of the tables, 1.5 to 3 s from click to click, whether their clicks are double or not")
    a = slow(folder); tested = {(n, r["recording"], r["first"]) for n in s for r in s[n]["rows"]}; old = {n: np.array([(n, *k) in tested for k in a[n]["key"]]) for n in a}
    for label, keep in (("all", None), ("only those not in the test", {n: ~old[n] for n in a})): print(f"  {label}: {fit({n: a[n]['pace'] for n in a}, a, series, keep=keep)}, {sum(len(x['t']) if keep is None else keep[n].sum() for n, x in a.items())} trains")
    print("\nGap with more taken out")
    print("  loudness, pitch, number of clicks, height:", fit(gap, s, series, extra={n: np.c_[tuple((v - v.mean()) / v.std() for v in (column(s[n], k) for k in ("loud", "khz", "clicks", "height")))] for n in s}))
    print("  the pace of the train:", fit(gap, s, series, extra={n: pace[n][:, None] for n in s})); print("  only the first train of each night:", fit(gap, s, series, keep={n: np.r_[True, np.diff(s[n]["night"]) > 0] for n in s}))
    print("\nCorrelation of gap and pace")
    for n in s:
        a = warmth.season(s[n]); c = np.interp(s[n]["t"], *series[n]); r = [np.corrcoef(warmth.rest(gap[n], k), warmth.rest(pace[n], k))[0, 1] for k in (np.ones((len(c), 1)), np.c_[np.ones(len(c)), c], a, np.c_[a, c])]
        print(f"  {n}: {r[0]:+.2f}, with the temperature taken out {r[1]:+.2f}; hour and date taken out {r[2]:+.2f}, the temperature too {r[3]:+.2f}")
    print("\nPairs of trains, nothing taken out")
    for name, ys in (("gap", gap), ("pace", pace)):
        for label, nights, near in (("same night, one direction", (0, 0), True), ("same night, different directions", (0, 0), False), ("one night apart, one direction", (1, 1), True)): print(f"  {name}, {label}: {together(ys, s, series, nights, near)}")
    print(f"  gap, difference of the means of neighbouring nights: {steps(gap, s, series)}")
    print(f"\nSound travels {100 * (sound(11.5) - sound(10.5)) / sound(11):.2f}% faster per degree at 11 degrees, so an echo over a fixed way would come that much sooner")


def draw(folder, results, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, BLUE = "#191919", "#666666", "#257de0"
    s, series = warmth.trains(folder), water(results); c = {n: np.interp(s[n]["t"], *series[n]) for n in s}; part = lambda n, h: (s[n]["gap"], np.interp(s[n]["t"] + h / 24, *series[n]), warmth.season(s[n]), s[n]["night"]); b = warmth.slope([part(n, 0) for n in s])[0]
    plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": "#cccccc", "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlesize": 11, "axes.titlecolor": INK})
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.2), width_ratios=(1, 1, 0.9))
    for a, (n, depth) in zip(ax, (("VAC2018-510", 212), ("VAC2019-510", 257))):
        a.scatter(c[n], np.exp(s[n]["gap"]), s=34, color=BLUE, alpha=0.75, edgecolor="white", lw=0.8); x = np.linspace(c[n].min(), c[n].max(), 50); a.plot(x, np.exp(s[n]["gap"].mean() + b * (x - c[n].mean())), color=INK, lw=2)
        a.set(title=f"{n}, {depth} m deep, {len(c[n])} trains", xlabel="temperature at the sea floor, °C", ylabel="gap between the two beats, ms", xlim=(8.2, 14.2), ylim=(3.7, 5.5))
    a = ax[2]; y = np.arange(len(SHIFTS))
    for k, h in zip(y, SHIFTS): m, e = warmth.slope([part(n, h) for n in s]); a.plot([100 * (m - e), 100 * (m + e)], [k, k], color=BLUE, lw=2); a.plot(100 * m, k, "o", ms=8, color=BLUE, mec="white")
    a.axvline(0, color="#999999", lw=1); a.set(title="Strongest at the time of the call", xlabel="change of the gap per degree, %", yticks=y, yticklabels=["at the call" if h == 0 else f"{abs(h)} h {'before' if h < 0 else 'after'}" for h in SHIFTS], xlim=(-6, 0.4)); a.invert_yaxis()
    plt.tight_layout(); plt.savefig(target, dpi=110)


if __name__ == "__main__":
    draw(*sys.argv[1:]) if len(sys.argv) > 3 else checks(*sys.argv[1:])
