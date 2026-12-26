#!/usr/bin/env python3
"""After the count, without a vote: does the eye see the deep callers of the second round go the way that direction.py says?

    python3 ways_by_eye.py draw FOLDER [numbers]  pictures in an order drawn by lot, half of them upside down in time, without place, date, kind, delay or way; the numbers once more and larger
    python3 ways_by_eye.py join FOLDER words.txt  writes the words, "17 right", "18 left", "19 straight" or "20 cannot tell", into ways-by-eye.csv
    python3 ways_by_eye.py                       compares them with the program

Every caller of the first question of plan-whole.md. Time runs down the picture, from 45 s before the call to 45 s after it, delay runs to the right,
60 ms to each side of the echo of the call. Each row is the mean over the clicks of 3 s of the level after the click, less that of the bins around.
The dashed lines through the middle are the limit for going down and coming up.
"""
import csv, pathlib, sys
from collections import Counter
from multiprocessing import Pool
import numpy as np
import direction as d, second as q, whale as w
from score import DEPTH, HERE, delay, key, strong

SIDE, PIECE = 60, 3.


def picked(): eye = q.words()[0]; return sorted((r for r in q.deep(q.calls()) if eye[key(r)] == "call"), key=key)


def table(a):
    name, size, r = a; T = r["start"] + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3; m = T.mean()
    x, t0 = w.sound(name, size, max(0., m - d.ROUND - 1), min(w.length(name), m + d.ROUND + 1.5)); z = w.clicks(x); t = z["t"] + t0; s = z["s"].astype("f8"); k = np.flatnonzero((np.abs(t - m) <= d.ROUND) & (s >= r["level"] - d.NEAR_DB))
    if len(k) > 600: k = k[np.linspace(0, len(k) - 1, 600).astype(int)]
    n = int((delay(r) + SIDE + 30) / 1e3 / d.WIDTH); R = d.values(z["L"], t[k] - t0, s[k] + 99 * strong(r), t - t0, s, n, 1); j = np.round((delay(r) + np.arange(-SIDE, SIDE + 1)) / 1e3 / d.WIDTH).astype(int); ok = j >= 3
    R = np.where(ok, R[:, np.maximum(j, 0)], np.nan); row = ((t[k] - m + d.ROUND) // PIECE).astype(int); M = np.full((int(2 * d.ROUND / PIECE), len(j)), np.nan)
    with np.errstate(all="ignore"):
        for i in range(len(M)):
            if (row == i).any(): M[i] = np.nanmean(R[row == i], 0)
    return M


def draw(folder, again=()):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    D = picked(); g = np.random.default_rng(len(D)); D = [D[i] for i in g.permutation(len(D))]; turned = g.integers(0, 2, len(D)); names = {(x, w.stamp(n)): (n, s) for x in {r["deployment"] for r in D} for n, s, _ in w.recordings(x)}; folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    look = [int(i) - 1 for i in again] or list(range(len(D))); size, across = (6, 3) if again else (20, 5)
    with Pool(6) as p: T = dict(zip(look, p.map(table, [(*names[D[i]["deployment"], D[i]["file"]], D[i]) for i in look], chunksize=1)))
    if not again:
        with open(folder / "key.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["number", "call", "turned"]); W.writerows((i + 1, key(r), u) for i, (r, u) in enumerate(zip(D, turned)))
    for a in range(0, len(look), size):
        fig, ax = plt.subplots(size // across, across, figsize=(21, 15), dpi=75)
        for x in ax.ravel(): x.set_visible(False)
        for x, i in zip(ax.ravel(), look[a:a + size]):
            x.set_visible(True); M = T[i][::-1] if turned[i] else T[i]; v = np.nanpercentile(np.abs(M), 98); x.imshow(M, aspect="auto", extent=[-SIDE, SIDE, d.ROUND, -d.ROUND], cmap="Blues", vmin=0, vmax=v, interpolation="nearest"); x.set_facecolor("#eeeeee")
            for k in (-1, 1): e = k * d.steep(DEPTH[D[i]["deployment"]]) * d.ROUND; x.plot([-e, e], [-d.ROUND, d.ROUND], color="#e07020", lw=.8, ls=(0, (4, 5)))
            x.set_title(str(i + 1), fontsize=10, loc="left", pad=2); x.set_xticks([]); x.set_yticks([])
        fig.tight_layout(pad=.4); fig.savefig(folder / f"{'again' if again else 'way'}{a // size + 1}.png"); plt.close(fig)
    print(len(look), "callers to look at")


def join(folder, words):
    said = dict(l.split(None, 1) for l in open(words).read().split("\n") if l.strip()); means = {"right": ("down", "up"), "left": ("up", "down"), "straight": ("level", "level"), "cannot tell": ("cannot tell",) * 2}
    with open(HERE / "ways-by-eye.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["call", "eye"]); W.writerows((r["call"], means[said[r["number"]].strip()][int(r["turned"])]) for r in csv.DictReader(open(pathlib.Path(folder) / "key.csv")))


def count():
    E = {r["call"]: r["eye"] for r in q.rows("ways-by-eye.csv")}; D = picked(); C = Counter((r["way"], E[key(r)]) for r in D); told = [r for r in D if E[key(r)] != "cannot tell"]
    print(f"{len(D)} deep callers of the second round. The eye can tell the way of {len(told)}, and {sum(E[key(r)] == r['way'] for r in told)} times it is that of the program. The opposite way: {C['down', 'up'] + C['up', 'down']}"); [print(f"   {a} by the program: " + ", ".join(f"{b} {C[a, b]}" for b in ("down", "level", "up", "cannot tell"))) for a in ("down", "level", "up")]
    for k in q.KINDS: X = [E[key(r)] for r in told if r["kind"] == k]; print(f"   {k}, by the eye: {X.count('down')} of {len(X)} go down, {X.count('level')} level, {X.count('up')} up")


if __name__ == "__main__": draw(sys.argv[2], sys.argv[3:]) if sys.argv[1:2] == ["draw"] else join(*sys.argv[2:4]) if sys.argv[1:2] == ["join"] else count()
