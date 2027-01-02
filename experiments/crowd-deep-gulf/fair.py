"""Do the limits of the plan favour fast whales in crowded hours? Chosen after the score.   python3 fair.py

25 clicks take a slow whale 30 s and a fast one 12 s, and a fast whale reaches 60% of all clicks more easily. Both limits are replaced by some that do not ask for the pace: a train of 30 s or more (25 clicks at the slowest pace allowed, 1.2 s) and the foreign clicks for each second of the train."""
import csv
import gzip

import numpy as np

from crowd import DEEP, NEAR, REPEATS, TEST, load, say, slope

R = [r for r in csv.DictReader(gzip.open(DEEP / "trains.csv.gz", "rt")) if r["recorder"].startswith(TEST)]
R = [r for r in R if not (r["recorder"] == REPEATS[0] and r["file"] >= REPEATS[1])]
known = {(r["place"], r["day"]) for r in csv.DictReader(open(DEEP / "known-days.csv"))}
ok = np.array([float(r["jitter"]) < 0.045 and float(r["pace"]) < 1.2 and (r["recorder"].split("_")[1], str(int(float(r["hour"]) // 24))) not in known for r in R])
v = {k: np.array([float(r[k]) for r in R]) for k in ("hour", "start", "end", "clicks", "meanwhile", "jitter", "pace")}
name = np.array([r["recorder"] for r in R])
last = v["end"] - v["start"]
c = load()
assert ok.sum() == len(c["y"]) and np.allclose(np.log(v["pace"][ok]), c["y"])
length, foreign = last[ok], np.maximum(v["meanwhile"] - v["clicks"], 0)[ok] / last[ok]
even = v["jitter"] < 0.045


def around(m, weight=None):
    out, w = np.zeros(len(c["y"])), np.ones(len(R)) if weight is None else weight
    for u, n in enumerate(c["names"]):
        j = np.flatnonzero((name == n) & m)
        for i in np.flatnonzero(c["rec"] == u):
            d = abs(v["hour"][j] - c["hour"][i])
            out[i] = w[j[(d >= NEAR[0]) & (d <= NEAR[1])]].sum()
    return np.log2(1 + out)


print("length of a train (s), 10, 50, 90%:", np.percentile(length, [10, 50, 90]).round(1), "| foreign clicks a second, 10, 25, 50%:", np.percentile(foreign, [10, 25, 50]).round(2))
g = dict(c, x=around(even & (last >= 30)))
size = np.log(c["spacing"]), np.log(c["spacing"]) ** 2
for limit in (0, 20, 30, 45, 60):
    say(f"trains of {limit} s or more, company as planned", slope(c, length >= limit))
say("company counted from trains of 30 s or more", slope(g, length > 0))
say("both 30 s or more", slope(g, length >= 30))
for f in (0.25, 0.5, 1.0, 2.0):
    say(f"under {f} foreign clicks a second, company as planned", slope(c, foreign < f))
    say("  and both 30 s or more", slope(g, (foreign < f) & (length >= 30)))
m = c["sized"] & (length >= 30)
say("clear spacing, both 30 s or more", slope(g, m)), say("  the same, size taken out", slope(g, m, size))
print("the planned 60% where the limit is pushed on made-up whales: each clean train keeps its company and its foreign clicks a second and gets the pace of a random train of its deployment")
rng, out = np.random.default_rng(2), []
for _ in range(200):
    y = np.empty(len(c["y"]))
    for u in range(len(c["names"])):
        k = c["rec"] == u
        y[k] = rng.permutation(c["y"][k])
    out.append([slope(c, np.exp(-y) / (np.exp(-y) + foreign) >= q, y=y, reps=2)[0] for q in (0.6, 0.8)])
out = np.array(out)
for i, q in enumerate((0.6, 0.8)):
    print(f"  {q:.0%}: slope from the limit alone {out[:, i].mean():+.1f}% ({np.percentile(out[:, i], 2.5):+.1f} to {np.percentile(out[:, i], 97.5):+.1f})")
print("fast whales easier to count: every neighbour of 30 s or more weighs (its pace / 0.5 s) to a power")
for p in (0.7, 1.3, 1.9, 3.0):
    h = dict(c, x=around(even & (last >= 30), (v["pace"] / 0.5) ** p))
    say(f"  power {p}, trains of 30 s or more", slope(h, length >= 30))
    say(f"  power {p}, clear spacing, size taken out", slope(h, m, size))
