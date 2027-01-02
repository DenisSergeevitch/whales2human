#!/usr/bin/env python3
"""The finder of T-5722 (../coda-catalogue/finder.py, same settings) at other recorders, and the grades.
   python3 find.py OUT.csv [RECORDING ...]     reads the named recordings of recordings.csv (without names all 968) from the public archive and writes every row with its grade
   python3 find.py compare OUT.csv             says which rows of our tables come again
Most are read as they are, 200,000 samples a second. Blake Escarpment has 16,000 on four microphones: the first one is raised to 200,000, so there is no sound over 8 kHz."""
import csv, sys, io, pathlib, urllib.request
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "coda-catalogue"))
import finder as f
from grade import marks, grade
w = f.w; m = f.pacific; m.PREFIX, m.BUCKET = "", "https://storage.googleapis.com/noaa-passive-bioacoustic/"
def hunt(x):
    x = np.array(x, "f4"); R = []
    if len(x) < 5 * m.FS or np.abs(x).max() == 0: return R
    w.CLICK_DB = f.LOW; z = w.clicks(x)
    if len(z["t"]) < 3: return R
    pr = f.prep(dict(t=z["t"].astype("f8"), s=z["s"].astype("f4"), w=z["w"], k=z["k"].astype("f4")), z["L"])
    if not pr: return R
    z, C, A = pr; L = []
    for q in f.SET["ways"].values():
        X = f.mix(C, A, q["alike"]); mu, sd, b = (np.array(q[k]) for k in ("mean", "sd", "weights"))
        for S, F, level, colour in f.find(z, C, A, X): L.append((float(b[0] + ((np.array(F) - mu) / sd) @ b[1:]), S, level, X))
    L.sort(key=lambda q: -q[0]); used = set()
    for s, S, level, X in L:
        if not used.isdisjoint(S.tolist()): continue
        used |= set(S.tolist())
        if s > f.CUT:
            near = np.abs(z["t"] - (z["t"][S[0]] + z["t"][S[-1]]) / 2) < 4.5
            R.append([round(s, 3), z["t"][S].round(5), round(level, 1), sum(int(f.go(X, z["t"], z["s"].astype("f8"), S.astype(np.int64), e)) for e in (-1, 1)), z["t"][near].round(4), z["s"][near].round(1)])
    return R
def read(r):
    if r["place"] == "Blake Escarpment":
        import soundfile; from scipy.signal import resample_poly
        x, fs = soundfile.read(io.BytesIO(urllib.request.urlopen(m.BUCKET + r["file"], timeout=120).read()), dtype="float32", always_2d=True); x = x[:, 0]; assert fs == 16000
        for u in np.arange(0, max(1, len(x) / fs - f.LAP), f.LEN - f.LAP): yield u, resample_poly(x[int(u * fs):int((u + f.LEN) * fs)], 25, 2)
    else:
        end = float(m.length(r["file"]))
        for u in np.arange(0, max(1, end - f.LAP), f.LEN - f.LAP): x, t0 = m.sound(r["file"], int(r["bytes"]), float(u), min(u + f.LEN, end - .1)); yield t0, x
def calls(r):
    L = sorted(([q[0], q[1] + t0, q[2], q[3], q[4] + t0, q[5]] for t0, x in read(r) for q in hunt(x)), key=lambda q: -q[0]); keep = []; real = []
    for q in L:                                                         # the pieces overlap: each row once
        if not any(abs(k[1][0] - q[1][0]) < 12 and (np.abs(k[1][:, None] - q[1][None]).min(0) < .003).sum() >= 2 for k in keep): keep.append(q)
    for s, T, level, goes, t, l in sorted(keep, key=lambda q: -q[2]):   # the same call heard twice: the louder one
        if len(T) + goes > 10 or any(len(k) == len(T) and abs(k[0] - T[0]) < .5 and np.abs(np.diff(k) - np.diff(T)).max() < .004 for k in real): continue
        real.append(T); a = marks(T, t, l); yield [r["place"], r["recorder"], r["recording"], f"{T[0]:.4f}", len(T), " ".join(f"{v:.4f}" for v in np.diff(T)), round(level), *a, grade(*a, "new finder")]
if __name__ == "__main__":
    R = list(csv.DictReader(open(HERE / "recordings.csv")))
    if sys.argv[1] == "compare":
        N = list(csv.DictReader(open(sys.argv[2]))); done = {q["recording"] for q in N}; key = lambda q: (q["recording"], round(float(q["start_s"]), 2), q["nClicks"]); O = {key(q): q["grade"] for t in ("codas", "unsure", "left-out", "also-in-the-project") for q in csv.DictReader(open(HERE / (t + ".csv"))) if q["recording"] in done}
        G = {key(q): q["grade"] for q in N}; print(len(done), "recordings with a row,", len(O), "rows in our tables,", sum(k in G for k in O), "come again,", sum(G.get(k) == g for k, g in O.items()), "with the same grade,", sum(k not in O for k in G), "other rows")
    else:
        with open(sys.argv[1], "w", newline="") as h:
            c = csv.writer(h, lineterminator="\n"); c.writerow("place recorder recording start_s nClicks gaps level_db copy goes_on louder grade".split())
            for r in R:
                if not sys.argv[2:] or r["recording"] in sys.argv[2:]: c.writerows(calls(r)); h.flush()
