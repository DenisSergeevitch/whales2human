#!/usr/bin/env python3
"""Amendment 1: real double clicks planted into the gate, and the rows when the pulses are shifted. See plan.md.

  real.py clicks TICKS CLICKS SOUND OUT   the loud clicks of the double trains of #3654: TICKS its folder experiments/virginia-ticks, CLICKS the click tables of T-2986, SOUND its recordings as RECORDER.TIME.flac
  real.py plant PIECES OUT                plants them: PIECES holds the gate recordings, or their first pieces of hydrophone 1, as RECORDER.TIME.flac
  real.py shift SET PIECES OUT            how many pieces with a row keep one when every double pulse is moved at random by up to 2 s"""
import collections
import csv
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import summer
from summer import EVEN, FS, ROW, STEP

LOUD, LEAST, AROUND, BEFORE, ON, EDGE = 25.0, 10, 48, 80, 120, 16          # dB, clicks, samples: search, before and after the top, smoothed edges
LEVELS, CLICKS = (12, 15, 18, 21, 24), 60


def clicks_of(job):
    path, times = job; x, rate, _ = summer.first_piece(path); y, e, back = summer.heard(x, rate); out = []
    edge = np.r_[np.hanning(2 * EDGE)[:EDGE], np.ones(BEFORE + ON - 2 * EDGE), np.hanning(2 * EDGE)[EDGE:]]
    for t in times:
        k = np.round(t * FS).astype(int); k = k[(k > 400) & (k < len(y) - 400)]; k = np.array([i - AROUND + e[i - AROUND:i + AROUND + 1].argmax() for i in k], int); db = 20 * np.log10(e[k] / back[k]) if len(k) else np.zeros(0)
        out.append((float(np.median(db)) if len(k) else np.nan, np.array([y[i - BEFORE:i + ON] * edge / e[i] for i in k[db >= LOUD]], "f4")))
    return out


def clicks(ticks_folder, tables, sound, out):
    sys.path.insert(0, ticks_folder); import ticks
    want = collections.defaultdict(set)
    for f in ("virginia", "listed", "fresh"):
        for r in ticks.read(pathlib.Path(ticks_folder) / f"results/{f}-measured.csv"):
            if r["role"] != "usual" and ticks.double(r): want[r["recorder"], r["recording"]].add((int(r["first"]), int(r["last"]), r["bearing"]))
    jobs = []
    for n in ticks.SETS["virginia"]:
        for rec, end, c in ticks.tables(tables, n):
            if (n, rec) in want:
                have = {(v["first"], v["last"], v["bearing"]): t for v, t in ticks.trains(end, c)}; jobs.append((pathlib.Path(sound) / f"{n}.{rec}.flac", [have[k] for k in sorted(want[n, rec])]))
    with ProcessPoolExecutor(4) as pool: got = list(pool.map(clicks_of, jobs, chunksize=4))
    all_ = [(j[0].name.split(".")[0], db, w) for j, g in zip(jobs, got) for db, w in g]; use = [(n, w) for n, _, w in all_ if len(w) >= LEAST]
    db = np.array([d for _, d, _ in all_]); db = db[~np.isnan(db)]
    print(f"{len(all_)} double trains of #3654, {len(db)} with clicks in the first {summer.PIECE} s. Middle loudness of a train over the background, 10/50/90%: {'/'.join(f'{v:.0f}' for v in np.percentile(db, (10, 50, 90)))} dB, 18 dB or more in {np.mean(db >= 18):.0%}, 15 dB or more in {np.mean(db >= 15):.0%}")
    print(f"{len(use)} trains with {LEAST} clicks of {LOUD:.0f} dB or more, {sum(len(w) for _, w in use)} clicks: {dict(collections.Counter(n for n, _ in use))}")
    spectrum = np.mean([(abs(np.fft.rfft(w, 1024, axis=1)) ** 2).mean(0) / (w ** 2).sum(1).mean() for _, w in use], 0); f = np.fft.rfftfreq(1024, 1 / FS); c = np.cumsum(spectrum) / spectrum.sum(); print(f"their sound after the filter: 25/50/75% of the energy below {'/'.join(f'{f[np.searchsorted(c, q)] / 1000:.1f}' for q in (0.25, 0.5, 0.75))} kHz")
    np.savez(pathlib.Path(out) / "clicks.npz", **{f"{i}": w for i, (_, w) in enumerate(use)})


def plant_one(job):
    path, out, seed = job; z = np.load(pathlib.Path(out) / "clicks.npz"); rng = np.random.default_rng(seed); x, rate, _ = summer.first_piece(path); y, e, back = summer.heard(x, rate); got = []
    for loud in LEVELS:
        w = z[z.files[rng.integers(len(z.files))]]; add = np.zeros(len(y), "f4"); at = rng.uniform(1, len(y) / FS - 1.9 * CLICKS - 1)
        for _ in range(CLICKS):
            i = int(at * FS)
            if i + ON < len(y): add[i - BEFORE:i + ON] += w[rng.integers(len(w))] * back[i] * 10 ** ((loud + rng.normal(0, 2)) / 20)
            at += 1.75 * (1 + rng.normal(0, 0.04))
        s = y + add; from scipy.signal import hilbert
        d = summer.double_pulses(s, np.convolve(abs(hilbert(s)), np.ones(12) / 12, "same"), back)[0]; got.append(len(d) > 1 and summer.row_by_plan(d[:, 0], *STEP, EVEN)[0] >= ROW)
    return got


def plant(pieces, out):
    quiet = summer.limits(out)[0]
    for n in quiet:
        use = [r["recording"] for r in summer.read(out, "gate") if r["recorder"] == n and r["background"] <= quiet[n] and r["row"] < ROW]
        with ProcessPoolExecutor(4) as pool: got = np.array(list(pool.map(plant_one, [(pathlib.Path(pieces) / f"{n}.{rec}.flac", out, int(rec[2:8] + rec[9:13])) for rec in use], chunksize=4)))
        share = got.mean(0); print(f"{n}: callers of {CLICKS} real clicks planted in {len(use)} usable gate pieces, found " + ", ".join(f"{loud} dB {v:.0%}" for loud, v in zip(LEVELS, share)) + (". At 18 dB 80% or more: a no there may stand" if share[LEVELS.index(18)] >= 0.8 else ". Below 80% at 18 dB: A NO THERE IS NO VERDICT"))


def shift_one(job):
    path, seed = job; x, rate, _ = summer.first_piece(path); t = summer.double_pulses(*summer.heard(x, rate))[0][:, 0]; rng = np.random.default_rng(seed)
    return len(t), np.mean([summer.row_by_plan(np.sort(np.clip(t + rng.uniform(-2, 2, len(t)), 0, summer.PIECE)), *STEP, EVEN)[0] >= ROW for _ in range(20)])


def shift(which, pieces, out):
    for n in ("VAC2019-510", "VAC2018-506"):
        rec = [r["recording"] for r in summer.read(out, which) if r["recorder"] == n and r["row"] >= ROW]
        if not rec: print(f"{which}, {n}: no piece with a row"); continue
        with ProcessPoolExecutor(4) as pool: got = np.array(list(pool.map(shift_one, [(pathlib.Path(pieces) / f"{n}.{r}.flac", i) for i, r in enumerate(rec)], chunksize=4)))
        few = got[:, 0] < 150; print(f"{which}, {n}: {len(rec)} pieces with a row, double pulses 10/50/90% {'/'.join(f'{v:.0f}' for v in np.percentile(got[:, 0], (10, 50, 90)))}. Moved at random by up to 2 s they keep a row in {got[:, 1].mean():.0%}" + (f". The {few.sum()} with fewer than 150 double pulses keep it in {got[few, 1].mean():.0%}" if few.any() else ""))


if __name__ == "__main__":
    steps = {"clicks": clicks, "plant": plant, "shift": shift}
    if len(sys.argv) < 2 or sys.argv[1] not in steps: sys.exit(__doc__)
    steps[sys.argv[1]](*sys.argv[2:])
