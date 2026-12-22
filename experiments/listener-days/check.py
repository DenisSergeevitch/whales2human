"""Second calculation of the days needed. Usage: check.py S19A.csv S06_DIR [SEED]

Shares no code with power.py. Rotations come from quaternions, reactions are written
into the second-by-second record call by call, and significance comes from a sign-flip test.
"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

random = np.random.RandomState(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
table = pd.read_csv(sys.argv[1])
table = table[(table.Tag != "sw133b") & table.Focal.notna()]
table["day"] = table.Date.str.replace("מרץ", "03").str.replace("מאי", "05")
NAMES, RATES = ["Voice", "Dive", "Turn", "Effort"], [0, .1, .2, 1 / 3]
BEFORE, AFTER = np.arange(-10, 0), np.arange(0, 10)


def seconds(tag):
    """Depth, body axis and rotation speed once a second, and where 21 s are complete."""
    m = loadmat(glob.glob(f"{sys.argv[2]}/*_{tag[2:]}prh*.mat")[0])
    fs = float(m["fs"][0, 0])
    at = np.round(np.arange(0, len(m["p"]) / fs - 1) * fs).astype(int)
    angle = np.c_[m["head"][at], -m["pitch"][at], m["roll"][at]]
    good = np.isfinite(angle).all(1)
    turn = Rotation.from_euler("ZYX", np.where(good[:, None], angle, 0))
    speed = np.degrees((turn[:-1].inv() * turn[1:]).magnitude())
    whole = pd.Series(good.astype(float)).rolling(21, center=True).min().fillna(0).values > 0
    return m["p"][at, 0], turn.apply([1, 0, 0]), np.r_[speed, 0], whole


def outcomes(depth, axis, speed, own, t):
    a, b = axis[t[:, None] + BEFORE].mean(1), axis[t[:, None] + AFTER].mean(1)
    late = speed[t[:, None] + AFTER[:-1]].sum(1) + 1e-6
    early = speed[t[:, None] + BEFORE[:-1]].sum(1) + 1e-6
    voice = [((own > s) & (own <= s + 10)).any() for s in t] if len(own) else np.zeros(len(t))
    return np.c_[voice, (depth[t + 10] - 2 * depth[t] + depth[t - 10]) / 10,
                 np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=1), (a * b).sum(1))), np.log(late / early)]


def disturbed(depth, axis, speed, own, calls, y, top):
    """Write one clear reaction per call into copies of the record."""
    push, faster, course = np.zeros(len(depth)), np.ones(len(depth)), np.zeros(len(depth))
    for t, was in zip(calls, y):
        push[t:t + 10] = np.maximum(push[t:t + 10], top[1] - was[1])
        faster[t:t + 10] = np.maximum(faster[t:t + 10], np.exp(top[3] - was[3]))
        if was[2] < top[2]:
            a, b = axis[t - 10:t].mean(0), axis[t:t + 10].mean(0)
            now = np.arctan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])
            level = np.hypot(*a[:2]) * np.hypot(*b[:2])
            cos = (np.cos(np.radians(top[2])) * np.linalg.norm(a) * np.linalg.norm(b) - a[2] * b[2]) / max(level, 1e-9)
            course[t] += (1 if now >= 0 else -1) * np.arccos(np.clip(cos, -1, 1)) - now
    turned = Rotation.from_euler("Z", np.cumsum(course)[:, None]).apply(axis)
    spoken = np.r_[own, calls + 10 * (1 - random.rand(len(calls)))]
    return depth + np.r_[0, np.cumsum(push)[:-1]], turned, speed * faster, spoken


def prepared(tag, rows):
    depth, axis, speed, whole = seconds(tag)
    other = rows[rows.Focal == 0]
    ends = np.sort((other.TsTo + other.Duration).values)
    if not len(ends):
        return None
    own = rows[rows.Focal == 1].TsTo.values
    near = np.arange(max(10, int(ends[0]) - 600), min(len(depth) - 11, int(ends[-1]) + 600))
    top = np.percentile(outcomes(depth, axis, speed, own, near[whole[near]]), 90, axis=0)
    top[0] = 1
    return (depth, axis, speed, own), whole, top, ends


def moved(item, offset):
    """Outcome minus matched mean for every call, by planted share, and whether 21 s before were free of any coda."""
    record, whole, top, ends = item
    depth = record[0]
    t = np.round(ends + offset).astype(int)
    t = t[(t >= 10) & (t < len(depth) - 11)]
    t = t[whole[t]]
    sets, keep = [], []
    for s in t:
        grid = np.arange(max(10, s - 300), min(len(depth) - 11, s + 301))
        grid = grid[(np.abs(grid - s) >= 10) & whole[grid] & (np.abs(depth[grid] - depth[s]) <= max(5, .25 * abs(depth[s])))]
        keep.append(len(grid) > 0)
        if len(grid):
            sets.append(random.choice(grid, min(10, len(grid)), replace=False))
    if not sets:
        return None
    keep, group = np.array(keep), np.repeat(np.arange(len(sets)), [len(g) for g in sets])
    y, u, scores = outcomes(*record, t), random.rand(len(t)), []
    for q in RATES:
        now = disturbed(*record, t[u < q], y[u < q], top) if (u < q).any() else record
        c = outcomes(*now, np.concatenate(sets))
        mean = np.stack([np.bincount(group, c[:, k]) for k in range(4)], 1) / np.bincount(group)[:, None]
        scores.append(outcomes(*now, t[keep]) - mean)
    own = record[3]
    calm = [not ((own >= s - 21) & (own <= s)).any() for s in t]
    return np.array(scores), (np.r_[True, np.diff(t) >= 21] & np.array(calm))[keep]


def days_needed(scores, label):
    sizes = list(range(4, 41)) + list(range(44, 101, 4))
    result, alarms = np.zeros((len(sizes), len(RATES), 4)), np.zeros(4)
    for i, n in enumerate(sizes):
        days = random.randint(0, len(scores), (1000, n))
        x = np.array([[scores[d][random.randint(len(scores[d]))] for d in row] for row in days])
        flips = random.choice([-1, 1], (999, n))
        for j in range(len(RATES)):
            for k in range(4):
                v = x[:, :, j, k]
                real = v.sum(1)
                p = (1 + (np.abs(v @ flips.T) >= np.abs(real)[:, None] - 1e-9).sum(1)) / 1000
                result[i, j, k] = ((p <= .05) & (real > 0)).mean()
                if n == len(scores) and j == 0:
                    alarms[k] = (p <= .05).mean()
    print(f"{label}: dates {len(scores)}  false alarms", dict(zip(NAMES, alarms.round(3).tolist())))
    for k, name in enumerate(NAMES):
        need = []
        for j in range(1, len(RATES)):
            low = np.flatnonzero(result[:, j, k] < .8)
            last = low[-1] + 1 if len(low) else 0
            need.append(sizes[last] if last < len(sizes) else None)
        print(f"  {name:6} N80 at q .10 .20 .33:", *need)


def main():
    every, quiet, five, ten = [], [], [], []
    for _day, group in table.groupby("day"):
        items = [i for i in (prepared(tag, rows) for tag, rows in group.groupby("Tag")) if i]
        a, b, c, d = [], [], [], []
        for _ in range(100):
            got = [g for g in (moved(i, random.uniform(30, 600) * random.choice([-1, 1])) for i in items) if g]
            if got:
                x, first = np.concatenate([g[0] for g in got], 1), np.concatenate([g[1] for g in got])
                calm = random.permutation(np.flatnonzero(first))
                for rows, y, least in ((a, x, 5), (b, x[:, calm], 5), (c, x[:, calm[:5]], 5), (d, x[:, calm[:10]], 10)):
                    if y.shape[1] >= least:
                        rows.append(y.mean(1))
        for scores, rows in ((every, a), (quiet, b), (five, c), (ten, d)):
            if len(rows) >= 50:
                scores.append(np.array(rows))
    days_needed(every, "all calls")
    days_needed(quiet, "all calls after 21 silent seconds")
    days_needed(five, "5 random calls after silence per date")
    days_needed(ten, "10 random calls after silence per date")


main()
