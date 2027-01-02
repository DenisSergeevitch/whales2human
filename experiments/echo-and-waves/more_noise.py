#!/usr/bin/env python3
"""Can noise alone make the tail longer? Real sound of quiet days, with more noise laid over it, through every step again.

    python3 more_noise.py pieces.pkl waves.csv noise.csv > more_noise.txt      reads four minutes of up to 28 encounters from the archive

Of every recorder with three encounters or more the two quietest are taken, and of them the four minutes with the most good pieces.
The noise laid over is by chance, with the spectrum of the quiet sound itself, so that the noise becomes 6 or 12 dB louder. The pieces stay where they were found.
"""
import csv
import pickle
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import smear as s
import whale as w

LOUDER = (0, 6, 12)                             # dB
LONG = 240.                                     # s


def extra(x, rng):
    """Noise by chance with the middle spectrum of this sound."""
    n = 4096
    P = np.median(np.abs(np.fft.rfft(x[:len(x) // n * n].reshape(-1, n) * np.hanning(n), axis=1)[::7]) ** 2, 0) / np.log(2) / (n * 3 / 8)
    out = np.empty(len(x), np.float32)
    for a in range(0, len(x), 1 << 20):
        z = rng.normal(size=min(1 << 20, len(x) - a)).astype("f4")
        F = np.fft.rfft(z)
        out[a:a + len(z)] = np.fft.irfft(F * np.sqrt(np.interp(np.linspace(0, 1, len(F)), np.linspace(0, 1, len(P)), P)), len(z))
    return out


def one(job):
    call, dep, begin, G = job
    F = w.recordings(dep)
    C = np.array([w.clock(n) for n, _, _ in F])
    i = int(np.searchsorted(C, begin, side="right")) - 1
    name, size, _ = F[i]
    a = begin - C[i]
    if a < 1.5 or a + LONG + 1.5 > w.length(name):
        return []
    x, t0 = w.sound(name, size, a - 1.3, a + LONG + 1.3)
    more, out = extra(x, np.random.default_rng(int(begin))), []
    for db in LOUDER:
        z = w.clicks(x + np.float32(np.sqrt(10 ** (db / 10) - 1)) * more)
        E = 10 ** (z["L"].astype("f8") / 40)
        for g in G:                             # g holds the middle in s from the beginning of the four minutes
            q = s.course(dict(t=z["t"], s=z["s"]), E, g["mid"] + a - t0, g["ms"], g["way"])
            if q:
                e, c = s.fit(q[0]), s.fit(q[1])
                out.append((call, g["mid"], db, e["T"], e["out"], c["T"], q[2]))
    return out


if __name__ == "__main__":
    noise = {r["call"]: float(r["noise"]) for r in csv.DictReader(open(sys.argv[3]))}
    by = defaultdict(list)
    for r in csv.DictReader(open(sys.argv[2])):
        by[r["deployment"]].append((noise[r["call"]], r["call"]))
    quiet = {c for g in by.values() if len(g) >= 3 for _, c in sorted(g)[:2]}
    have = defaultdict(list)
    for z in pickle.load(open(sys.argv[1], "rb")):
        if z["call"] in quiet and z["out"] >= s.FIT and s.SHORT < z["T"] < s.LONG and z["ms"] >= s.EARLY:
            have[z["call"]].append(z)
    jobs = []
    for call, g in sorted(have.items()):
        m = np.array([z["mid"] for z in g])
        a = max(np.arange(60, 8100, 60.), key=lambda a: np.sum((m >= a + 30) & (m <= a + LONG - 30)))
        jobs.append((call, g[0]["dep"], g[0]["clock"] - 4080 + a, [dict(mid=z["mid"] - a, ms=z["ms"], way=z["way"]) for z in g if a + 30 <= z["mid"] <= a + LONG - 30]))
    with Pool(4) as pool:
        R = [r for one_ in pool.imap(one, jobs, chunksize=1) for r in one_]
    T = {(r[0], r[1], i, r[2]): r for i, r in enumerate(R)}
    P = defaultdict(dict)
    count = defaultdict(int)
    for r in R:
        k = (r[0], r[1], count[r[0], r[1], r[2]])
        count[r[0], r[1], r[2]] += 1
        P[k][r[2]] = r
    print(f"{len({k[0] for k in P})} quiet encounters, {len(P)} pieces of one minute")
    for db in LOUDER[1:]:
        both = [(p[0], p[db]) for p in P.values() if 0 in p and db in p and p[0][4] >= s.FIT and p[db][4] >= s.FIT]
        enc = defaultdict(list)
        for a, b in both:
            enc[a[0]].append((np.log(b[3] / a[3]), np.log(b[5] / a[5])))
        d = np.array([np.median(v, 0) for v in enc.values()])
        lo, hi = np.exp(np.quantile([np.mean(d[np.random.default_rng(i).integers(0, len(d), len(d))], 0) for i in range(2000)], [.025, .975], axis=0))
        m = np.exp(d.mean(0))
        print(f"noise {db} dB louder: the tail of the echo becomes {m[0]:.2f} times as long ({lo[0]:.2f} to {hi[0]:.2f}), that of the click itself {m[1]:.2f} times ({lo[1]:.2f} to {hi[1]:.2f}); {len(both)} pieces in {len(d)} encounters still stand out")
