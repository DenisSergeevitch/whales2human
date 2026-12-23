"""Measure click IPIs for the May 2018 W03 pair from the audio. See w03-voices-may-plan.md.

    python -I experiments/w03_may_ipi.py "$D/S04audio/sw140b_Coda_27.flac" "$D/S04/sw140b_Coda_27.xls"

Needs NumPy, SciPy, soundfile and xlrd==2.0.2.
"""
import hashlib
from bisect import bisect_left, bisect_right
import statistics as st
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, filtfilt, hilbert, find_peaks

XLS_SHA = "d815977baef3ef9188bb48fe00b18faf7f55e48969c7df3a00e435a2b74b890e"
FLAC_SHA = "d3edd51e6ef61723d626b478cb50713821feb881e2262722135ead9908221ed0"
TRACK_LAGS = {"A2/b2": 263.26667, "b3/A3": 293.75, "b4/A4": 747.8, "A4/b5": 496.25, "b5/A5": 739.35, "A6/b6": 194.58333}


def split_five(t):
    g = np.diff(t) * 1000
    return (len(t) == 5 and all(200 <= x <= 320 for x in g[:2]) and all(100 <= x <= 200 for x in g[2:])
            and g[0] + g[1] >= 1.4 * (g[2] + g[3]))


def main(flac, xls):
    for path, sha in ((flac, FLAC_SHA), (xls, XLS_SHA)):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"Unexpected checksum: {path}")
    x, fs = sf.read(flac)
    b, a = butter(4, [2000, 20000], btype="band", fs=fs)
    y = filtfilt(b, a, x)
    env = np.abs(hilbert(y))
    peaks, _ = find_peaks(env, height=8 * np.median(env), distance=int(0.020 * fs))
    times = peaks / fs
    print(f"{fs} Hz, {len(x) / fs:.1f} s, {len(peaks)} clicks detected")

    def ipi(t):
        i = int(round(t * fs))
        seg = env[max(i - int(0.001 * fs), 0):i + int(0.012 * fs)]
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
        lo, hi = int(0.0015 * fs), int(0.008 * fs)
        return (lo + int(np.argmax(ac[lo:hi]))) / fs * 1000

    def nearest(t):
        j = int(np.argmin(np.abs(times - t)))
        return times[j] if abs(times[j] - t) <= 0.005 else None

    # Positive control on isolated worksheet rows
    s = xlrd.open_workbook(xls).sheet_by_index(0)
    rows = []
    for r in range(1, s.nrows):
        t = [s.cell_value(r, c) for c in range(4, s.ncols) if s.cell_value(r, c) != ""]
        rows.append((r + 1, float(s.cell_value(r, 3)), t))
    ok, n, diffs = 0, 0, []
    for line, wipi, t in rows:
        others = [u for l2, _, tt in rows if l2 != line for u in tt]
        if any(abs(u - v) < 0.020 for u in t for v in others):
            continue
        clicks = [nearest(v) for v in t]
        clicks = [c for c in clicks if c is not None]
        if len(clicks) < 3:
            continue
        m = st.median(ipi(c) for c in clicks)
        n += 1
        ok += abs(m - wipi) <= 0.10
        diffs.append(m - wipi)
    share = ok / n if n else 0
    print(f"Positive control: {ok}/{n} isolated worksheet rows within 0.10 ms of the worksheet IPI ({100 * share:.0f}%); "
          f"median signed difference {st.median(diffs):+.3f} ms")
    trusted = share >= 0.70
    print("Control " + ("PASSES" if trusted else "FAILS: method not trusted, May pair unresolved"))

    # Locate pairs by their published lags
    found = {}
    for name, lag in TRACK_LAGS.items():
        cands = search(times, lag)
        found[name] = cands
        print(f"{name}: {len(cands)} candidate pair(s) with lag {lag:.2f} +/- 2 ms" +
              ("" if name != "A6/b6" else ", first gap of earlier call 271.6 +/- 2 ms required"))
    a6 = [c for c in found["A6/b6"] if abs((c[0][1] - c[0][0]) * 1000 - 271.6) <= 2]
    print(f"A6/b6 candidates meeting both timing rules: {len(a6)}")
    if len(a6) != 1:
        starts = sorted({round(float(c[0][0]), 1) for c in a6})
        print(f"  earlier-call starts (s): {len(starts)} distinct, first ten {starts[:10]}")
        print("Verdict: ABSTAIN (pair not uniquely located)")
        return
    ta, tb = a6[0]
    ia, ib = [ipi(t) for t in ta], [ipi(t) for t in tb]
    ma, mb = st.median(ia), st.median(ib)
    d = abs(ma - mb)
    gap = max(abs(u - v) for u, v in zip(np.diff(ta), np.diff(tb))) * 1000
    cls = "distinct" if d > 0.10 else ("same" if d <= 0.05 else "ambiguous")
    if cls == "same" and gap < 2:
        cls = "echo-like"
    print(f"A6 starts {ta[0]:.4f} s, clicks IPI {np.round(ia, 3)} -> {ma:.4f} ms")
    print(f"b6 starts {tb[0]:.4f} s, clicks IPI {np.round(ib, 3)} -> {mb:.4f} ms")
    print(f"dIPI {d:.4f} ms, largest gap difference {gap:.1f} ms, class {cls}")
    for name, cands in found.items():
        if name != "A6/b6" and len(cands) == 1:
            (u, v), = cands
            print(f"  {name}: {st.median(ipi(t) for t in u):.4f} / {st.median(ipi(t) for t in v):.4f} ms")
    print("Verdict: " + (cls.upper() if trusted else "UNRESOLVED (control failed)"))


def search(times, lag):
    """Pairs of split-five trains whose starts differ by lag +/- 2 ms."""
    out = []
    T = list(times)
    for i, t0 in enumerate(T):
        for j in range(i + 1, len(T)):
            if T[j] - t0 > lag / 1000 + 0.002:
                break
            if abs((T[j] - t0) * 1000 - lag) > 2:
                continue
            for a in trains(T, i):
                for b in trains(T, j):
                    if set(a) & set(b):
                        continue
                    if split_five(np.array(a)) and split_five(np.array(b)):
                        out.append((np.array(a), np.array(b)))
    return out


def trains(T, i):
    """Five-click sequences from T[i] whose gaps already fit the split-five ranges."""
    ranges = [(0.200, 0.320), (0.200, 0.320), (0.100, 0.200), (0.100, 0.200)]
    res = [[T[i]]]
    for lo_s, hi_s in ranges:
        nxt = []
        for seq in res:
            lo, hi = bisect_left(T, seq[-1] + lo_s), bisect_right(T, seq[-1] + hi_s)
            nxt += [seq + [u] for u in T[lo:hi]]
        res = nxt
    return res


if __name__ == "__main__":
    main(*sys.argv[1:3])
