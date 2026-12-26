"""Do sperm whales of the deep Gulf recorders click faster when more of them hunt around? See plan.md.

    python3 crowd.py supply | power | score"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DEEP = HERE.parent / "deep-gulf"
TEST = ("dep02", "dep03", "dep04")                        # November 2018 to June 2020
REPEATS = "dep04_s9", "20200402"                          # files from this day on repeat S7 of 2018 (#2700)
NEAR = 0.5, 3.1                                           # hours between the start of the whale's recording and of the others
CLAIM = -1.4                                              # % for each doubling: what T-2564 gives with this measure (arrays.py)
REPS = 4000


def load():
    R = [r for r in csv.DictReader(gzip.open(DEEP / "trains.csv.gz", "rt")) if r["recorder"].startswith(TEST)]
    R = [r for r in R if not (r["recorder"] == REPEATS[0] and r["file"] >= REPEATS[1])]
    known = {(r["place"], r["day"]) for r in csv.DictReader(open(DEEP / "known-days.csv"))}
    c = {k: np.array([float(r[k]) for r in R]) for k in "hour clicks pace jitter level meanwhile all_clicks noise spacing peak second".split()}
    rec = np.unique([r["recorder"] for r in R], return_inverse=True)
    file = np.unique([r["recorder"] + r["file"] for r in R], return_inverse=True)[1]
    even = c["jitter"] < 0.045
    c["others"] = np.zeros(len(R))
    for u in range(len(rec[0])):                          # even trains of any pace, in other recordings of this recorder
        k = np.flatnonzero(rec[1] == u)
        h = np.sort(c["hour"][k[even[k]]])
        n = lambda a, b: np.searchsorted(h, b, "right") - np.searchsorted(h, a, "left")
        t = c["hour"][k]
        c["others"][k] = n(t - NEAR[1], t - NEAR[0]) + n(t + NEAR[0], t + NEAR[1])
    c["pure"] = c["clicks"] / np.maximum(c["meanwhile"], c["clicks"])
    near = np.array([(r["recorder"].split("_")[1], str(int(h // 24))) in known for r, h in zip(R, c["hour"])])
    ok = even & (c["pace"] < 1.2) & ~near
    c = {k: v[ok] for k, v in c.items()}
    c["rec"], c["file"], c["names"] = rec[1][ok], file[ok], rec[0]
    c["week"] = np.unique(c["hour"] // 168, return_inverse=True)[1]
    c["x"], c["y"] = np.log2(1 + c["others"]), np.log(c["pace"])
    c["clean"] = c["pure"] >= 0.6                         # hardly mixed with another whale
    c["sized"] = (c["peak"] > 5) & (c["peak"] > 1.3 * c["second"]) & (c["spacing"] > 2.2) & (c["spacing"] < 7)
    return c


def slope(c, m, taken=(), y=None, reps=REPS):
    """% change of the interval for each doubling; within recorders, recordings weigh alike, calendar weeks drawn"""
    y = (c["y"] if y is None else y)[m]
    u, k, f = c["rec"][m], c["week"][m], c["file"][m]
    w = 1 / np.bincount(f)[f]
    s = np.maximum(np.bincount(u, w), 1e-9)
    off = lambda v: v - (np.bincount(u, w * v) / s)[u]
    x, y = off(c["x"][m]), off(y)
    if len(taken):
        Z = np.column_stack([off(v[m]) for v in taken])
        q = np.sqrt(w)[:, None]
        x, y = (v - Z @ np.linalg.lstsq(Z * q, v * q[:, 0], rcond=None)[0] for v in (x, y))
    n = c["week"].max() + 1
    a, b = np.bincount(k, w * x * y, n), np.bincount(k, w * x * x, n)
    D = np.random.default_rng(0).multinomial(n, np.ones(n) / n, size=reps)
    d = 100 * np.expm1((D @ a) / (D @ b))
    return 100 * np.expm1(a.sum() / b.sum()), *np.percentile(d, [2.5, 97.5]), m.sum(), len(set(f)), len(set(k)), d


def say(name, r):
    print(f"{name:58s} {r[0]:+.1f}% ({r[1]:+.1f} to {r[2]:+.1f}), {r[3]} trains, {r[4]} recordings, {r[5]} weeks", flush=True)
    return r


def verdict(a, b):
    if a[2] < 0:
        return "HELD" if b[2] < 0 else "HELD FOR ALL, NOT FOR THE CLEAN ONES"
    if a[1] > 0:
        return "THE OPPOSITE"
    return "NOT SEEN, AND THE CLAIMED SIZE EXCLUDED" if a[1] > CLAIM else "NOT CONFIRMED"


def supply():
    c = load()
    a = c["clean"]
    for name, m in (("all", a | True), ("six of ten clicks are its own", a), ("clear spacing", c["sized"])):
        print(f"{name}: {m.sum()} trains, {len(set(c['file'][m]))} recordings, {len(set(c['week'][m]))} calendar weeks; even trains in the recordings around, 10, 25, 50, 75, 90%: {np.percentile(c['others'][m], [10, 25, 50, 75, 90])}; none in {(c['others'][m] == 0).sum()}")
    print({str(n): int((c["rec"] == u).sum()) for u, n in enumerate(c["names"])})


def power(reps=300):
    """the paces of a recorder moved along by a random number of trains, then an effect planted"""
    c, rng = load(), np.random.default_rng(1)
    o = np.lexsort((c["hour"], c["rec"]))
    for e in (0, -0.5, -1.0, -1.4, -2.3):
        v = []
        for _ in range(reps):
            y = np.empty(len(o))
            for u in np.unique(c["rec"]):
                k = o[c["rec"][o] == u]
                y[k] = np.roll(c["y"][k], rng.integers(len(k) // 10, len(k) - len(k) // 10))
            y += np.log1p(e / 100) * c["x"]
            v.append([slope(c, m, y=y, reps=400)[:3] for m in (c["clean"] | True, c["clean"])])
        v = np.array(v)
        got = [verdict(*r) for r in v]
        print(f"planted {e:+.1f}%: found {v[:, 0, 0].mean():+.2f}, width {np.mean(v[:, 0, 2] - v[:, 0, 1]):.1f}, planted value inside {np.mean((v[:, 0, 1] <= e) & (v[:, 0, 2] >= e)):.0%};", ", ".join(f"{g.lower()} {got.count(g) / reps:.0%}" for g in sorted(set(got))), flush=True)


def score():
    c = load()
    every = c["clean"] | True
    a, b = say("A  all trains", slope(c, every)), say("B  six of ten clicks are its own", slope(c, c["clean"]))
    print("  ->", verdict(a, b))
    s = np.log(c["spacing"])
    p, q = say("C  clear spacing", slope(c, c["sized"])), say("C  the same, size taken out", slope(c, c["sized"], (s, s ** 2)))
    d = np.percentile(q[6] - p[6], [2.5, 97.5])
    print(f"   size changes it by {q[0] - p[0]:+.1f} points ({d[0]:+.1f} to {d[1]:+.1f})")
    print("Without a vote")
    say("  eight of ten clicks are its own", slope(c, c["pure"] >= 0.8))
    say("  noise and loudness taken out", slope(c, every, (c["noise"], c["level"])))
    say("  intervals below 0.8 s", slope(c, c["pace"] < 0.8))
    t = 2 * np.pi * c["hour"] / 8766
    say("  a yearly curve taken out", slope(c, every, (np.sin(t), np.cos(t))))
    for u, n in enumerate(c["names"]):
        say(f"  {n}", slope(c, c["rec"] == u))
    for lo, hi in ((0, 0), (1, 2), (3, 5), (6, 10), (11, 999)):
        m = (c["others"] >= lo) & (c["others"] <= hi)
        print(f"  {lo} to {hi} trains around: middle interval {np.exp(np.median(c['y'][m])):.3f} s, {m.sum()} trains")


if __name__ == "__main__":
    {"supply": supply, "power": power, "score": score}[sys.argv[1]]()
