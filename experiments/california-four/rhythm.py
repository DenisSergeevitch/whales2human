#!/usr/bin/env python3
"""Whale, machine or neither? The same four pieces of each recording that look.py counted, read once more, now with the times of the clicks. Made after the look, see look.md.

    python3 rhythm.py files.csv looked.csv rhythm.csv            (or single.csv single_looked.csv single_rhythm.csv)

In each piece: the longest row of clicks in which a gap (.3 to 1.7 s) differs by less than 18 of 100 from the one before; one click may be missing. LEAST clicks or more make a row.
machine: the gaps differ by less than 2.5 ms (middle), or lie within 4 ms of quarter seconds (middle). whale: any other row. neither: no row.
"""
import csv, pathlib, sys
from multiprocessing import get_context
import numpy as np
import look

LEAST = 6


def row(a, lo=.3, hi=1.7, tol=.18):
    best, bg = [], []
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            g = a[j] - a[i]
            if g < lo: continue
            if g > hi: break
            c, G = [i, j], [g]
            while True:
                for step in (1, 2):
                    e = a[c[-1]] + step * G[-1]; k = int(np.argmin(abs(a - e)))
                    if k > c[-1] and abs(a[k] - e) < tol * G[-1]: G.append((a[k] - a[c[-1]]) / step); c.append(k); break
                else: break
            if len(c) > len(best): best, bg = c, G
    return len(best), np.array(bg)


def kind(a):
    n, g = row(a[:300])
    if n < LEAST: return "neither", n, "", ""
    steady, grid = np.median(abs(np.diff(g))) * 1e3, np.median(abs(g / .25 - np.round(g / .25)) * .25) * 1e3; return "machine" if steady < 2.5 or grid < 4 else "whale", n, round(float(np.median(g)), 2), round(float(steady), 1)


def one(r):
    import islands, whale as w
    w.BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"; name, size = r["file"], int(r["bytes"]); o = []
    for q in look.PLACES:
        at = int(size * q) - look.PIECE // 2; x, t0 = w.decode(w.fetch(name, max(0, at), min(size, at + look.PIECE)), name, at <= 0)
        if len(x) < w.FS: continue
        z = w.clicks(x); p = 10 ** (z["k"] / 10); t = z["t"] + t0; a = t[~look.burst(t) & (10 * np.log10(p[:, :3].sum(1) / p[:, 4:].sum(1)) > look.LOW) & (z["s"] >= look.LOUD)] if len(t) else t
        o.append(kind(a) if len(a) >= 4 else ("neither", 0, "", ""))
    best = max((v for v in o), key=lambda v: (dict(whale=2, machine=1, neither=0)[v[0]], v[1])); return dict(site=r["site"], file=name, kind=best[0], row=best[1], gap_s=best[2], change_ms=best[3])


if __name__ == "__main__":
    B = {r["file"]: r for r in csv.DictReader(open(sys.argv[1]))}; R = [B[r["file"]] for r in csv.DictReader(open(sys.argv[2])) if r["whale"] not in ("", "0")]
    with get_context("fork").Pool(6) as p: O = p.map(one, R, 2)
    look.write(sys.argv[3], O); print(len(O), {k: sum(r["kind"] == k for r in O) for k in ("whale", "machine", "neither")}); s = sorted({r["site"] for r in O}); [print(f"   {q:10s}", {k: sum(r["kind"] == k and r["site"] == q for r in O) for k in ("whale", "machine", "neither")}) for q in s]
