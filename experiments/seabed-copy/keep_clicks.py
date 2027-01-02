#!/usr/bin/env python3
"""Reads the recordings of recordings.csv and keeps, for every click of 28 dB or more over the noise, its likeness with the 20 ms after it (likeness.py, in steps of 1/125).

    python3 keep_clicks.py CLICKS gulf|pacific [PROCESSES]          -> CLICKS/<recording>.npz

Gulf: the four-minute windows with loud whales of 82 of the 87 encounters of ../gulf-fast-start (column windows, seconds after the start of the 140 minutes around the call). Needs their levels, see region.py.
Pacific: whole files of 37.5 to 75 minutes, with their levels.
"""
import csv, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import region
from likeness import turn

CLICK, WINDOW, PIECE = 28., 240., 375.                 # dB; s; s


def pack(w, x, levels=False):
    z = w.clicks(x); k = z["s"] >= CLICK; p = np.rint(z["t"][k] * w.FS).astype(int); ok = (p > 800) & (p < len(x) - 9000); p = p[ok]; s = z["s"][k][ok].astype("f4"); q, C = turn(x, p, w.FS) if len(p) else (np.zeros(0, int), np.zeros((0, int(.02 * w.FS + 1) // 2), "c8")); small = lambda a: np.clip(np.rint(a * 125), -127, 127).astype("i1")
    return dict(t=q / w.FS, s=s, re=small(C.real), im=small(C.imag), **(dict(L=z["L"], lt=z["t"], ls=z["s"].astype("f4")) if levels else {}))


def gulf(j):
    import whale as w
    dep, begin = j; F = w.recordings(dep); C = np.array([w.clock(n) for n, _, _ in F]); i = int(np.searchsorted(C, begin, side="right")) - 1; name, size, _ = F[i]; a = begin - C[i]
    if a < 1.5 or a + 241.5 > w.length(name): return None                                      # across the end of an hourly file
    x, t0 = w.sound(name, size, a - 1.3, a + 241.3); r = pack(w, x); r["t"] = r["t"] + t0 - a; k = (r["t"] >= 0) & (r["t"] < WINDOW); return {q: v[k] for q, v in r.items()}


def pacific(j):
    import whale as w
    name, size, a, b = j; x, t0 = w.sound(name, size, a, b); return dict(pack(w, x, True), t0=t0)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); pac = sys.argv[2] == "pacific"; region.use(pac); import whale as w
    with get_context("fork").Pool(int(sys.argv[3]) if sys.argv[3:] else 3) as pool:
        for r in csv.DictReader(open(region.HERE / "recordings.csv")):
            f = out / (r["recording"] + ".npz"); t = time.time()
            if r["recording"].startswith("p_") != pac or f.exists(): continue
            if pac:
                name = r["file"]; n = w.length(name); size = next(s for q, s, _ in w.recordings(r["deployment"]) if q == name); R = pool.map(pacific, [(name, size, a, min(a + PIECE, n)) for a in np.arange(0, n - 20, PIECE)], 1)
                np.savez(f, n=len(R), dep=r["deployment"], place=r["place"], name=name, **{f"{q}{i}": v for i, x in enumerate(R) for q, v in x.items()})
            else:
                A = [float(a) for a in r["windows"].split()]; clock = float(r["call_clock"]); R = pool.map(gulf, [(r["deployment"], clock - 4080 + a) for a in A], 1); Q = [(a, x) for a, x in zip(A, R) if x]
                np.savez(f, clock=clock, dep=r["deployment"], place=r["place"], t=np.concatenate([x["t"] + a for a, x in Q]), **{q: np.concatenate([x[q] for _, x in Q]) for q in ("s", "re", "im")})
            print(f.stem, sum(len(x["t"]) for x in R if x), "clicks", round(time.time() - t), "s", flush=True)
