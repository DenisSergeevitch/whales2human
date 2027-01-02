#!/usr/bin/env python3
"""Does the program mix up the two kinds of end? Counted after the answer. The laid rows of laid.py once more, number by number the same, and this time we write down what kind of end was read.

    python3 ends.py LIST.csv KEEP_PRACTICE DONORS.pkl FIRST LAST PROCESSES > ENDS.csv        as for laid.py

kind: the end that we laid. read: the end that was read, as in near.py, or `not found`, or `too short` if fewer than nine clicks, no opening like W01's or less than 22 dB were left. sure: 1 if the end counts as sure in the test.
lost: laid clicks after the last one that was read. near: other rows that begin within 10 s of the end."""
import csv, pathlib, sys
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "own-clicks")]
import listen
sys.path.append(str(HERE)); import laid as L, hear, near as N
L.listen, L.hear = listen, hear


def begin(*a): L.start(*a)


def one(n):
    g = np.random.default_rng([20261230, n]); q = L.PLACES[g.integers(len(L.PLACES))]; d, gulf = q["deployment"], q["deployment"][:3] == "dep"; w = listen.sea(d); k = ("slow", "pace")[n % 2]; A = L.ROWS[k][g.integers(len(L.ROWS[k]))]; both = L.ROWS[("slow", "pace")[g.integers(2)]]; B = both[g.integers(len(both))]; lag = float(g.uniform(N.REST, N.NEAR))
    a = 4 + np.r_[0, np.cumsum(A)]; b = a[-1] + lag + np.r_[0, np.cumsum(B)]; long = a[-1] + N.NEAR + 14; u = 240. * int(q["stretch"]) + g.uniform(2, max(3, 238 - long)); name, size = listen.files(d)[q["file"]]; x, t0 = w.sound(name, size, u, min(w.length(name), u + long)); x = np.array(x[int((u - t0) * w.FS):][:int(long * w.FS)], "f4")
    if len(x) < (long - 1) * w.FS or not np.abs(x).max(): return None
    like = [c for c in L.DONORS if (c["deployment"][:3] == "dep") == gulf]; clicks = like[g.integers(len(like))]["clicks"]; p, top = L.place(g), float(g.uniform(22, 34)); x = L.lay(x, w, g, clicks, a, top, p)
    if n % 3 > 0: x = L.lay(x, w, g, clicks, b, top + float(g.normal(0, 2)), p)
    R = N.usable(hear.rows(x, 0., w, 0., long)); m, i = max(((sum(np.abs(a - s).min() < .0015 for s in r["t"]), i) for i, r in enumerate(R)), default=(0, -1)); near = sum(j != i and abs(r["t"][0] - a[-1]) < N.NEAR for j, r in enumerate(R))
    if i < 0 or m < max(5, .5 * len(R[i]["t"])): return n, k, "not found", 0, "", near
    r = R[i]; e = r["t"][-1]
    if not r["opens"] or len(r["t"]) < 9 or r["level"] < N.LOUD: return n, k, "too short", 0, "", near
    return n, k, N.kind(r), int(r["goes_on"] < 3 and not any(abs(s["t"][0] - e) < N.REST for s in R if s is not r)), int((a > e + .0015).sum()), near


if __name__ == "__main__":
    table, keep, donors, first, last, procs = sys.argv[1:7]; [listen.files(d) for d in sorted({r["deployment"] for r in csv.DictReader(open(table))})]; w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow("number kind read sure lost near".split())
    with Pool(int(procs), initializer=begin, initargs=(table, keep, donors)) as p:
        for o in p.imap(one, range(int(first), int(last)), 4):
            if o: w.writerow(o); sys.stdout.flush()
