#!/usr/bin/env python3
"""The attacks that plan.md names under "Stage 2", with the program of the planned run. 600 pairs each, callers less than 4 degrees apart.

  attack.py DATA short | long | faint | loud | seed      cuts of 8 ms, of 40 ms, donors 6 dB fainter, 6 dB louder, another lot
  attack.py overlap OUT                                  the planned plants: codas that overlap in time apart from those that do not
"""
import csv, pathlib, sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import loss

WAYS = dict(short=dict(cut=(-0.002, 0.006)), long=dict(cut=(-0.002, 0.038)), faint=dict(gain=-6), loud=dict(gain=6), seed=dict(seed=5599))


def one(data, name):
    way = WAYS[name]; loss.CUT = way.get("cut", loss.CUT); plain = loss.taper
    loss.taper = lambda: plain() * 10 ** (way.get("gain", 0) / 20)
    site, runs = loss.load(data)
    got = list(loss.plant(site, runs, {"close": 600}, arms=("near", "local"), seed=way.get("seed", loss.SEED)))
    near, local = ([r["kept"] for r in got if r["arm"] == a] for a in ("near", "local")); k = loss.ratio(got)
    print(f"{name}: {len(near)} pairs, kept {np.mean(near):.3f} near, {np.mean(local):.3f} local, K {k[0]:.3f} ({k[1]:.3f} to {k[2]:.3f}), {k[4]} blocks")


def overlap(out):
    codas = {c["row_idx"]: c for c in loss.Site().codas}; p = [dict(r, kept=int(r["kept"])) for r in csv.DictReader(open(out / "plants.csv", newline=""))]
    long = {i: c["click_times"][-1] - c["start"] for i, c in codas.items()}
    for want in ("close", "wide"):
        some = [r for r in p if r["what"] == want]; local = [r for r in some if r["arm"] == "local"]
        for name, yes in (("overlap", True), ("one after the other", False)):
            def over(r): lag = float(r["lag"]); return lag < long[int(r["host"])] if lag > 0 else -lag < long[int(r["donor"])]
            near = [r for r in some if r["arm"] == "near" and over(r) == yes]
            if len(near) < 20: print(f"{want}, {name}: {len(near)} plants"); continue
            k = loss.ratio(near + local); print(f"{want}, {name}: {len(near)} near plants, kept {np.mean([r['kept'] for r in near]):.3f}, K {k[0]:.3f} ({k[1]:.3f} to {k[2]:.3f})")


if __name__ == "__main__":
    overlap(pathlib.Path(sys.argv[2])) if sys.argv[1] == "overlap" else one(pathlib.Path(sys.argv[1]), sys.argv[2])
