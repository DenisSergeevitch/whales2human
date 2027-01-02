#!/usr/bin/env python3
"""Pictures of marks for the blind look.   python3 cards.py DATA"""
import csv, pathlib, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from multiprocessing import get_context
from score import Sound, PAST, TO, REPO
from front import w
D = pathlib.Path(sys.argv[1]); size = {r["file"]: int(r["size"]) for r in csv.DictReader(open(D / "all.csv"))}


def card(job):
    n, f, at = job; out = D / "cards" / f"{n:03d}.png"
    if out.exists(): return
    x, t0 = w.sound(f, size[f], max(0, at - 6), at + 8); x = x[:int(w.FS * 16)]; z = w.clicks(x); G = [r for r in w.groups(z) if abs(r["T"][0] + t0 - at) < .6]; T = G[0]["T"] + t0 - at if G else np.array([0.]); t = np.arange(len(z["L"])) / w.FB + t0 - at; fig, a = plt.subplots(3, 1, figsize=(15, 9), gridspec_kw=dict(height_ratios=[1, 1, 1.1]))
    for k, (lo, hi) in enumerate(((-6, 8), (-1.2, 2.4))):
        q = (t >= lo) & (t < hi); a[k].vlines(t[q], 0, z["L"][q] / 4, lw=.5, color="k"); a[k].plot(T, np.full(len(T), 43), "v", color="tab:red", ms=6); a[k].set(xlim=(lo, hi), ylim=(0, 46), ylabel="dB over noise")
        s = z["t"] + t0 - at; q = (s >= lo) & (s < hi); a[k].plot(s[q], z["s"][q], ".", color="tab:blue", ms=5)
    if G:
        i = G[0]["i"]
        for j, u in enumerate(i[:9]): a[2].plot(np.arange(300) / w.F4 * 1e3 + j * 6.5, z["w"][u][:300] / 127., lw=.6)
        near = [u for u in range(len(z["t"])) if u not in i and -1.5 < z["t"][u] + t0 - at < T[-1] + 1.5][:8]
        for j, u in enumerate(near): a[2].plot(np.arange(300) / w.F4 * 1e3 + j * 6.5, z["w"][u][:300] / 127. - 2.2, lw=.6, color="grey")
        a[2].set(ylabel="above: marked clicks\nbelow, grey: other clicks near", yticks=[])
    fig.suptitle(f"card {n}   gaps of the marked clicks, ms: " + " ".join(f"{v:.0f}" for v in np.diff(T) * 1e3)); fig.tight_layout(); fig.savefig(out, dpi=65); plt.close(fig)


if __name__ == "__main__":
    (D / "cards").mkdir(exist_ok=True); J = []
    rows = {r["block"]: r for r in csv.DictReader(open(D / "pool.csv"))}
    for f in sorted((D / "ridges").glob("pool_*.npz")):
        s = Sound(f); b = f.stem[5:]; g = s.codas[s.codas[:, 5] > 0]; u = [t for t in np.sort(g[:, 0]) if s.whole(t - PAST, t + TO + 30)][:4]
        for t in u:
            for k in ("before", "middle", "after"):
                name = rows[b][k]; c = w.clock(name) - s.zero
                if c <= t < c + 3600: J.append(["fresh", b, round(float(t), 4), name, round(float(t - c), 4)]); break
    g = np.random.default_rng(11); L = list(csv.DictReader(open(REPO / "experiments/group-turns/looks.csv"))); C = {f"{r['file']}@{float(r['start']):.4f}": r for r in csv.DictReader(open(REPO / "experiments/group-turns/calls.csv"))}; stem = {r["file"][-len("20180714_012246Z.flac"):][:15] + r["deployment"]: r["file"] for r in csv.DictReader(open(D / "all.csv"))}
    for word in ("call", "not"):
        k = [r for r in L if r["eye"] == word]
        for i in g.permutation(len(k))[:15]: r = C[k[i]["call"]]; J.append([word, "", "", stem[r["file"] + r["deployment"]], float(r["start"])])
    J = [J[i] for i in g.permutation(len(J))]
    with open(D / "cards-key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("card what block at file start".split()); W.writerows([n, *j] for n, j in enumerate(J))
    with get_context("fork").Pool(4) as p: p.map(card, [(n, j[3], j[4]) for n, j in enumerate(J)], chunksize=2)
    print(len(J), "cards,", sum(j[0] == "fresh" for j in J), "fresh")
