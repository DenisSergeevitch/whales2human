#!/usr/bin/env python3
"""Do rows that sound at the same time sound alike only because the clicks of the one stand in the voice of the other? Counted after the answer, for a doubt of the agent that tried to refute the page.

    python3 clean.py LIST.csv KEEP PROCESSES > CLEAN.csv

For each pair of rows that sound at the same time (chosen as in near.py) both voices are made once more: that of the first row only from clicks before the second one begins, that of the second only from clicks after the first has ended.
At least four clicks each are needed, and 25 ms lie between them and the other row, as much sound as a voice takes. kind: together. both: for how many seconds the rows sound together. inside: clicks of the one inside the other, the smaller number. one, two: clicks used.
For comparison (kind: control) two rows of the same stretch that do not sound together, 3 to 10 s apart, lose as many clicks at the same places: the last ones of the first row and the first ones of the second. If their likeness falls as well, the fall comes from the fewer clicks.
alike, clear: with all clicks. alike_apart, clear_apart: with these clicks only. The same with 3086 for the voice of T-3086. clear is the product of the two clearnesses."""
import csv, pathlib, pickle, sys, time
from multiprocessing import Pool
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "own-clicks")]
import listen, ear
sys.path.append(str(HERE)); import hear, near as N, voice as V
APART = V.WHOLE                                                      # s


def both_ways(y, t0, fs, rows, read, some):
    """likeness and clearness of two rows with all clicks and with some of them, by our voice and by that of T-3086"""
    v = [V.pair(y, t0, t[c], db[c], fs) for (t, db), c in zip(read, some)]; l = [hear.letters(y, t0, t[c], fs) for (t, _), c in zip(read, some)]
    if None in v or None in l: return None
    v = [tuple(V.voice(z, fs) for z in u) for u in v]; l = [tuple(map(N.old, u)) for u in l]; f = [tuple(map(N.old, r["letters"])) for r in rows]; g = [r["v"] for r in rows]
    return [f"{z:.4f}" for q in (g, v, f, l) for z in (V.alike(*q), V.clear(q[0]) * V.clear(q[1]))]


def one(a):
    d, stem, k, keep = a; A = [r for r in N.usable(pickle.load(open(pathlib.Path(keep) / f"{d}_{stem}_{k:02d}.pkl", "rb"))["rows"]) if r["level"] >= N.LOUD]; G = []
    for i, p in enumerate(A):
        for q in A[i + 1:]:
            both = min(p["t"][-1], q["t"][-1]) - q["t"][0]
            if both > N.BOTH and not N.shadow(p, q): G.append((p, q, both))
    G = [G[i] for i in sorted(np.random.default_rng(1).permutation(len(G))[:60])]
    if not any((p["t"] < q["t"][0] - APART).sum() > 3 and (q["t"] > p["t"][-1] + APART).sum() > 3 for p, q, _ in G): return []
    w = listen.sea(d); name, size = listen.files(d)[stem]; b = min(w.length(name), listen.STEP * (k + 1)); x, t0 = w.sound(name, size, max(0., listen.STEP * k - 2), min(w.length(name), b + 12)); y = listen.flat(x, w); s = ear.Sound(y, w.F4, t0); D = {}
    for O, _, _ in ear.calls(s, ear.PLACE): t, db, *_ = listen.mend(y, w.F4, t0, s, O); D[round(float(t[0]), 6), len(t)] = t, db
    o, lot = [], np.random.default_rng([2, k])
    for p, q, both in G:
        m, n = D.get((round(float(p["t"][0]), 6), len(p["t"]))), D.get((round(float(q["t"][0]), 6), len(q["t"])))
        if m is None or n is None: continue
        i, j = m[0] < n[0][0] - APART, n[0] > m[0][-1] + APART
        if i.sum() < 4 or j.sum() < 4: continue
        k_ = both_ways(y, t0, w.F4, (p, q), (m, n), (i, j))
        if k_ is None: continue
        inside = min(((q["t"] >= p["t"][0]) & (q["t"] <= p["t"][-1])).sum(), ((p["t"] >= q["t"][0]) & (p["t"] <= q["t"][-1])).sum())
        o.append([d, stem, k, "together", f"{both:.2f}", inside, int(i.sum()), int(j.sum()), *k_]); x_, y_ = int((~i).sum()), int((~j).sum())
        far = [(a, b) for a in A for b in A if 3 <= b["t"][0] - a["t"][-1] < 10 and len(a["t"]) - x_ >= 4 and len(b["t"]) - y_ >= 4]
        for z in lot.permutation(len(far))[:5]:
            a, b = far[z]; m, n = D.get((round(float(a["t"][0]), 6), len(a["t"]))), D.get((round(float(b["t"][0]), 6), len(b["t"])))
            if m is None or n is None: continue
            i, j = np.arange(len(m[0])) < len(m[0]) - x_, np.arange(len(n[0])) >= y_; k_ = both_ways(y, t0, w.F4, (a, b), (m, n), (i, j))
            if k_ is not None: o.append([d, stem, k, "control", "0.00", 0, int(i.sum()), int(j.sum()), *k_]); break
    return o


if __name__ == "__main__":
    L = list(csv.DictReader(open(sys.argv[1]))); [listen.files(d) for d in sorted({r["deployment"] for r in L})]; W = csv.writer(sys.stdout, lineterminator="\n"); W.writerow("deployment file stretch kind both inside one two alike clear alike_apart clear_apart alike_3086 clear_3086 alike_3086_apart clear_3086_apart".split())
    with Pool(int(sys.argv[3])) as p:
        for o in p.imap(one, [(r["deployment"], r["file"], int(r["stretch"]), sys.argv[2]) for r in L]): W.writerows(o); sys.stdout.flush()
