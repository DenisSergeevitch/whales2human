"""Attempts to break the result, all chosen after the score. See README.md.   python3 after.py"""
import csv
import gzip

import numpy as np

from crowd import DEEP, NEAR, REPEATS, TEST, load, say, slope

c = load()
every = c["pace"] > 0
s = np.log(c["spacing"])
size = s, s ** 2
R = [r for r in csv.DictReader(gzip.open(DEEP / "trains.csv.gz", "rt")) if r["recorder"].startswith(TEST) and float(r["jitter"]) < 0.045]
R = [r for r in R if not (r["recorder"] == REPEATS[0] and r["file"] >= REPEATS[1])]
place = np.array([r["recorder"] for r in R])
hour, pace, spacing = (np.array([float(r[k]) for r in R]) for k in ("hour", "pace", "spacing"))
clear = np.array([float(r["peak"]) > max(5, 1.3 * float(r["second"])) and 2.2 < float(r["spacing"]) < 7 for r in R])


def company(weight, lo=NEAR[0], hi=NEAR[1], shift=0.0, skip=None):
    """sum of the weights of the trains lo to hi hours away from the hour of the train plus shift"""
    out = np.zeros(len(c["y"]))
    for u, n in enumerate(c["names"]):
        j = np.flatnonzero(place == n)
        for i in np.flatnonzero(c["rec"] == u):
            d = abs(hour[j] - c["hour"][i] - shift)
            k = j[(d >= lo) & (d <= hi)]
            if skip is not None and c["sized"][i]:
                k = k[~(clear[k] & (abs(spacing[k] - c["spacing"][i]) < skip))]
            out[i] = weight[k].sum()
    return out


def with_company(n, **k):
    d = dict(c, x=np.log2(1 + n))
    d.update(k)
    return d


one = np.ones(len(R))
print("Middle and mean by company, against the mean of the deployment")
u = c["rec"]
off = c["y"] - (np.bincount(u, c["y"]) / np.bincount(u))[u]
for name, m in (("all", every), ("own clicks 60%", c["clean"]), ("clear spacing", c["sized"])):
    print(f"  {name}:", ", ".join(f"{lo}-{hi}: {100 * np.expm1(off[k].mean()):+.1f}% ({k.sum()})" for lo, hi in ((0, 0), (1, 2), (3, 5), (6, 10), (11, 99)) for k in [m & (c["others"] >= lo) & (c["others"] <= hi)]))
print("Fast whales are easier to count: a neighbour weighs (its pace / 0.5 s) to a power")
for p in (0.7, 1.9, 3.0):
    d = with_company(company((pace / 0.5) ** p))
    say(f"  power {p}, all", slope(d, every)), say(f"  power {p}, own clicks 60%", slope(d, c["clean"]))
print("One whale counted as its own company: neighbours of like spacing (0.15 ms) left out")
say("  clear spacing", slope(with_company(company(one, skip=0.15)), c["sized"]))
print("Size and slow clickers")
say("  own clicks 60%, below 0.8 s", slope(c, c["clean"] & (c["pace"] < 0.8)))
k = c["clean"] & c["sized"]
say("  own clicks 60% and clear spacing", slope(c, k)), say("  the same, size taken out", slope(c, k, size))
say("  spacing 2.6 to 3.6 ms only", slope(c, c["sized"] & (c["spacing"] > 2.6) & (c["spacing"] < 3.6)))
k = c["sized"] & (c["pace"] < 0.8)
say("  clear spacing, below 0.8 s", slope(c, k)), say("  the same, size taken out", slope(c, k, size))
print("Is it the hour or the season?")
say("  company 23 to 25 h before instead", slope(with_company(company(one, 0, 1.1, -24)), every))
for name, block in (("week", 168), ("day", 24)):
    d = dict(c, rec=np.unique(c["rec"] * 100000 + c["hour"] // block, return_inverse=True)[1])
    say(f"  against trains of the same {name}", slope(d, every)), say(f"  the same, own clicks 60%", slope(d, c["clean"]))
print("Trains and places")
say("  company of one train or more", slope(c, c["others"] > 0))
for q in ("s1", "s3", "s6", "s7", "s9"):
    m = np.array([n.split("_")[1] == q for n in c["names"]])[c["rec"]]
    say(f"  {q} alone", slope(c, m)), say(f"  without {q}", slope(c, ~m)), say(f"  without {q}, own clicks 60%", slope(c, ~m & c["clean"]))
d = dict(c, week=np.unique(c["hour"] // 720, return_inverse=True)[1])
say("  blocks of 30 days", slope(d, every)), say("  blocks of 30 days, own clicks 60%", slope(d, c["clean"]))
