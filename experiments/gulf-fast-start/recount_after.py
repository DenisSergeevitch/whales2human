#!/usr/bin/env python3
"""The count of plan-after.md once more, from its text and not from after.py. Starts from the levels and clicks that leaving.py kept, and finds echo lines with recount_leaving.py.

    python3 recount_after.py KEEP around.csv after.csv recount-after.csv
"""
import csv, pathlib, sys
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
from recount_leaving import BIN, BINS, strips, whales

AT = 60 * np.arange(-36, 52, 3)               # s from the call
START = 68 * 60                               # s of sound before the call


def lines(sums, count):
    """Middle in s from the call and way in ms/s of the pieces of rule 3."""
    three = lambda x: x[:, :-2] + x[:, 1:-1] + x[:, 2:]; n = three(count); V = np.full(sums.shape, np.nan); V[:, 1:-1] = np.where(n >= 3, np.clip(three(sums) / np.sqrt(np.maximum(n, 1)), -2.5, 2.5), np.nan); V[:, :20] = np.nan
    room = 60; V = np.pad(V, ((0, 0), (room, room)), constant_values=np.nan); some = np.isfinite(V); V = np.where(some, V, 0); begin = len(V) - 11; top = np.full((begin, BINS), -np.inf); way = np.zeros((begin, BINS))
    for tenth in range(-20, 21):
        total = np.zeros((begin, BINS)); m = np.zeros((begin, BINS), int)
        for step in range(12): o = room + int(np.floor(tenth / 10 * (step - 5.5) * 5 / BIN + .5)); total += V[step:step + begin, o:o + BINS]; m += some[step:step + begin, o:o + BINS]
        score = np.where(m >= 8, total / np.sqrt(np.maximum(m, 1)), -np.inf); better = score > top + 1e-9; top[better] = score[better]; way[better] = tenth / 10
    top[:, :40] = -np.inf; k, d = np.nonzero(top >= 7); free = np.ones(top.shape, bool); out = []
    for i in np.lexsort((d, k, -top[k, d])):
        if free[k[i], d[i]]: out.append((5 * k[i] + 30 - START, way[k[i], d[i]])); free[max(0, k[i] - 5):k[i] + 6, max(0, d[i] - 12):d[i] + 13] = False
    return np.array(out).reshape(-1, 2)


def encounter(job):
    row, file, depth = job; y = np.load(file); L, t, s = y["L"], y["t"], y["s"].astype("f8"); P = lines(*strips(L, t, s)); gone = np.array(whales(L, t, s, depth - 10, START)); empty = np.array([(part == 0).mean() > .95 for part in np.array_split(L, 1680)]); out = []
    for s in AT:
        n = P[(P[:, 0] > s - 1830) & (P[:, 0] <= s - 30)]; late = n[n[:, 0] > s - 930]; a, b = (START + s - 1830) // 5, (START + s + 1140) // 5
        out.append(dict(call=row["call"], kind=row["kind"], moment=s, counts=int(not empty[a:b].any()), gone=int(((gone > s) & (gone <= s + 900)).sum()), pieces=len(n), up=int((late[:, 1] < -.25).sum()), late=len(late)))
    return out


def main(keep, around, first, out):
    here = pathlib.Path(__file__).parent; depth = {r["deployment"]: float(r["depth_m"]) for r in csv.DictReader(open(here / "deployments.csv"))} | {"dep01_s6": 685.}; files = defaultdict(list)
    for f in pathlib.Path(keep).glob("*_4080.npz"): d, c, _ = f.stem.rsplit("_", 2); files[d].append((float(c), f))
    calls = {f"{r['file']}@{float(r['start']):.4f}": float(r["clock"]) + sum(map(float, r["gaps"].split())) / 2e3 for r in csv.DictReader(open(pathlib.Path(around).with_name("calls.csv")))}; jobs = []
    for r in csv.DictReader(open(around)): c, f = min(files[r["deployment"]], key=lambda x: abs(x[0] - calls[r["call"]])); assert abs(c - calls[r["call"]]) < .01; jobs.append((r, f, depth[r["deployment"]]))
    with Pool(4) as p: R = p.map(encounter, jobs, chunksize=1)
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, list(R[0][0]), lineterminator="\n"); W.writeheader(); W.writerows(r for x in R for r in x)
    A = [np.array([[r[k] for k in ("moment", "counts", "gone", "pieces", "up", "late")] for r in x], float) for x in R]; A = [x for x in A if x[x[:, 0] == 0][0, 1]]; forecast = lambda x: np.exp(-8.40 + 1.63 * np.log1p(x[:, 3]) + 1.02 * x[:, 4] / (x[:, 5] + 3)); far = [(np.abs(x[:, 0]) >= 900) & (x[:, 1] == 1) for x in A]
    c = sum(x[f, 2].sum() for x, f in zip(A, far)) / sum(forecast(x)[f].sum() for x, f in zip(A, far)); D, now = [], []; g = np.random.default_rng(7); a, b, one = np.zeros(200000), np.zeros(200000), np.zeros(200000); seen = beyond = 0.
    for x in A:
        lam = c * forecast(x); d = np.maximum(x[:, 2] - 1, 0) - (lam - 1 + np.exp(-lam)); i = list(x[:, 0]).index(0); seen += d[i]; beyond += max(x[i, 2] - 1, 0); a += g.choice(d[x[:, 1] == 1], len(a)); b += g.choice(d[(x[:, 1] == 1) & ((x[:, 0] == 0) | (x[:, 0] <= -900))], len(b)); one += np.maximum(g.poisson(lam[i], len(one)) - 1, 0)
    print(f"{len(A)} encounters, factor {c:.3f}. After the calls {sum(x[x[:, 0] == 0][0, 2] for x in A):.0f} whales leave, {beyond:.0f} beyond the first; forecast {beyond - seen:.2f}. p: a {(a >= seen - 1e-9).mean():.2g}, b {(b >= seen - 1e-9).mean():.2g}, c {(one >= beyond).mean():.2g}")
    F = {(r["call"], int(r["moment"])): r for r in csv.DictReader(open(first)) if r["turned"] == ""}; same = [(r, F[r["call"], int(r["moment"])]) for x in R for r in x]; print(f"the first program finds the same number of leaving whales at {sum(int(q['leave']) == r['gone'] for r, q in same)} of {len(same)} moments, at {sum(int(q['leave']) == r['gone'] for r, q in same if r['moment'] == 0)} of {len(R)} calls; pieces differ by {np.mean([abs(float(q['pieces']) - r['pieces']) for r, q in same]):.1f} on average")


if __name__ == "__main__": main(*sys.argv[1:5])
