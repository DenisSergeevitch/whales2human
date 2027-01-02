"""Rebuild prior-only matches from individual clock readings."""
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import sys

from scipy.io import loadmat
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_tags
import inputs

N = 10**9


def prior(ts, j):
    gaps = [b-a for a, b in zip(ts[j-5:j], ts[j-4:j+1])]
    p = sorted(gaps)[2]
    spread = max(abs(g-p) for g in gaps)
    if 400000000 <= p <= N and spread <= p//5 and min(gaps)*4 >= N and max(gaps)*2 <= 3*N:
        return p, spread/p


def eligible(tag, ts, dives, wear, a, p, totals):
    starts = [int(x["start_s"])*N for x in dives]
    key = tag[-4:]
    on, off = int(wear["on_whale_s"])+30, int(wear["off_whale_s"])-30
    step = {"091a": 6432, "078c": 16346}.get(key)
    bad = np.flatnonzero(~np.isfinite(p) | ~np.isfinite(a).all(1))
    for j in range(5, len(ts)):
        prefix = prior(ts, j)
        if not prefix:
            continue
        period, jitter = prefix
        t = ts[j]
        if key == "091a" and (t-32*N <= 6432*N <= t+11*period//5):
            continue
        clock = t-11230000000 if key == "091a" and t > 6432*N else t
        start, end = clock-32*N, clock+11*period//5
        if start < on*N or end >= off*N:
            continue
        if step is not None and start <= (step+30)*N and end >= (step-30)*N:
            continue
        dive = bisect_right(starts, start)-1
        if dive < 0 or end >= int(dives[dive]["end_s"])*N:
            continue
        i = clock//100000000-1
        if bisect_right(bad, i) != bisect_right(bad, i-311):
            continue
        if any(lo <= i and i-310 <= hi for lo, hi in check_tags.BAD.get(key, ())):
            continue
        if j == len(ts)-1:
            totals["censored"] += 1
            continue
        duration = ts[j+1]-t
        if abs(duration-period) <= period//5:
            kind = "O"
        elif abs(duration-2*period) <= period//5:
            kind = "R"
        elif duration*5 > period*11:
            kind = "L"
        else:
            kind = "other"
        totals[kind] += 1
        slope = (sum(p[i-115:i-104])-sum(p[i-165:i-154]))/55
        yield dive, (kind, t, clock, i, period, jitter, slope)


def recount(root):
    inputs.tags(root)
    values = {tag: set() for tag in inputs.TAGS}
    with (root/"clall.txt").open("rb") as f:
        next(f)
        for line in f:
            _, seconds, name, _ = line.split()
            tag = name[1:-1].decode("ascii")
            if tag in values:
                values[tag].add(float(seconds))
    totals, uses, scores = Counter(), Counter(), defaultdict(list)
    for tag in inputs.TAGS:
        data = loadmat(root/"S06"/(tag+"prh10.mat"), variable_names=["p", "A", "fs"])
        assert data["fs"].item() == 10
        p = data["p"].ravel()
        dives = sorted((x for x in inputs.rows(inputs.NOSE) if x["tag"] == tag),
                       key=lambda r: int(r["start_s"]))
        wear = next(x for x in inputs.rows(inputs.WEAR) if x["tag"] == tag)
        seq = [round(x*N) for x in sorted(values[tag])]
        lookup = defaultdict(list)
        for dive, row in eligible(tag, seq, dives, wear, data["A"], p, totals):
            lookup[dive].append(row)
        for group in lookup.values():
            for kind, t, clock, i, h, spread, rate in group:
                if kind != "R":
                    continue
                choices = defaultdict(list)
                for other, u, v, j, b, jitter, slope in group:
                    if other not in {"O", "L"} or abs(p[i]-p[j]) > 25 or abs(h-b) > N//20:
                        continue
                    if abs(rate-slope) > .2 or abs(jitter-spread) > .05:
                        continue
                    if (32*N <= abs(clock-v) <= 180*N) != (32*N <= abs(t-u) <= 180*N):
                        uses["adjusted_clock_difference"] += 1
                    if 32*N <= abs(t-u) <= 180*N:
                        choices[other].append(j)
                if choices["O"]:
                    ref = check_tags.bends(p, i-55)
                    for name in ("O", "L"):
                        if choices[name]:
                            ranks = []
                            for j in choices[name]:
                                val = check_tags.bends(p, j-55)
                                ranks.append(1 if ref > val else .5 if ref == val else 0)
                            uses[name] += len(ranks)
                            result = tag, mean(ranks)
                            if name == "O":
                                scores["regular"].append(result)
                            if choices["L"]:
                                scores[name].append(result)
    print("counts", sorted(totals.items()))
    print("controls regular long clock_disagreements",
          uses["O"], uses["L"], uses["adjusted_clock_difference"])
    print("test n dates groups mean drop_min drop_max")
    for name in ("regular", "O", "L"):
        check_tags.group(scores[name], name)


if __name__ == "__main__":
    recount(Path(sys.argv[1]))
