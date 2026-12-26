#!/usr/bin/env python3
"""The third count of plan.md once more, from its text and not from after.py or depart.py. Starts from the levels and clicks that leaving.py kept, and finds echo lines with recount_leaving.py and recount_after.py.

    python3 recount_depart.py KEEP whole.csv around.csv departures.csv recount-depart.csv
"""
import csv, pathlib, sys
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
from recount_after import AT, START, lines
from recount_leaving import strips, whales

LOTS = 200000


def encounter(job):
    """Every third minute from 36 before to 51 after the call: whales that leave in its next quarter hour, those of its minutes 6 to 12, and the pieces of echo lines before it."""
    call, file, depth = job; y = np.load(file); L, t, s = y["L"], y["t"], y["s"].astype("f8"); P = lines(*strips(L, t, s)); gone = np.array(whales(L, t, s, depth - 10, START)); empty = np.array([(part == 0).mean() > .95 for part in np.array_split(L, 1680)]); out = []
    for m in AT:
        n = P[(P[:, 0] > m - 1830) & (P[:, 0] <= m - 30)]; late = n[n[:, 0] > m - 930]; a, b = (START + m - 1830) // 5, (START + m + 1140) // 5
        out.append((m, int(not empty[a:b].any()), int(((gone > m) & (gone <= m + 900)).sum()), int(((gone > m + 360) & (gone <= m + 720)).sum()), len(n), int((late[:, 1] < -.25).sum()), len(late)))
    return call, out, gone


def lot(g, A, x, last):
    """Sum over the encounters of one moment by lot from each, the call among them. last: in s from the call, for moments that lie before it."""
    total = np.zeros(LOTS)
    for a, v in zip(A, x): total += g.choice(v[(a[:, 1] == 1) & ((a[:, 0] == 0) | (a[:, 0] <= last))], LOTS)
    return total


def main(keep, calls, around, first, out):
    here = pathlib.Path(__file__).parent; depth = {r["deployment"]: float(r["depth_m"]) for r in csv.DictReader(open(here / "deployments.csv"))}; files = defaultdict(list)
    for f in pathlib.Path(keep).glob("*_4080.npz"): d, c, _ = f.stem.rsplit("_", 2); files[d].append((float(c), f))
    clock = {f"{r['file']}@{float(r['start']):.4f}": float(r["clock"]) + sum(map(float, r["gaps"].split())) / 2e3 for r in csv.DictReader(open(calls))}; jobs = []
    for r in csv.DictReader(open(around)): c, f = min(files[r["deployment"]], key=lambda x: abs(x[0] - clock[r["call"]])); assert abs(c - clock[r["call"]]) < .01; jobs.append((r["call"], f, depth[r["deployment"]]))
    with Pool(4) as p: R = p.map(encounter, jobs, chunksize=1)
    with open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["call", "moment", "counts", "gone", "gone_6_to_12_min", "pieces", "up", "late"]); W.writerows((c, *x) for c, rows, _ in R for x in rows)
    A = [np.array(rows, float) for _, rows, _ in R]; A = [a for a in A if a[a[:, 0] == 0][0, 1]]; foretold = lambda a: np.exp(-8.40 + 1.63 * np.log1p(a[:, 4]) + 1.02 * a[:, 5] / (a[:, 6] + 3)); far = [(np.abs(a[:, 0]) >= 900) & (a[:, 1] == 1) for a in A]
    k = sum(a[f, 2].sum() for a, f in zip(A, far)) / sum(foretold(a)[f].sum() for a, f in zip(A, far)); at = [int(np.flatnonzero(a[:, 0] == 0)[0]) for a in A]; g = np.random.default_rng(7); print(f"{len(A)} encounters, factor {k:.3f}")
    lam = [k * foretold(a) for a in A]; Y, F = np.array([a[i, 2] for a, i in zip(A, at)]), np.array([l[i] for l, i in zip(lam, at)]); less = [a[:, 2] - l for a, l in zip(A, lam)]; s = (Y - F).sum(); pick = g.integers(0, len(A), (LOTS, len(A))); low, high = np.percentile(Y[pick].sum(1) / F[pick].sum(1), [2.5, 97.5])
    print(f"count one: {Y.sum():.0f} whales leave, forecast {F.sum():.2f}, {Y.sum() / F.sum():.2f} times ({low:.2f} to {high:.2f}); p: a {(lot(g, A, less, 1e9) >= s - 1e-9).mean():.2g}, b {(lot(g, A, less, -900) >= s - 1e-9).mean():.2g}, c {(g.poisson(F.sum(), LOTS) >= Y.sum()).mean():.2g}")
    six = [a[:, 3] for a in A]; n = sum(x[i] for x, i in zip(six, at)); print(f"count three: {n:.0f} leave 6 to 12 minutes after the call, at a moment by lot {sum(x[a[:, 1] == 1].mean() for a, x in zip(A, six)):.2f}; p: a {(lot(g, A, six, 1e9) >= n).mean():.2g}, b {(lot(g, A, six, -720) >= n).mean():.2g}")
    T = defaultdict(list)
    for r in csv.DictReader(open(first)): T[r["call"]].append(float(r["s_after_call"]))
    mine = {c: x for c, _, x in R}; print(f"in the 140 minutes around {len(R)} calls the first program finds {sum(map(len, T.values()))} whales that leave, this one {sum(map(len, mine.values()))}, both {sum(any(abs(x - y) <= 30 for y in mine[c]) for c, X in T.items() for x in X)}")


if __name__ == "__main__": main(*sys.argv[1:6])
