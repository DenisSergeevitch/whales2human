"""Checks chosen after the score of depth_gate.py. They change no verdict.

    python3 after.py D

1. Do the coda times sit on the depth records? If they did not, her codas would fall into the bands as her time does.
   We also move the depth record by 10 to 60 minutes and count again.
2. Inside the band the table still misses calls. We plant a gap on all calls of the others, take a share of them away
   and score what is left: for single codas (.075, T-1653 lists 777 of 840) and for whole exchanges (.09, its mean share .91).
   A gap counts as beyond chance if it is at least as large as the chance width of the real score (4.19 points),
   and as a no if it is smaller and stays under 10 points with that width added. A short cut, not the full rule.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import depth_gate as G  # noqa: E402

S = G.S


def alignment(D, rec):
    band, _ = G.bands(D, rec)
    known = np.isin(band, ("listed", "surface", "deeper than 200 m", "crosses the upper limit"))
    tags = sorted({q[2].tag for q in D.pairs if q[2].tag in rec})
    secs = np.zeros(3)
    for t in tags:
        p, fs, on = rec[t]
        z = p[int(on * fs):]
        secs += np.array([(z < G.TOP).sum(), ((z >= G.TOP) & (z <= G.DEEP)).sum(), (z > G.DEEP).sum()]) / fs
    start = np.array([rec[q[2].tag][0][int(q[2].start * rec[q[2].tag][1])] for q, k in zip(D.pairs, known) if k])
    own = np.array([(start < G.TOP).sum(), ((start >= G.TOP) & (start <= G.DEEP)).sum(), (start > G.DEEP).sum()])
    print("time on the whale, 21 tags: shallower than 2 m %.3f, 2 to 200 m %.3f, deeper %.3f (%.1f h)" % (*(secs / secs.sum()), secs.sum() / 3600))
    print("her first codas of the pairs, by depth at their start: %.3f, %.3f, %.3f (%d codas)" % (*(own / own.sum()), own.sum()))
    rng = np.random.default_rng(G.SEED + 1)
    moved = []
    for _ in range(200):
        n = np.zeros(3)
        for q, k in zip(D.pairs, known):
            if not k:
                continue
            p, fs, on = rec[q[2].tag]
            lo, span = int(on * fs), len(p) - int(on * fs)
            i = lo + (int(q[2].start * fs) - lo + int(rng.uniform(600, 3600) * fs)) % span
            n[0 if p[i] < G.TOP else 1 if p[i] <= G.DEEP else 2] += 1
        moved.append(n / n.sum())
    moved = np.array(moved)
    print("the same with the depth record moved by 10 to 60 minutes, 200 draws: %.3f, %.3f, %.3f; share at 2 to 200 m at most %.3f" % (
        *moved.mean(0), moved[:, 1].max()))


def thinned(D, oth, rng, share, whole):
    """The others' codas with a share taken away: single codas, or whole exchanges (runs with gaps under 120 s)."""
    out = []
    for o in oth:
        if len(o) and whole:
            o = o[np.argsort(o[:, 0])]
            run = np.cumsum(np.r_[0, np.diff(o[:, 0]) > 120])
            o = o[(rng.random(run[-1] + 1) >= share)[run]]
        elif len(o):
            o = o[rng.random(len(o)) >= share]
        out.append(o)
    return out


def missing(D, rec, half, trials=400):
    band, _ = G.bands(D, rec)
    keep = band == "listed"
    rng = np.random.default_rng(G.SEED + 2)
    for share, whole, name in ((.075, False, "7.5% of single codas"), (.09, True, "9% of whole exchanges"), (.20, False, "20% of single codas")):
        for d in (0, .10, -.10):
            found = no = 0
            for _ in range(trials):
                truth = D.moved(rng)
                y = D.y.copy()
                y[keep] = S.plant(D.y[keep], D.design(truth)[keep, 0], d, rng)
                seen = D.design(thinned(D, truth, rng, share, whole))
                e = (D.weights(seen, keep) @ y)[0]
                found += abs(e) >= half
                no += abs(e) < half and abs(e) + half < S.LIMIT
            print(f"missing {name}, planted {d:+.2f}: beyond chance {found / trials:.3f}, called no {no / trials:.3f}")


def main():
    table, depth = G.inputs(sys.argv[1])
    D = S.Data(S.sessions(S.load(str(table))))
    rec = G.records(depth)
    alignment(D, rec)
    missing(D, rec, half=0.0419)


if __name__ == "__main__":
    main()
