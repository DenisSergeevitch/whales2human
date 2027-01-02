"""How much must a direction add to count as a ship? From the 14 recordings with one known ship at HAT2018-381, where a second way is put in that belongs to no ship

    python3 limit.py WORK SOUND        folders as for trial.py. Each recording is asked with three made-up ways, 35 to 180 degrees beside the ship

Writes results/limit-blocks.csv too."""
import csv
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import blocks
import hear as H
import ships as SH
import trial
import turns as T


def known():
    rows = csv.DictReader(open(H.HERE.parent / "recorder-turns" / "stretches.csv"))
    return sorted({r["recording"] for r in rows if r["recorder"] == H.NAME and float(r["by_wrong_place"]) < T.SOFT})


def ask(job):
    """In blocks of 15 s and over three minutes: what the ship adds, and what the made-up way adds"""
    folder, stamp, files, p, v, b, sides = job
    t, c = H.blocks(H.spectra(H.sound(files, folder)))
    away, true = T.where(dict(p, t=t), *v[1:4], b)
    w = v[0] + true
    single, long = [], []
    for side in sides:
        ok = np.flatnonzero((t > p["way"][0, 0]) & (away < 1000 * trial.FAR))
        f = np.array([H.fit(c[i], (w[i], w[i] + side)) for i in ok])
        single += [(t[ok[i]] - 7.5, f[i : i + 12]) for i in range(0, len(f) - 11, 12)]
        for i in range(0, len(t) - 11, 12):
            if away[i : i + 12].max() < 8500:
                ways = np.array([w[i : i + 12], w[i : i + 12] + side])
                y, g, h = H.track(c[i : i + 12], (t[i : i + 12] - t[i : i + 12].mean()) / 60, ways, H.seeds(c[i : i + 12], ways))
                long.append((g, h if abs(y[3]) < H.EDGE else 0))
    return single, long


def main(work, folder):
    passes = T.load(H.HERE.parent / "whale-minutes")[H.NAME]
    _, _, left = T.fit(passes)
    good = [p for p, r in zip(passes, left) if np.median(abs(r)) < T.MISS]
    v, ships, _ = T.fit(good)
    rng, jobs = np.random.default_rng(5), []
    of = {p["recording"]: p for p in good}
    for stamp in known():
        files = SH.recordings(work, H.NAME, SH.asked()[H.NAME][0], stamp[:8])[stamp]
        H.sound(files, folder)
        jobs.append((folder, stamp, files, of[stamp], v[:4], v[4 + ships.index(of[stamp]["ship"])], rng.choice([-150, -120, -90, -60, -35, 35, 60, 90, 120, 150, 180], 3, replace=False)))
    with Pool(4) as pool:
        out = pool.map(ask, jobs, chunksize=1)
    f = np.array([x for s, _ in out for _, x in s])
    with open(blocks.LIMIT, "w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["recording", "from_s", "made_up_way", "block", *(f"{way}_{q:.2f}" for q in blocks.LIMITS for way in ("ship", "made_up"))])
        for job, (single, _) in zip(jobs, out):
            for n, (a, x) in enumerate(single):
                m = trial.marks(x)
                for b in range(12):
                    w.writerow([job[1], f"{a:g}", n * 3 // len(single) + 1, b + 1, *m[:, :, b].ravel().astype(int)])
    print(f"{len(jobs)} recordings, {len(f) // 3} stretches of 12 blocks, each asked with three made-up ways. Heard in {blocks.NEED} of 12 blocks or more:")
    for q in (0.45, 0.48, 0.50, 0.52, 0.55, 0.60):
        ship, none = (((f[:, :, k + 2] > q) & (abs(f[:, :, k]) < H.EDGE)).sum(1) >= blocks.NEED for k in (0, 1))
        print(f"   adds more than {q:.2f}: a way of no ship {none.mean():.1%}, the ship {ship.mean():.0%}")
    g = np.array([x for _, s in out for x in s])
    top = np.percentile(g[:, 1], 95)
    print(f"over three minutes at once, {len(g) // 3} stretches, each with three made-up ways: 95% of the ways of no ship add less than {top:.3f}, the ship adds more in {np.mean(g[:, 0] > top):.0%}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
