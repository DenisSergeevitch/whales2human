"""Sensitivity checks added after the primary score (exploratory, not in the plan).

Usage: python3 -I experiments/tempo-momentum/sensitivity.py D --out FILE
Reuses the loaders and features of score.py unchanged.
S1  momentum on top of repeat-last only: y = L + e*D (e fit on dev) vs y = L.
S2  primary models with the gap limit at 10 s instead of 60 s.
S3  primary models on targets whose record has earlier same-count codas (I_none = 0).
S4  root-mean-square error of each model (point forecast only, no sigma).
"""
import argparse
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S  # noqa: E402

OUT = []


def say(*a):
    OUT.append(" ".join(str(x) for x in a))


def build(data, gap):
    S.GAP = gap
    pins = S.pinned(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    p19 = os.path.join(data, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    if S.sha(p19) != S.S19A_SHA:
        sys.exit("S19A checksum mismatch")
    s19 = S.load_s19a(p19)
    s04, _ = S.load_s04(os.path.join(data, "S04"), pins)
    S.mark_disputed(s19)
    S.mark_disputed(s04)
    dev_rows = [r for r in s19 if r["date"] in S.DEV]
    lat_rows = [r for r in s19 if r["date"] in S.LATER]
    dev0, _ = S.targets(dev_rows)
    cm = {}
    for x in dev0:
        cm.setdefault(x["n"], []).append(x["y"])
    cm = {k: float(np.mean(v)) for k, v in cm.items()}
    am = float(np.mean([x["y"] for x in dev0]))
    return S.targets(dev_rows, cm, am)[0], S.targets(lat_rows, cm, am)[0], S.targets(s04, cm, am)[0]


def rmse(t, mu):
    y = np.array([x["y"] for x in t])
    return math.sqrt(float(np.mean((y - mu) ** 2)))


def primary(dev, sets, label):
    MO = S.RIV + ["D"]
    bR, sR = S.fit(dev, S.RIV)
    bM, sM = S.fit(dev, MO)
    say(f"{label}: dev n={len(dev)}, e={bM[-1]:+.4f}")
    for name, t in sets:
        if len(t) == 0:
            say(f"  {name}: no targets")
            continue
        g = S.ll(t, MO, bM, sM) - S.ll(t, S.RIV, bR, sR)
        say(f"  {name}: n={len(t)} gain Mo-R {g.mean():+.5f} nats")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    say("# Sensitivity checks (exploratory, added after the primary score)")
    dev, lat, s4 = build(a.data, 60.0)
    # S1
    Ddev = np.array([x["D"] for x in dev])
    r = np.array([x["y"] - x["L"] for x in dev])
    e = float(Ddev @ r / (Ddev @ Ddev))
    s0 = math.sqrt(float(np.mean(r ** 2)))
    s1 = math.sqrt(float(np.mean((r - e * Ddev) ** 2)))
    say(f"S1 repeat-last + e*D: dev e={e:+.4f}")
    for name, t in [("S04", s4), ("later S19A", lat)]:
        y = np.array([x["y"] for x in t])
        L = np.array([x["L"] for x in t])
        D = np.array([x["D"] for x in t])
        l0 = -0.5 * math.log(2 * math.pi * s0 * s0) - 0.5 * ((y - L) / s0) ** 2
        l1 = -0.5 * math.log(2 * math.pi * s1 * s1) - 0.5 * ((y - L - e * D) / s1) ** 2
        say(f"  {name}: n={len(t)} gain {np.mean(l1 - l0):+.5f} nats; "
            f"sign agreement of D with next change (D!=0): "
            f"{int(np.sum(np.sign(D) == np.sign(y - L)) )}/{int(np.sum((D != 0) & (y != L)))}")
    # S2
    d10, l10, s410 = build(a.data, 10.0)
    primary(d10, [("S04", s410), ("later S19A", l10)], "S2 gap <= 10 s")
    # S3
    dev3 = [x for x in dev if x["In"] == 0]
    primary(dev3, [("S04", [x for x in s4 if x["In"] == 0]),
                   ("later S19A", [x for x in lat if x["In"] == 0])], "S3 records with earlier same-count codas")
    # S4
    MO = S.RIV + ["D"]
    bR, _ = S.fit(dev, S.RIV)
    bM, _ = S.fit(dev, MO)
    for name, t in [("dev S19A", dev), ("later S19A", lat), ("S04", s4)]:
        say(f"S4 RMSE {name}: R0 {rmse(t, np.array([x['L'] for x in t])):.5f} "
            f"R1 {rmse(t, np.array([x['Mw'] for x in t])):.5f} "
            f"R {rmse(t, S.design(t, S.RIV) @ bR):.5f} Mo {rmse(t, S.design(t, MO) @ bM):.5f}")
    with open(a.out, "w") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))


if __name__ == "__main__":
    main()
