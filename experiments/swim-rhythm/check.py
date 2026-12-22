"""Second calculation. Usage: check.py S19A.csv S06_DIR

Shares no code with score.py. There is no band filter: pitch is smoothed, its peaks are
found and phase runs linearly from one peak to the next.
"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import find_peaks

random = np.random.RandomState(11)
table = pd.read_csv(sys.argv[1])
table = table[(table.Tag != "sw133b") & (table.Focal == 1)]
table = table.reset_index(drop=True)
clicks = table[[f"ICI{k}" for k in range(1, 41)]].fillna(0).values
twice = set()
for (first, one), (second, two) in [(x, y) for x in table.groupby("Tag") for y in table.groupby("Tag") if x[0] < y[0]]:
    if first[:-1] == second[:-1]:
        same = [(i, j) for i in one.index for j in two.index if np.abs(clicks[i] - clicks[j]).max() < .002]
        lag = {p: table.TsTo[p[0]] - table.TsTo[p[1]] for p in same}
        twice |= {k for p in same if abs(lag[p] - np.median(list(lag.values()))) < 1 for k in p}
print("codas credited to two wearers, rows removed", len(twice))
table = table.drop(index=list(twice))
table["day"] = table.Date.str.replace("מרץ", "03").str.replace("מאי", "05")


def cycles(tag):
    """Phase in turns every 0.1 s, NaN outside cycles of 3 to 8 s that swing by 4 degrees or more."""
    m = loadmat(glob.glob(f"{sys.argv[2]}/*_{tag[2:]}prh*.mat")[0])
    fs = float(m["fs"][0, 0])
    raw = pd.Series(np.degrees(m["pitch"][:, 0])).interpolate(limit_direction="both").values
    x = np.interp(np.arange(0, len(raw) / fs, .1), np.arange(len(raw)) / fs, raw)
    s = pd.Series(x)
    s = (s.rolling(11, center=True).mean() - s.rolling(61, center=True).mean()).fillna(0).values
    top, _ = find_peaks(s, distance=25)
    phase = np.full(len(s), np.nan)
    for a, b in zip(top, top[1:]):
        if 30 <= b - a <= 80 and min(s[a], s[b]) - s[a:b].min() >= 4:
            phase[a:b] = np.arange(b - a) / (b - a)
    return phase


def strength(phase):
    good = np.isfinite(phase)
    turn = np.where(good, np.exp(2j * np.pi * np.where(good, phase, 0)), 0)
    return np.abs(turn.sum(-1)) ** 2 / np.maximum(good.sum(-1), 1)


def day_share(items, moved, count):
    """Share of random offsets at which the calls lock less than they do unmoved."""
    real, null, used = np.zeros(count), np.zeros(count), 0
    for phase, start in items:
        z = np.round(start * 10).astype(int) + (round(random.uniform(30, 600) * random.choice([-1, 1]) * 10) if moved else 0)
        z = z[(z >= 0) & (z < len(phase))]
        z = z[np.isfinite(phase[z])]
        if len(z) < 10:
            continue
        jump = np.round(random.uniform(30, 600, count * 8) * random.choice([-1, 1], count * 8) * 10).astype(int)
        there = z + jump[:, None]
        there = np.where((there >= 0) & (there < len(phase)), phase[np.clip(there, 0, len(phase) - 1)], np.nan)
        enough = np.flatnonzero(np.isfinite(there).sum(1) >= len(z) / 2)
        if len(enough) < 20:
            continue
        there = there[random.choice(enough, count)]
        here = np.where(np.isfinite(there), phase[z], np.nan)
        real, null, used = real + strength(here), null + strength(there), used + len(z)
    return (np.mean(real > null) + np.mean(real == null) / 2, used) if used else None


days = {}
for (day, tag), rows in table.groupby(["day", "Tag"]):
    days.setdefault(day, []).append((cycles(tag), np.sort(rows.TsTo.values)))
real = {d: day_share(i, False, 2000) for d, i in days.items()}
real = {d: r for d, r in real.items() if r}
null = []
for _ in range(600):
    got = [day_share(i, True, 200) for i in days.values()]
    null.append(np.mean([g[0] for g in got if g]))
mean = np.mean([r[0] for r in real.values()])
print("by date", {d: (round(float(u), 3), n) for d, (u, n) in real.items()})
print(f"own codas: mean u {mean:.4f}  p {(1 + np.sum(np.array(null) >= mean)) / 601:.4f}  dates {len(real)}"
      f"  codas {sum(n for _, n in real.values())}  off-time mean {np.mean(null):.3f}")
