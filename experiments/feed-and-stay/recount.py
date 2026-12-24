"""Recount of the deciding slope with no code shared with feed_and_stay.py: recount.py D"""
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import numpy as np
import rdata

warnings.filterwarnings("ignore")
folder = Path(sys.argv[1])
raw = defaultdict(dict)
for line in (folder / "clall.txt").read_text().splitlines()[1:]:
    _, s, tag, d = line.split()
    raw[tag.strip('"')].setdefault(float(s), float("nan") if d == "NA" else float(d))
a = rdata.read_rda(folder / "Manuscript_mtab_etab.Rd")["mtab"]
b = rdata.read_rda(folder / "Supplementary_data.Rdata")
listed = defaultdict(list)
for t, tag, d, s in zip(a["Start_UTC"], a["Tag_ID"], a["depth_first"], a["Session"]):
    listed[str(tag)].append((float(t), float(d), str(s) == "Baseline"))
for t, tag, d, ok in zip(b["mtab"]["datetime"], b["mtab"]["ind"], b["mtab"]["depth_first"], b["fitBool_baseline"]):
    listed[str(tag)].append((float(t), float(d), bool(ok)))


def hunts(t, z):
    """(start, end, whole) of runs of usual clicks without 480 s of silence, 10 minutes or longer, median 200 m or deeper."""
    usual = [i for i in range(len(t)) if (i == 0 or t[i] - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - t[i] > .2)]
    runs = [[usual[0]]]
    for i, j in zip(usual, usual[1:]):
        if t[j] - t[i] >= 480:
            runs.append([])
        runs[-1].append(j)
    for n, r in enumerate(runs):
        if t[r[-1]] - t[r[0]] >= 600 and np.median(z[r]) >= 200:
            yield t[r[0]], t[r[-1]], (n > 0 or t[r[0]] >= 480) and n < len(runs) - 1


def buzz_starts(t):
    found, last, i = [], -np.inf, 0
    while i < len(t) - 1:
        j = i
        while j < len(t) - 1 and t[j + 1] - t[j] < .1:
            j += 1
        if j - i >= 10:
            if t[i] - last > 1:
                found.append(t[i])
            last = t[j]
        i = max(j, i + 1)
    return np.array(found)


def table_start(t, z, m, d):
    """Start of the minute table on the tag's clock: the shift where interpolated click depths fit best."""
    ok = np.isfinite(d)
    m, d = m[ok], d[ok]
    near = lambda x: np.min(np.abs(t[np.clip(np.searchsorted(t, x)[:, None] + [-1, 0], 0, len(t) - 1)] - x[:, None]), 1) < 3

    def cost(s):
        k = near(m + s)
        return np.median(np.abs(np.interp(m[k] + s, t, z) - d[k])) if k.sum() >= 100 else np.inf
    rough = min(range(-3600, 20001, 30), key=cost)
    return min(range(rough - 40, rough + 41), key=cost)


cases = {}
for tag, clicks in raw.items():
    if tag == "sw19_248b" or tag[:8] in ("sw03_253", "sw18_140", "sw19_241", "sw21_215") or len(clicks) < 100:
        continue
    t = np.array(sorted(clicks))
    z = np.array([clicks[x] for x in t])
    whole = [(s, e) for s, e, w in hunts(t, z) if w]
    buzz = buzz_starts(t)
    if len(whole) < 5 or np.median([((buzz >= s) & (buzz <= e)).sum() for s, e in whole]) < 4:
        continue
    if tag in listed:
        when, depth, good = map(np.array, zip(*listed[tag]))
        k = np.isfinite(z)
        when = when - when[0]
        when = when + table_start(t[k], z[k], when, depth)
        inside = [(when > s - 60) & (when < e) for s, e in whole]
        whole = [h for h, i in zip(whole, inside) if good[i].all() and i.sum() >= (h[1] - h[0]) / 60 - 1]
    got = [(((buzz >= s) & (buzz < s + 1200)).sum(), (e - s) / 60 - 20) for s, e in whole if 1200 < e - s <= 4200]
    if len(got) >= 3:
        cases[tag] = np.array(got, float)
rng = np.random.default_rng(7)
parts = [c - c.mean(0) for c in cases.values()]
under = sum((c[:, 0] ** 2).sum() for c in parts)
real = sum((c[:, 0] * c[:, 1]).sum() for c in parts) / under
null = [sum((rng.permutation(c[:, 0]) * c[:, 1]).sum() for c in parts) / under for _ in range(4999)]
print(f"{sum(map(len, parts))} hunts of {len(parts)} whales, slope {real:+.4f} min per buzz, p {(1 + sum(x >= real - 1e-12 for x in null)) / 5000:.3f}")
