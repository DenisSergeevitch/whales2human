#!/usr/bin/env python3
"""How much less like itself one whale sounds after a silence (rule D of plan.md), from whales that click alone.

    python3 alone.py KEEP RATE alone.csv deployment [deployment ...]      RATE as in voice.py

A row for each run of clicks and each class of silence: pairs of groups of five clicks, sum of their likeness, sum of the likeness that two halves of these groups have.
No run goes on across a rest of the recorder. For that the head of every recording is read from the archive.
"""
import csv, pathlib, sys
import numpy as np
from multiprocessing import Pool
import voice

FIVE, LEAST, DEEP, SAME = 5, 12, 10., 6.                 # clicks in a group, clicks in a run, dB, dB
CLASSES = ((.6, 1.5), (1.5, 2.5), (2.5, 4.), (4., 6.), (6., 10.), (10., 30.))   # s of silence


def runs(t, s):
    """Clicks of one whale that nobody disturbs: regular, about equally loud, nothing between them but echoes and clicks 10 dB weaker."""
    i, n, o = 0, len(t), []
    while i < n - 1:
        r, lev = [i], s[i]
        while True:
            a = r[-1]; j = a + 1
            while j < n and (t[j] - t[a] < .06 or s[j] < lev - DEEP): j += 1
            if j >= n or not .2 < t[j] - t[a] < 1.6 or abs(s[j] - lev) > SAME: break
            if len(r) > 1 and not .7 < (t[j] - t[a]) / (t[a] - t[r[-2]]) < 1.43: break
            r.append(j); lev = .8 * lev + .2 * s[j]
        if len(r) >= LEAST: o.append(np.array(r)); i = r[-1] + 1
        else: i += 1
    return o


def alone(z, rate):
    """[start, clicks, spacing, level, [pairs, likeness, halves] for each class] for each run in one stretch."""
    k = np.argsort(z["t"]); t, s = z["t"][k], z["s"][k]; W, o = None, []
    for r in runs(t, s):
        if W is None: W = z["w"]
        m = voice.match(voice.align(W[k[r]])); b = np.arange(len(r) - FIVE + 1); O = voice.unit(np.stack([voice.row(m[i:i + FIVE:2], rate) for i in b])); E = voice.unit(np.stack([voice.row(m[i + 1:i + FIVE:2], rate) for i in b])); h = np.maximum((O * E).sum(1), 0)
        i, j = np.triu_indices(len(b), FIVE); q = t[r[j]] - t[r[i + FIVE - 1]]; L = voice.alike(O, E, i, j); G = np.sqrt(h[i] * h[j]); C = []
        for x, y in CLASSES: c = (q >= x) & (q < y); C += [int(c.sum()), round(float(L[c].sum()), 3), round(float(G[c].sum()), 3)]
        o.append([round(float(t[r[0]]), 2), len(r), round(float(np.median(np.diff(t[r]))), 3), round(float(np.median(s[r])), 1), *C])
    return o


HEAD = ["deployment", "file", "stretch", "start", "clicks", "spacing", "level"] + [f"{n}_{x:g}_{y:g}" for x, y in CLASSES for n in ("pairs", "alike", "halves")]


def parts(z, J, rate):
    """alone() for each part of a stretch between two rests of the recorder, J in seconds of the recording."""
    k = np.searchsorted(J - float(z["t0"]), z["t"], "right"); return [r for i in range(len(J) + 1) for r in alone({n: z[n][k == i] for n in ("t", "s", "w")}, rate)]


def one(a):
    import rests; p, rate, name = a; return p, parts(np.load(p), rests.rests(rests.pieces(name)), rate)


if __name__ == "__main__":
    import whale as w
    names = {(d, w.stamp(n)): n for d in sys.argv[4:] for n, _, _ in w.recordings(d)}; J = [(p, float(sys.argv[2]), names[d, p.stem[:15]]) for d in sys.argv[4:] for p in sorted((pathlib.Path(sys.argv[1]) / d).glob("*.npz"))]
    with Pool(4) as pool, open(sys.argv[3], "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow(HEAD); n = 0
        for p, o in pool.imap(one, J, chunksize=8):
            for r in o: W.writerow([p.parent.name, p.stem[:15], int(p.stem[16:]), *r]); n += 1
    print(n, "runs of one whale in", len(J), "stretches")
