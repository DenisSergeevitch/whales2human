#!/usr/bin/env python3
"""The blind look at the lines (plan.md, without a vote). 40 encounters by lot, two pictures each: 20 minutes from the call on, and 20 minutes from another moment by lot. All in random order, without a word on what they are.

    python3 blind_lines.py draw KEEP FOLDER OUT              KEEP: what around.py kept. FOLDER: the tables of turn.py. OUT gets sheets of six pictures and key.csv
    python3 blind_lines.py count OUT/key.csv words.txt       words.txt: "17 down" for every picture: down, up, both, level or nothing, from 6 to 18 minutes
"""
import csv, pathlib, sys
import numpy as np
import turn as T
import leaving as l

MANY, LONG = 40, 1200.


def draw(keep, folder, out):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap; from scipy.ndimage import gaussian_filter
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); E = {r["encounter"]: r for r in T.read(folder)}; A = T.table(folder, "net"); g = np.random.default_rng(20261228); J = []
    for c in g.choice(sorted(A, key=int), min(MANY, len(A)), replace=False): J += [(c, 0), (c, int(g.choice(A[c][2])))]
    J = [J[i] for i in g.permutation(len(J))]; ramp = LinearSegmentedColormap.from_list("b", ["#ffffff", "#cfe2fa", "#7fb2ee", "#257de0", "#0e3f7a"]); kept = {}
    for f in pathlib.Path(keep).glob(f"*_{T.BEFORE:.0f}.npz"): d, c, _ = f.stem.rsplit("_", 2); kept.setdefault(d, []).append((float(c), f))
    with open(out / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["number", "encounter", "moment"]); W.writerows((i + 1, *j) for i, j in enumerate(J))
    for p in range(0, len(J), 6):
        fig, ax = plt.subplots(3, 2, figsize=(20, 18), dpi=70)
        for q in ax.flat: q.axis("off")
        for i, q in zip(range(p, min(p + 6, len(J))), ax.flat):
            c, m = J[i]; r = E[c]; f = min(kept[r["deployment"]], key=lambda x: abs(x[0] - float(r["clock"])))[1]; y = np.load(f); a, b = T.BEFORE + m, T.BEFORE + m + LONG; k = (y["t"] >= a - 5) & (y["t"] < b + 5); S = dict(L=y["L"][int(a * l.FB):int((b + 5) * l.FB)], t=y["t"][k] - a, s=y["s"][k]); A_, N = l.table(S, LONG); M = gaussian_filter((A_ / np.maximum(N, 1)).T, (1., 1.))
            q.axis("on"); q.imshow(M, origin="upper", aspect="auto", extent=[0, LONG / 60, l.FAR, 0], cmap=ramp, vmin=0, vmax=max(.35, np.percentile(M[25:], 99.7)), interpolation="nearest"); q.set_title(i + 1, loc="left", fontsize=12); q.set_xticks(range(0, 21, 2)); q.axvline(6, c="#f47230", lw=1); q.axvline(18, c="#f47230", lw=1); q.grid(alpha=.25)
        plt.tight_layout(pad=.5); plt.savefig(out / f"lines{p // 6 + 1:02d}.png"); plt.close(fig)
    print(len(J), "pictures")


def count(key, words):
    from math import comb
    W = dict(x.split() for x in open(words) if x.strip()); K = {}; val = dict(down=1, up=-1, both=0, level=0, nothing=0)
    for r in csv.DictReader(open(key)): K.setdefault(r["encounter"], {})["call" if r["moment"] == "0" else "other"] = W[r["number"]]
    for k in ("call", "other"): v = [q[k] for q in K.values()]; print(f"{k}: " + ", ".join(f"{w} {v.count(w)}" for w in val))
    d = [val[q["call"]] - val[q["other"]] for q in K.values()]; up, dn = sum(x > 0 for x in d), sum(x < 0 for x in d); n = up + dn; print(f"more down after the call in {up} pairs, more down after the other moment in {dn}, the same in {len(d) - n}; chance of as many by lot {sum(comb(n, i) for i in range(up, n + 1)) / 2 ** n:.3g}")


if __name__ == "__main__": dict(draw=draw, count=count)[sys.argv[1]](*sys.argv[2:])
