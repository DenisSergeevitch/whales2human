"""Pace of sperm whales heard hours apart at eight deep recorders off eastern Canada. See plan.md.

    python3 score.py table FOLDER        pickles of scan.py in FOLDER/stnN -> trains.csv.gz, every train with 25 clicks or more
    python3 score.py count | power | score

The measure and the power are those of experiments/deep-gulf/pace.py, by @abarsegov (T-2666)."""
import csv
import glob
import gzip
import pickle
import re
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FS = 250000
TEST = 4, 5, 6, 13, 15, 16, 17, 19
NEAR, FAR, LATER = (0.5, 3.1), 0.15, (24.0, 72.0)         # hours apart; ms of difference in spacing; hours apart for the comparison
FULL = HERE / "trains.csv.gz"
CLEAN = HERE / "clean-trains.csv.gz"                      # every clean train: recorder, hour, pace
COLUMNS = "recorder file hour start end clicks pace jitter level meanwhile all_clicks noise spacing peak second".split()


def flat(m):
    """mean autocorrelation of the clicks less its smooth course, in units of its scatter"""
    z = np.convolve(m.astype(float), np.hanning(11) / np.hanning(11).sum(), "same")
    a = int(1.2 * FS / 1e3)
    v = z[a:2350]
    r = v - np.median(np.lib.stride_tricks.sliding_window_view(np.pad(v, 190, "edge"), 381), 1)
    return r / (1.4826 * np.median(abs(r)) + 1e-12), a


def spacing(stack, lo=1.7, hi=9.3):
    """time between the pulses of a click (ms) that both halves of the train show, its height, and the next highest peak"""
    (a, o), (b, _) = flat(stack[0]), flat(stack[1])
    k0 = int(lo * FS / 1e3) - o
    c = np.minimum(a, b)[k0:int(hi * FS / 1e3) - o]
    k = int(np.argmax(c))
    other = c.copy()
    other[max(0, k - 50):k + 51] = 0
    return (k + k0 + o) / FS * 1e3, c[k], other.max()


def table(folder):
    from ls import ls
    out, seen = [], set()
    for st in TEST:
        # two files with one MD5 sum count once, the first by station and name
        again = set()
        for d in ls(f"jasco/audio/jasco-esrf/stn{st}/", "/"):
            if isinstance(d, str) and ".250000." in d:
                for name, md5 in sorted(sums(d + "audio/")):
                    (again.add if md5 in seen else seen.add)(name if md5 in seen else md5)
        n = 0
        for path in sorted(glob.glob(f"{folder}/stn{st}/*.pkl")):
            for q in pickle.load(open(path, "rb")):
                if "error" in q or q["file"] in again:
                    continue
                m = re.match(r"(AMAR\d+)\.\d+\.(\d{8}T\d{6})Z", q["file"])
                h = (datetime.strptime(m[2], "%Y%m%dT%H%M%S") - datetime(2015, 1, 1)).total_seconds() / 3600
                for r, s in zip(q["trains"], q.get("stacks", [])):
                    if r[2] >= 25:
                        v = spacing(s)
                        n += 1
                        out.append([f"{m[1]}_stn{st}", q["file"], f"{h:.4f}", f"{r[0]:.1f}", f"{r[1]:.1f}", r[2], f"{r[3]:.4f}", f"{r[4]:.4f}", f"{r[5]:.1f}", r[10], q["clicks"], f"{q['noise']:.1f}", f"{v[0]:.3f}", f"{v[1]:.1f}", f"{v[2]:.1f}"])
        print(f"station {st}: {n} trains, {len(again)} files left out as repeats", flush=True)
    with gzip.GzipFile(HERE / "trains.csv.gz", "wb", mtime=0) as z:
        z.write((",".join(COLUMNS) + "\n" + "\n".join(",".join(map(str, r)) for r in out) + "\n").encode())
    print(len(out), "trains")


def sums(prefix):
    """names and MD5 sums of the files of one folder of the archive"""
    import json
    import urllib.parse
    import urllib.request
    token = ""
    while token is not None:
        q = {"prefix": prefix, "maxResults": "1000", "fields": "items(name,md5Hash),nextPageToken", **({"pageToken": token} if token else {})}
        d = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=120))
        yield from ((o["name"].split("/")[-1], o["md5Hash"]) for o in d.get("items", []))
        token = d.get("nextPageToken")


class Trains:
    def __init__(self, recorders=None, sized=True):
        # added after the score: without the full table (over 1 MiB, not committed) read the committed trains with a clear spacing
        # added after review: the trains of any size (D) need only the three columns of clean-trains.csv.gz, already clean
        short = not sized and not FULL.exists()
        R = list(csv.DictReader(gzip.open(FULL if FULL.exists() else CLEAN if short else HERE / "clear-trains.csv.gz", "rt")))
        d = {k: np.array([r[k] if k in ("recorder", "file") else float(r[k]) for r in R]) for k in (("recorder", "hour", "pace") if short else COLUMNS)}
        if short:
            d["spacing"] = np.zeros(len(R))                   # not used without a size
        ok = np.ones(len(R), bool) if short else (d["jitter"] < 0.045) & (d["pace"] < 1.2)
        if sized:
            ok &= (d["peak"] > 5) & (d["peak"] > 1.3 * d["second"]) & (d["spacing"] > 2.2) & (d["spacing"] < 9.0)
        self.d = {k: v[ok] for k, v in d.items()}
        self.rec = np.unique(self.d["recorder"], return_inverse=True)[1]
        self.h, self.sp, self.y = self.d["hour"], self.d["spacing"], np.log(self.d["pace"])
        self.week = np.unique(self.rec * 1000 + (self.h // 168).astype(int), return_inverse=True)[1]
        self.place = np.array([r.split("_")[1] for r in self.d["recorder"]])

    def usual(self, y, columns=()):
        """less the mean of the recorder, and less what the columns explain within recorders"""
        c = np.bincount(self.rec)
        off = lambda v: v - (np.bincount(self.rec, v) / c)[self.rec]
        y = off(y)
        if len(columns):
            X = np.column_stack([off(np.asarray(v, float)) for v in columns])
            y = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        return y

    def conditions(self):
        s = np.log(self.sp)
        return [s, s ** 2, np.log(self.d["all_clicks"]), self.d["noise"], self.d["level"], self.d["clicks"] / np.maximum(self.d["meanwhile"], self.d["clicks"])]

    def pairs(self, lags, differ=None, alike=None, elsewhere=False):
        """earlier and later train of one recorder, or of two recorders at different places"""
        I, J = [], []
        o = np.argsort(self.h, kind="stable")
        h = self.h[o]
        for a in range(len(o)):
            i, j = o[a], o[np.searchsorted(h, h[a] + lags[0]):np.searchsorted(h, h[a] + lags[1])]
            j = j[(self.place[j] != self.place[i]) if elsewhere else (self.rec[j] == self.rec[i])]
            if differ is not None:
                j = j[abs(self.sp[j] - self.sp[i]) >= differ]
            if alike is not None:
                j = j[abs(self.sp[j] - self.sp[i]) <= alike]
            I += [i] * len(j)
            J += list(j)
        return np.array(I, int), np.array(J, int)

    def sums(self, z, p, unit):
        i, j = p
        n = len(z)
        w = 1 / np.sqrt(np.bincount(np.r_[i, j], minlength=n)[i] * np.bincount(np.r_[i, j], minlength=n)[j])
        m = unit.max() + 1
        return np.array([np.bincount(unit[i], w * z[i] * z[j], m), np.bincount(unit[i], w * (z[i] ** 2 + z[j] ** 2) / 2, m)])


def across(T, lags):
    """pairs of two places, each once with the earlier train first, so that it counts to that train's week (plan).
    Two trains of the same hour keep the order of the table. Corrected after review: it was the order of the table for all"""
    i, j = T.pairs(lags, elsewhere=True)
    dt = T.h[j] - T.h[i]
    k = (dt > 0) | ((dt == 0) & (i < j))
    return i[k], j[k]


def draws(m, reps, seed=0):
    r = np.random.default_rng(seed)
    return np.array([np.bincount(r.integers(m, size=m), minlength=m) for _ in range(reps)], float)


def like(T, z, p, q=None, reps=4000, unit=None):
    """likeness of the pairs p, or likeness of p less that of q. Whole weeks of a recorder drawn"""
    unit = T.week if unit is None else unit
    D = draws(unit.max() + 1, reps)
    f = lambda s: (s[0].sum() / s[1].sum(), (D @ s[0]) / (D @ s[1]))
    a, A = f(T.sums(z, p, unit))
    if q is not None:
        b, B = f(T.sums(z, q, unit))
        a, A = a - b, A - B
    return a, *np.nanpercentile(A, [2.5, 97.5]), len(p[0]), len(set(p[0]) | set(p[1])), len(set(unit[p[0]]))


def say(name, r):
    print(f"{name:64s} {r[0]:+.2f} ({r[1]:+.2f} to {r[2]:+.2f}), {r[3]} pairs, {r[4]} trains, {r[5]} weeks", flush=True)
    return r


def count():
    T, U = Trains(), Trains(sized=False)
    n, l = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
    print(f"{len(U.y)} clean trains, {len(T.y)} with a clear spacing")
    print(f"different whales 0.5 to 3.1 h apart: {len(n[0])} pairs, {len(set(n[0]) | set(n[1]))} trains, {len(set(T.week[n[0]]))} weeks; 1 to 3 days apart: {len(l[0])} pairs")
    if len(n[0]):
        w = np.bincount(T.week[n[0]])
        print(f"heaviest week {w.max() / w.sum():.0%} of the pairs; by deployment", {str(r): int((T.d['recorder'][n[0]] == r).sum()) for r in np.unique(T.d["recorder"])})


def score():
    T = Trains()
    z, bare = T.usual(T.y), T.usual(T.y, T.conditions())
    near, later = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
    a = say("A  different whales, 0.5 to 3.1 h apart", like(T, z, near))
    b = say("B  that less different whales 1 to 3 days apart", like(T, z, near, later))
    c = say("C  A with size, crowd, noise, loudness and purity taken out", like(T, bare, near))
    U = Trains(sized=False)
    u = U.usual(U.y)
    d = None
    if len(set(U.place)) > 1:        # D needs the trains without a clear spacing too
        p = across(U, (-0.5, 0.5))
        if len(p[0]):
            d = say("D  other stations within half an hour, any size", like(U, u, p))
        say("   for comparison one deployment, 0.5 to 3.1 h apart, any size", like(U, u, U.pairs(NEAR)))
    print("A", "held" if a[1] > 0 else "not confirmed", "| B", "held" if b[1] > 0 else "not confirmed", "| C", "held" if c[1] > 0 else "not confirmed",
          "| D", "none" if d is None else "held" if d[2] < 0.10 else "not confirmed")
    print("VERDICT:", "no verdict, fewer than 15 weeks" if a[5] < 15 else "it holds here" if a[1] > 0 and b[1] > 0 else "not here at the Gulf's size" if a[2] < 0.08 else "undecided")
    print("Without a vote")
    say("  whales of like size (0.04 ms), 0.5 to 3.1 h apart", like(T, z, T.pairs(NEAR, alike=0.04)))
    say("  whales that differ by 0.25 ms", like(T, z, T.pairs(NEAR, 0.25)))
    loud = T.d["level"] >= 20
    say("  loud trains only", like(T, z, tuple(x[loud[near[0]] & loud[near[1]]] for x in near)))
    for lab, m in (("2.6 to 3.6 ms", (T.sp > 2.6) & (T.sp < 3.6)), ("4.3 ms or more", T.sp >= 4.3)):
        p = tuple(x[m[near[0]] & m[near[1]]] for x in near)
        if len(p[0]):
            say(f"  spacing {lab} only", like(T, z, p))
    for lo, hi in ((0.5, 1.6), (1.6, 3.1), (3.1, 6.1), (6.1, 12), (12, 24), (24, 72), (72, 240)):
        say(f"  different whales {lo} to {hi} h apart", like(T, z, T.pairs((lo, hi), FAR)))
    for r in np.unique(T.d["recorder"]):
        m = T.d["recorder"][near[0]] == r
        if m.sum() > 20:
            say(f"  {r}", like(T, z, tuple(x[m] for x in near), reps=1000))


def power(reps=200):
    T = Trains()
    near, later = T.pairs(NEAR, FAR), T.pairs(LATER, FAR)
    rng = np.random.default_rng(3)
    o = np.lexsort((T.h, T.rec))
    dt = np.r_[1e9, np.diff(T.h[o])]
    dt[np.r_[True, np.diff(T.rec[o]) != 0]] = 1e9
    for hour, week in ((0, 0), (0, .05), (.05, 0), (.10, 0), (.15, 0), (.20, .05)):
        v = []
        for _ in range(reps):
            x, e, a = np.empty(len(o)), rng.normal(size=len(o)), np.exp(-dt / 4)
            for k in range(len(o)):
                x[o[k]] = e[k] * np.sqrt(1 - a[k] ** 2) + (a[k] * x[o[k - 1]] if k else 0)
            z = T.usual(np.sqrt(hour) * x + np.sqrt(week) * rng.normal(size=T.week.max() + 1)[T.week] + np.sqrt(1 - hour - week) * rng.normal(size=len(o)))
            v.append((like(T, z, near, reps=300)[:3], like(T, z, near, later, reps=300)[:3]))
        v = np.array(v)
        print(f"share of the hours {hour:.2f} (fades in 4 h), of the week {week:.2f}: A {v[:, 0, 0].mean():+.2f}, held in {(v[:, 0, 1] > 0).mean():.0%}; B {v[:, 1, 0].mean():+.2f}, held in {(v[:, 1, 1] > 0).mean():.0%}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2])
    else:
        {"count": count, "power": power, "score": score}[sys.argv[1]]()
