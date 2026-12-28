"""The upper 180 ms of the twelve pictures of two sheets, larger. In the folder of the programs: KEEP=... python3 mended.py mended/look/upper.py FOLDER SHEET SHEET"""
import csv, sys
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from multiprocessing import Pool
import leaving as l
from after import picture
from score import key, load
if __name__ == "__main__":
    F = sys.argv[1]; K = {int(r["number"]): r for r in csv.DictReader(open(F + "/key.csv"))}; clock = {key(r): l.middle(r) for r in load("whole.csv")}; dep = {r["call"]: r["deployment"] for r in csv.DictReader(open("after.csv"))}
    for s in map(int, sys.argv[2:]):
        N = [n for n in range(6 * s - 5, 6 * s + 1) if n in K]
        with Pool(4) as p: D = p.map(picture, [(dict(deployment=dep[K[n]["call"]]), clock[K[n]["call"]], float(K[n]["moment"])) for n in N], chunksize=1)
        fig, ax = plt.subplots(6, 1, figsize=(20, 27), dpi=70)
        for a, n, d in zip(ax, N, D):
            M = gaussian_filter(d.T, (1., 1.)); k = int(180 / l.BIN); a.imshow(M[:k], origin="upper", aspect="auto", extent=[-1, 19, 180, 0], cmap="Blues", vmin=0, vmax=max(.3, np.percentile(M[25:], 99.5)), interpolation="nearest"); a.axvline(0, c="#f47230", lw=1); a.axvline(15, c="#f47230", lw=1); a.axhline(100, c="#f47230", lw=.6, ls=":"); a.set_title(n, loc="left", fontsize=12); a.set_xticks(range(-1, 20)); a.grid(alpha=.25)
        plt.tight_layout(pad=.5); plt.savefig(f"{F}/upper{s:02d}.png"); plt.close(fig); print("upper", s)
