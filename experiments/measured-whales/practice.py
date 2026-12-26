#!/usr/bin/env python3
"""Practice in a crowd: the one whale of 30 March 2002 laid over itself 3 to 5 times. Does the ear read each of them as it reads the whale alone?

    python3 practice.py read FOLDER FROM TO OUT.csv     scenes number FROM to TO - 1 (FOLDER: the files 10M_ch2..3 and 10S_ch1, ch5)
    python3 practice.py OUT.csv                         the count

A scene is 15 minutes long. Each of its whales comes from a microphone and a moment drawn by lot, up to 6 dB louder or fainter, and pressed together in time by 1, 1.25 or 1.5.
Pressing makes a smaller whale in a smaller sea: its own pulses, both echoes and all distances shrink alike.
"""
import csv, pathlib, sys
from fractions import Fraction
import numpy as np
import ear
from count import GOOD, PRACTICE, table, write

LONG = 900; ENOUGH = {"J": 600}         # s: a scene; the sound that there is of J (1500 s of the others)


def sound(folder, m):
    import scipy.io.wavfile as wav
    c, late = PRACTICE[m][:2]; x = np.concatenate([wav.read(p)[1] for p in sorted(pathlib.Path(folder).glob(c + "_*.wav"), key=lambda p: int(p.stem.split("_")[-1].split("-")[0]))]).astype("f4"); return x[int(late * ear.FS):] / np.median(np.abs(x[::97]))


def alone(x, u):
    """the whale alone: s, delay of the surface echo, delay of the ground's copy, own pulse"""
    W = [w for w in ear.whales(x, u) if w["score"] >= GOOD]; q = sorted((v["mid"] * 60, v["ms"], v["copy"]) for w in W for v in w["minutes"]); return np.array(q), float(np.median([w["own"] for w in W if w["own"]]))


def scene(X, seed):
    from scipy.signal import resample_poly
    rng = np.random.default_rng(seed); C = []; y = np.zeros(LONG * ear.FS, "f4")
    for _ in range(rng.integers(3, 6)):
        f = Fraction(int(rng.integers(4, 7)), 4); m = "GHIJ"[rng.integers(4)]; top = ENOUGH.get(m, 1500) - LONG * f; a = float(rng.uniform(0, top)) if top > 0 else 0.; db = float(rng.uniform(-6, 6)); C.append((m, float(f), a))
        x = X[m][int(a * ear.FS):int((a + LONG * f) * ear.FS)]; x = resample_poly(x, f.denominator, f.numerator) if f != 1 else x; x = x[:len(y)]; y[:len(x)] += x.astype("f4") * 10 ** (db / 20)
    return y, C


def one(X, T, own, seed):
    y, C = scene(X, seed); R = []
    for w in ear.whales(y, 1546.):
        s, ms, cp = (np.array([q[k] for q in w["minutes"]]) for k in ("mid", "ms", "copy")); best = None
        for i, (m, f, a) in enumerate(C):
            t = a + s * 60 * f
            if t[-1] > ENOUGH.get(m, 1500): continue
            e = float(np.median(np.abs(ms - np.interp(t, T[m][:, 0], T[m][:, 1]) / f))); best = min(best or (9e9,), (e, i, m, f, t))
        e, i, m, f, t = best; u = PRACTICE[m][4]; c = np.interp(t, T[m][:, 0], T[m][:, 2]); r = lambda v: ear.both(ms * f, v, u)[0]
        R.append(dict(scene=seed, whales=len(C), whale=i if e < 8 else "nobody", microphone=m if e < 8 else "", pressed=f if e < 8 else "", minutes=len(s), clicks=len(w["clicks"]), score=round(w["score"], 2), echo=round(float(np.median(ms)), 1), copy=round(float(np.median(cp)), 2), copy_alone=round(float(np.median(c / f)), 2) if e < 8 else "", distance_off=round(float(np.median(np.abs(r(cp * f) / r(c) - 1))), 3) if e < 8 else "", own_pulse="" if w["own"] is None else round(w["own"], 2), own_alone=round(own[m] / f, 2) if e < 8 else ""))
    return R


def count(R):
    A = [r for r in R if r["whale"] != "nobody"]; G = [r for r in A if float(r["score"]) >= GOOD]; right = lambda Q: sum(abs(float(r["copy"]) / float(r["copy_alone"]) - 1) <= .2 for r in Q); d = np.array([float(r["distance_off"]) for r in G]); P = [r for r in G if r["own_pulse"]]
    print(f"{len({r['scene'] for r in R})} scenes, {len(R)} whales heard for {ear.FEW} minutes or more, {len(R) - len(A)} of them belong to nobody"); print(f"The ground's copy is read within 20 in 100 of its delay when the whale is alone: {right(A)} of {len(A)}; score {GOOD:.0f} or more: {right(G)} of {len(G)}")
    print("   by microphone", {m: f"{right([r for r in G if r['microphone'] == m])} of {sum(r['microphone'] == m for r in G)}" for m in "GHIJ"}, " by pressing", {f: f"{right([r for r in G if float(r['pressed']) == f])} of {sum(float(r['pressed']) == f for r in G)}" for f in (1., 1.25, 1.5)}, " by whales in the scene", {n: f"{right([r for r in G if int(r['whales']) == n])} of {sum(int(r['whales']) == n for r in G)}" for n in (3, 4, 5)})
    print(f"The distance differs from that of the whale alone by {100 * np.median(d):.0f} in 100 in the middle, by {100 * np.quantile(d, .9):.0f} or less in 90 of 100"); print(f"The whale's own later pulse is named in {len(P)} of {len(G)}, within 5 in 100 of that alone in {sum(abs(float(r['own_pulse']) / float(r['own_alone']) - 1) <= .05 for r in P)}")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        X = {m: sound(sys.argv[2], m) for m in PRACTICE}; S = {m: alone(X[m], PRACTICE[m][4]) for m in X}; T, own = {m: v[0] for m, v in S.items()}, {m: v[1] for m, v in S.items()}; print("alone:", {m: (len(T[m]), round(own[m], 2)) for m in T}); R = []
        for s in range(int(sys.argv[3]), int(sys.argv[4])): R += one(X, T, own, s); print(s, len(R), flush=True)
        write(sys.argv[5], R)
    else: count(table(sys.argv[1]))
