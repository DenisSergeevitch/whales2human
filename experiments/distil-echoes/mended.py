#!/usr/bin/env python3
"""The hours of lengths.py read once more with the running sum of the click finder mended: 64 bits instead of 32. Asked for in the review of T-2975.

    python3 mended.py HOURS [PROCESSES]        as lengths.py, about an hour on four cores; HOURS must be another folder than that of lengths.py
    python3 mended.py HOURS join               HOURS/* -> mended-minutes.csv.gz, mended-whales.csv, mended-noise.csv

The finder (whale.py of ../gulf-fast-start) adds up the energy of the sound in a running sum of 32 bits. After a very loud moment an error of rounding stays in it until the piece of 375 s ends. The noise is then read too low or too high, and with it the level of every click.
Everything else is lengths.py, imported and unchanged. mended-noise.csv: for each piece of sound how many quarter seconds it has, in how many the old sum put the noise more than 1 dB too low or too high, and the largest error in dB.
"""
import csv, gzip, io, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
from numba import njit
import lengths, whale as w

HERE = pathlib.Path(__file__).resolve().parent; OLD = w._energy; ERROR = []


@njit
def right(y, w):
    n = len(y); e = np.empty(n, np.float32); s = 0.; f = 1. / w
    for i in range(n + w // 2):
        if i < n: s += float(y[i]) * float(y[i])
        if i >= w: s -= float(y[i - w]) * float(y[i - w])
        if i >= w // 2: e[i - w // 2] = max(s * f, 1e-20)
    return e


def noise(e, n):
    """The noise as whale.clicks reads it, every quarter second."""
    b = e[:n // w.BIN * w.BIN].reshape(-1, w.BIN).max(1); hop = 1028; return np.array([np.median(b[max(0, k * hop - 4 * hop):k * hop + 4 * hop:7]) for k in range(len(b) // hop + 1)])


def both(y, n):
    """The mended sum, and a note of how far the old one was off."""
    e = right(y, n); m = len(y) - 1; p, q = noise(OLD(y, n), m), noise(e, m); d = 10 * np.log10(np.maximum(p, 1e-20) / np.maximum(q, 1e-20)); ERROR.append((len(d), int((d < -1).sum()), int((d > 1).sum()), round(float(d[np.argmax(np.abs(d))]), 2))); return e


def one(j):
    w._energy = both; ERROR.clear(); s = lengths.one(j); dep, start, *_, out = j
    with open(out / f"{dep}_{start}.noise.csv", "w", newline="") as g: o = csv.writer(g, lineterminator="\n"); o.writerow("deployment file piece quarter_seconds too_low too_high worst_db".split()); o.writerows((dep, start, i, *e) for i, e in enumerate(ERROR))
    return s


def join(out, H):
    """As `lengths.py HOURS join`, under names of its own."""
    load = lambda f: [r for h in H for r in csv.DictReader(open(out / f"{h['deployment']}_{h['start']}.{f}.csv"))]; order = lambda r: (r["deployment"], r["file"], int(r["whale"]), float(r.get("minute", 0))); O, V, N = sorted(load("minutes"), key=order), sorted(load("whales"), key=order), load("noise")
    def curves(k): z = np.load(out / f"{k[0]}_{k[1]}.curves.npz"); return z["x"], z["c" + k[2]]
    lengths.sham(O, V, curves)
    for f, Q in (("minutes.csv.gz", O), ("whales.csv", V), ("noise.csv", N)):
        g = io.StringIO(); o = csv.DictWriter(g, list(Q[0]), lineterminator="\n"); o.writeheader(); o.writerows(Q); b = g.getvalue().encode(); (HERE / f"mended-{f}").write_bytes(gzip.compress(b, 9, mtime=0) if f.endswith("gz") else b)
    bad = [r for r in N if int(r["too_low"]) + int(r["too_high"])]; a = sum(int(r["quarter_seconds"]) for r in N); low, high = (sum(int(r[k]) for r in N) for k in ("too_low", "too_high"))
    print(f"{len(H)} hours read, {len(O)} minutes, {len(V)} whales read twice\nThe old sum put the noise more than 1 dB wrong in {len(bad)} of {len(N)} pieces of sound, in {len({(r['deployment'], r['file']) for r in bad})} of the {len(H)} hours: too low in {low / a:.2%} of the time, too high in {high / a:.2%}")


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); H = list(csv.DictReader(open(HERE / "hours.csv")))
    if sys.argv[2:] == ["join"]: join(out, H); sys.exit()
    names = {}; [names.update({(d, w.stamp(n)): (n, s) for n, s, _ in w.recordings(d)}) for d in sorted({h["deployment"] for h in H})]; J = [(h["deployment"], h["start"], *names[h["deployment"], h["start"]], out) for h in H if not (out / f"{h['deployment']}_{h['start']}.noise.csv").exists()]; t = time.time()
    with get_context("fork").Pool(int(sys.argv[2]) if sys.argv[2:] else 3) as pool:
        for i, s in enumerate(pool.imap_unordered(one, J, 1)): print(i + 1, "of", len(J), s, "|", round(time.time() - t), "s", flush=True)
