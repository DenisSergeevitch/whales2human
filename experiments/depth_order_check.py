"""Independently recount the depth-order decisions and audit paired annotations.

Read the primary --events --transfer output on stdin. No import of the scorer.
"""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

TAGS = ("106a", "114b", "119a", "061b", "078a", "085a", "090a", "103a")
LIMITS = (30655, 23390, 33470, 26830, 35600, 34260, None, None)
MS = D(".001")


def source(name):
    root = Path(sys.argv[1])
    path = root / name
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    lines = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    if [h, name] not in [line.split() for line in lines]:
        raise ValueError(f"Unverified input {name}")
    return path


def tables(name, tags):
    data = defaultdict(list)
    with source(name).open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in {t[:3] for t in tags}:
                continue
            g = [D(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])) if f"ICI{k}" in r]
            times = list(accumulate(g, initial=D(r["TsTo"])))
            data[tag].append((i, r, times, g[:4]))
    return data


def close(g, f, tol):
    return len(f) == 4 and max(abs(a-b) for a, b in zip(g, f)) <= tol


def valid(g):
    return len(g) == 4 and min(g) >= 20*MS and max(g) <= 600*MS and sum(g) <= 1500*MS


def overlaps(rows, i, start, end):
    return any(j != i and times[0] <= end and any(start-D(".1") <= t <= end for t in times)
               for j, _, times, _ in rows)


def paired(data):
    links = defaultdict(list)
    for tag in TAGS[:-1]:
        for alt in sorted(k for k in data if k != tag and k[:3] == tag[:3]):
            matches = [(round(b[2][0]-a[2][0]), a, b)
                       for a in data[tag] if len(a[3]) == 4 and min(a[3]) > 0
                       for b in data[alt] if close(a[3], b[3], 2*MS) and min(b[3]) > 0]
            counts = Counter(k for k, _, _ in matches)
            best = counts.most_common(2)
            if not best or best[0][1] < 5 or (len(best) > 1 and best[0][1] == best[1][1]):
                continue
            peak, n = best[0]
            print(tag, alt, "peak links", n, "20 adjacent bins", sum(
                v for k, v in counts.items() if 1 <= abs(k-peak) <= 10))
            for k, a, b in matches:
                if k == peak:
                    links[a[0]].append(b)
                    links[b[0]].append(a)
    out = {}
    for i, candidates in links.items():
        if len(candidates) != 1:
            continue
        j, r, times, g = candidates[0]
        if len(links[j]) != 1 or (r["Focal"], r["Whale"]) != ("1.0", "1") or r["IDN"] == "0":
            continue
        end = D(math.ceil(10*times[0])+15)/10
        if valid(g) and not overlaps(data[r["REC"][2:6]], j, times[0], end):
            out[i] = j
    return out


def recount(records, old):
    for tag, stop in zip(TAGS, LIMITS):
        year = "16" if tag == "103a" else "15" if tag.startswith("0") else "14"
        mat = loadmat(source(f"S06/sw{year}_{tag}prh10.mat"), variable_names=["p", "pitch", "fs"])
        if mat["fs"].item() != 10:
            raise ValueError(tag)
        p, pitch = (mat[k].flatten() for k in ("p", "pitch"))
        last = min(len(p)-600, (stop-30)*10) if stop else len(p)-600
        rows = records[tag]
        prev = -60
        for i, r, times, g in sorted(rows, key=lambda a: (math.ceil(a[2][0]*10), a[0])):
            if r["Focal"] != "0.0" or r["IDN"] != "0" or int(r["Whale"]) <= 1 or not valid(g):
                continue
            start = times[0]
            t = math.ceil((start+D("1.5"))*10)
            end = D(t)/10
            if t-prev < 60 or t < 300 or t+50 >= last or overlaps(rows, i, start, end):
                continue
            if any(start-1 <= a[0] < start and close(g, f, 2*MS) and a[4] <= end
                   for _, _, a, f in rows):
                continue
            if tag != "103a":
                hits = [(j, s) for j, s, a, f in old[tag] if abs(a[0]-start) <= MS and close(g, f, MS)]
                if len(hits) != 1 or hits[0][1]["Whale"] != r["Whale"]:
                    continue
                if overlaps(old[tag], hits[0][0], start, end):
                    continue
            if any(not np.isfinite(v[t-300:t+51]).all() for v in (p, pitch)):
                continue
            prev = t
            depths = [median(p[j-9:j+1]) for j in (t, t-10, t-50, t-100, t+50)]
            a, b = [math.degrees(median(pitch[j-9:j+1])) for j in (t, t-50)]
            counts = Counter(s["Focal"] for j, s, u, _ in rows if j != i and end-15 < u[0] <= end)
            q = float(2*sum(g[:2])/sum(g)-1)
            d = depths[0]
            x = [d, *(d-z for z in depths[1:4]), a, a-b, counts["1.0"], counts["0.0"],
                 *map(float, sorted(g)), q]
            yield tag, i, t, x, depths[-1]-d


def refit(x, y, tags):
    # Work in original units. Penalize slopes only, scaling penalty rows by training SD.
    out = np.empty_like(y)
    for k in TAGS:
        held = ["078a", "085a"] if k in ("078a", "085a") else [k]
        train = ~np.isin(tags, [*held, "103a"])
        z = x[train]
        pen = np.diag(z.std(axis=0)*math.sqrt(10))
        coefs = np.linalg.lstsq(np.vstack([z-z.mean(axis=0), pen]),
                                np.r_[y[train]-y[train].mean(), np.zeros(z.shape[1])],
                                rcond=None)[0]
        out[tags == k] = y[train].mean() + (x[tags == k]-z.mean(axis=0)) @ coefs
    return out


def audit(name, tags, y, h, a, mask):
    def avg(v):
        return np.mean([v[tags == k].mean() for k in np.unique(tags)])

    tags, y, h, a = (v[mask] for v in (tags, y, h, a))
    if len(tags):
        base, order = avg((y-h)**2), avg((y-a)**2)
        # From squared losses at scales 0, +1 and -1, recover the quadratic.
        reverse = avg((y-(2*h-a))**2)
        slope = (order-reverse)/2
        curvature = (order+reverse)/2-base
        print(name, len(tags), "MSE", base, order, "linear", slope, "quadratic", curvature,
              "scale", max(0, -slope/(2*curvature)) if curvature > 0 else "undefined")


def main():
    data = tables("retagged/dswp-2014-2016-retagged-maor-2025.csv", TAGS)
    old = tables("S01/sperm-whale-dialogues.csv", TAGS[:-1])
    pairs = paired(data)
    tags, ids, ticks, x, y = map(np.array, zip(*recount(data, old)))
    h, a = refit(x[:, :-1], y, tags), refit(x, y, tags)
    lines = [s for s in sys.stdin if s.split(",")[0] in TAGS]
    locators = [(r[0], int(r[1]), int(r[2])) for r in csv.reader(lines)]
    if locators != list(zip(tags, ids, ticks)):
        raise ValueError("Selected rows or ticks disagree with the --transfer --events log")
    orig = np.array([list(map(float, r[3:10])) for r in csv.reader(lines)])
    calc = np.column_stack([x[:, -1], y, x[:, 2], h, a, (y-h)**2, (y-a)**2])
    np.testing.assert_allclose(orig, calc, atol=1e-8, rtol=0)
    print("matched", len(y), "rows and ticks, max absolute difference", abs(orig-calc).max())
    audit("development", tags, y, h, a, tags != "103a")
    audit("transfer", tags, y, h, a, tags == "103a")
    audit("paired", tags, y, h, a, np.isin(ids, list(pairs)) & (tags != "103a"))
    # Post hoc descriptive checks, using the original signed predictions.
    for title, mask in (("development", tags != "103a"), ("transfer", tags == "103a")):
        print(title, "contracting", sum(x[mask, -1] > 0), "shallower update", sum(a[mask] < h[mask]),
              "direction switches", sum(np.sign(h[mask]) != np.sign(a[mask])))
        print(title, "correct direction repeat/history/order",
              *(sum(np.sign(f[mask]) == np.sign(y[mask])) for f in (x[:, 2], h, a)))
        print(title, "order direction misses", *ids[mask & (np.sign(a) != np.sign(y))])
    blocks = ticks//3000
    for b in np.unique(blocks[tags == "103a"]):
        keep = (tags == "103a") & (blocks != b)
        ratio = np.sum((y[keep]-a[keep])**2)/np.sum((y[keep]-h[keep])**2)
        print("103a omit block", b, "n", sum(keep), "gain %", 100*(1-ratio))
    for tag, i, obs, base, order in zip(tags, ids, y, h, a):
        if tag != "103a" and i in pairs:
            print("pair", tag, i, pairs[i], "help" if abs(obs-order) < abs(obs-base) else "hurt")


if __name__ == "__main__":
    main()
