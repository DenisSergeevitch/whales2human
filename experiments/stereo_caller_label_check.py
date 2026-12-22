"""Second implementation for experiments/stereo-caller-label-plan.md, written from the plan.

Differences from the scorer: its own table parser (csv.reader by column index) and clip join,
delay method M2 (resample_poly x8 of a 2 ms window, time-domain lags, parabolic vertex),
and the rotation null evaluated exactly: each cluster's offset is swept on a 5 ms grid and the
per-cluster count distributions are convolved, giving E and p without random draws.

usage: python3 -I experiments/stereo_caller_label_check.py "$D"
"""
import csv
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

FS, UP = 120000, 8
D = sys.argv[1]
GRID = 0.005


def f(x):
    try:
        return float(x)
    except ValueError:
        return 0.0


with open(f"{D}/S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig", newline="") as fh:
    rd = csv.reader(fh)
    head = next(rd)
    ix = {h: i for i, h in enumerate(head)}
    rows = []
    for ln, v in enumerate(rd, start=2):
        if v[ix["Tag"]] != "sw061b":
            continue
        n = int(f(v[ix["nClicks"]]))
        gaps = []
        for k in range(1, 41):
            g = f(v[ix[f"ICI{k}"]])
            if g <= 0:
                break
            gaps.append(g)
        gaps = gaps[: max(n - 1, 0)]
        clicks = f(v[ix["TsTo"]]) + np.concatenate([[0.0], np.cumsum(gaps)])
        full = n <= 40 and len(gaps) == n - 1
        rows.append({"ln": ln, "rec": v[ix["REC"]], "wh": int(f(v[ix["Whale"]])),
                     "role": {"1.0": "W", "1": "W", "0.0": "O", "0": "O"}.get(v[ix["Focal"]].strip(), "?"),
                     "c": clicks, "s": clicks[0], "e": clicks[-1] if full else None,
                     "r": clicks[-1], "full": full, "dur": f(v[ix["Duration"]]), "d": None})

# clusters (30 s)
rows.sort(key=lambda r: (r["s"], r["ln"]))
cid, reach, win = -1, -1e18, []
for r in rows:
    if r["s"] > reach + 30:
        cid += 1
        win.append([r["s"], r["r"]])
        reach = r["r"]
    else:
        reach = max(reach, r["r"])
        win[cid][1] = reach
    r["k"] = cid

# join: lines 2-219, REC by first appearance, then whale, then line
sub = sorted([r for r in rows if 2 <= r["ln"] <= 219], key=lambda r: r["ln"])
recorder = list(dict.fromkeys(r["rec"] for r in sub))
seq = [r for rec in recorder for r in sorted((q for q in sub if q["rec"] == rec), key=lambda q: (q["wh"], q["ln"]))]
clips = [c for c in range(1204, 1423) if c != 1390]
assert len(seq) == len(clips) == 218

sos = butter(4, [2000, 45000], fs=FS, btype="bandpass", output="sos")
tt = np.array(sorted((t, r["ln"]) for r in rows for t in r["c"]))
nacc = 0
for clip, r in zip(clips, seq):
    x, fs = sf.read(f"{D}/S07/{clip}.wav", always_2d=True)
    assert fs == FS and x.shape[1] == 2 and abs(len(x) - FS * (r["dur"] + 1)) <= 2.5
    y = sosfiltfilt(sos, x, axis=0)
    fl = np.median(np.abs(y), axis=0)
    ds = []
    for t in r["c"]:
        k = int(round((t - r["s"] + 0.5) * FS))
        if k < 1440 or k > len(y) - 1441:
            continue
        near = tt[(tt[:, 0] >= t - 0.003) & (tt[:, 0] <= t + 0.003)]
        if (near[:, 1] != r["ln"]).any():
            continue
        z = np.abs(y[k - 240:k + 241]).sum(axis=1)
        p = k - 240 + int(np.argmax(z))
        if np.abs(x[p - 60:p + 61]).max() >= 0.999:
            continue
        if not (np.abs(y[p - 3:p + 4]).max(axis=0) > 10 * fl).all():
            continue
        a = resample_poly(y[p - 120:p + 120, 0], UP, 1)
        b = resample_poly(y[p - 120:p + 120, 1], UP, 1)
        mid, half = len(a) // 2, 60 * UP
        u = a[mid - half:mid + half]
        K = int(40e-6 * FS * UP) + 1
        cc = np.array([u @ b[mid - half + j:mid + half + j] for j in range(-K, K + 1)])
        j = int(np.argmax(cc))
        if j in (0, len(cc) - 1):
            continue
        v = b[mid - half + j - K:mid + half + j - K]
        if cc[j] / np.sqrt((u @ u) * (v @ v)) < 0.7:
            continue
        y0, y1, y2 = cc[j - 1:j + 2]
        dl = (j - K + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)) / (FS * UP) * 1e6
        ds.append(dl)
    nacc += len(ds)
    r["d"] = float(np.median(ds)) if len(ds) >= 3 else None
print("accepted clicks (M2)", nacc, "; measured codas", sum(r["d"] is not None for r in seq))


def cls(c, b, two=4.0):
    if c["d"] is None or b["d"] is None:
        return "unmeasured"
    x = abs(c["d"] - b["d"])
    return "two" if x > two else ("same" if x <= 2.0 else "unresolved")


for eff in ("J737", "J548"):
    trole, crole = ("W", "O") if eff == "J737" else ("O", "W")
    seqs = {}
    for r in rows:
        if r["role"] == trole:
            seqs.setdefault("W" if trole == "W" else (r["rec"], r["wh"]), []).append(r)
    T = []
    for q in seqs.values():
        for a, b in zip(q, q[1:]):
            if a["full"] and a["e"] < b["s"] <= a["e"] + 60 and a["k"] == b["k"] and 2 <= b["ln"] <= 219:
                T.append(b)
    C = [r for r in rows if r["role"] == crole and 2 <= r["ln"] <= 219]
    out = {}
    for lab, ok in (("table", lambda c, b: True), ("stereo", lambda c, b: cls(c, b) == "two")):
        O = sum(any(b["s"] - 1 < c["s"] <= b["s"] and ok(c, b) for c in C) for b in T)
        # exact rotation null per cluster on a grid, then convolution
        dist = np.array([1.0])
        E = 0.0
        for k in sorted(set(c["k"] for c in C)):
            lo, hi = win[k]
            L = hi - lo
            Tk = [b for b in T if b["k"] == k]
            Ck = [c for c in C if c["k"] == k]
            if not Tk:
                continue
            us = np.arange(0, L, GRID) if L > 0 else np.array([0.0])
            counts = []
            for uu in us:
                on = [lo + (c["s"] - lo + uu) % L if L > 0 else c["s"] for c in Ck]
                counts.append(sum(any(b["s"] - 1 < t <= b["s"] and ok(c, b) for c, t in zip(Ck, on)) for b in Tk))
            counts = np.array(counts)
            E += counts.mean()
            pk = np.bincount(counts) / len(counts)
            dist = np.convolve(dist, pk)
        p = dist[O:].sum() if O < len(dist) else 0.0
        out[lab] = (O, E, O / E, p)
        print(f"{eff} {lab}: targets {len(T)} O {O} E {E:.2f} R {O/E:.3f} exact p_upper {p:.4f}")
    rt, rs = out["table"][2], out["stereo"][2]
    print(f"{eff} rho {(rs - 1) / (rt - 1):.3f}")
    kp = []
    for b in T:
        cs = [c for c in C if b["s"] - 1 < c["s"] <= b["s"]]
        if cs:
            c = max(cs, key=lambda c: (c["s"], c["ln"]))
            kp.append((b["ln"], c["ln"], cls(c, b), None if c["d"] is None or b["d"] is None else round(abs(c["d"] - b["d"]), 2)))
    n = {k: sum(1 for x in kp if x[2] == k) for k in ("two", "same", "unresolved", "unmeasured")}
    print(f"{eff} key pairs {len(kp)} classes {n}")
    print(f"{eff} pairs:", sorted(kp))
