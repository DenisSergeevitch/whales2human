#!/usr/bin/env python3
"""Practice for the sorting of clicks: the first and the second five minutes of 30 March 2002 laid over each other at all four microphones, as if they were two whales, some 400 m apart.

    python3 two.py FOLDER OUT          FOLDER: the files 10M_ch2..3 and 10S_ch1, ch5; OUT gets the tables for count.py. The judge's places are those of the whale alone (practice/places.csv)
"""
import pathlib, sys
import numpy as np
import ear, place
from count import HERE, PRACTICE, count, table, write
from practice import sound

HALF = 300
if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); W, M, C, A = [], [], [], []; n = HALF * ear.FS
    for m, (*_, u) in PRACTICE.items():
        x = sound(sys.argv[1], m); x = x[:n] + x[n:2 * n]; quiet = 1e-3 * np.random.default_rng(0).normal(size=3 * ear.FS); R = ear.whales(np.r_[x, quiet].astype("f4"), u)
        for i, w in enumerate(R):
            W.append(dict(microphone=m, whale=i, minutes=len(w["minutes"]), clicks=len(w["clicks"]), score=round(w["score"], 2), own_pulse="" if w["own"] is None else round(w["own"], 2), sure=round(w["sure"], 1)))
            M += [dict(microphone=m, whale=i, s=round(q["mid"] * 60, 1), clicks=q["n"], pure=round(q["pure"], 2), echo=round(q["ms"], 1), drift=round(q["way"], 2), copy=round(q["copy"], 3), distance=round(q["distance"], 1), depth=round(q["depth"], 1)) for q in w["minutes"]]; C += [dict(microphone=m, whale=i, s=f"{t:.4f}") for t in w["clicks"]]
        A += [dict(microphone=m, s=f"{v:.3f}") for v in place.clicks(x)]
    P = sorted((dict(r, whale=int(float(r["s"]) >= HALF), s=float(r["s"]) % HALF) for r in table(HERE / "practice" / "places.csv")), key=lambda r: (r["whale"], r["s"]))
    for name, r in (("whales", W), ("minutes", M), ("clicks", C), ("arrivals", A), ("places", P)): write(out / f"{name}.csv", r)
    R = count(out, PRACTICE); write(out / "every_whale.csv", [{k: v for k, v in r.items() if k != "_"} for r in R])
