"""Second implementation of the two core results, written separately from the other
scripts in this folder and importing none of them:
  (a) the frozen per-clip classes and the block support table (PLAN.md decision rule),
  (b) the threshold-free crop-edge rank.
Same frozen definitions; own WAV reading, smoothing (running sums), peak picking,
matching (full offset grid for free placement), decoy draw, classes and Wilson bounds.

usage: python3 -I check.py --self-test
       python3 -I check.py D [OUT_DIR]   (OUT_DIR: compare clip by clip with classes.csv
                                          and edge_rank.csv from the main scripts; 3 processes)
"""
import csv
import hashlib
import math
import os
import random
import sys
import tempfile
import wave
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt

MAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clip-rows.csv")
SHA_DC = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
SHA_S07 = "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"
K_MAD, REL, SEP, TOL, SMOOTH = 15.0, 0.05, 0.005, 0.002, 0.0005
EDGE, STEP, WIN, SCALES, NDEC = 0.5, 0.00025, 0.005, (0.99, 1.0, 1.01), 40
BLOCKS = ["44.1k mono", "120k", "96k", "44.1k stereo", "48k"]


def digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).digest()


def wav(path):
    with wave.open(path, "rb") as w:
        fs, nch = w.getframerate(), w.getnchannels()
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, "<i2").reshape(-1, nch) / 32768.0, fs


def env(x, fs):
    """Median-normalised, boxcar-smoothed band-pass envelope per channel; the boxcar
    is aligned as numpy's 'same' convolution (window ends (k-1)//2 samples ahead)."""
    sos = butter(4, (2000.0, min(20000.0, 0.45 * fs)), btype="bandpass", fs=fs, output="sos")
    a = np.abs(hilbert(sosfiltfilt(sos, x, axis=0), axis=0))
    k = max(1, int(round(SMOOTH * fs)))
    if k > 1:
        n = a.shape[0]
        c = np.vstack([np.zeros((1, a.shape[1])), np.cumsum(a, axis=0)])
        hi = np.minimum(np.arange(n) + (k - 1) // 2, n - 1)
        lo = np.maximum(np.arange(n) + (k - 1) // 2 - k + 1, 0)
        a = (c[hi + 1] - c[lo]) / k
    return a / (np.median(a, axis=0) + 1e-12)


def peaks(e, fs):
    """Local maxima (plateau midpoint) at or above max(1 + K_MAD*MAD, REL*max), then
    greedy by height: drop any peak closer than the separation to a taller kept one."""
    thr = max(1.0 + K_MAD * (np.median(np.abs(e - 1.0)) + 1e-12), REL * e.max())
    n, found = len(e), []
    for i in np.flatnonzero(e >= thr):
        if i == 0 or e[i - 1] >= e[i]:
            continue
        j = i
        while j + 1 < n and e[j + 1] == e[i]:
            j += 1
        if j + 1 < n and e[j + 1] < e[i]:
            found.append((i + j) // 2)
    sep = max(1, int(SEP * fs))
    kept = []
    for p in sorted(found, key=lambda p: -e[p]):
        if all(abs(p - q) >= sep for q in kept):
            kept.append(p)
    return np.array(sorted(kept)) / fs


def hits(det, times):
    """Number of times with a detection within TOL, per row of times."""
    if len(det) == 0:
        return np.zeros(times.shape[0], int)
    j = np.searchsorted(det, times)
    left, right = det[np.maximum(j - 1, 0)], det[np.minimum(j, len(det) - 1)]
    near = np.minimum(np.abs(times - left), np.abs(times - right))
    return (near <= TOL).sum(axis=-1)


def anchored(dets, clicks):
    offs = EDGE - WIN + STEP * np.arange(int(round(2 * WIN / STEP)) + 1)
    return max(int(hits(d, offs[:, None] + s * clicks[None, :]).max()) for d in dets for s in SCALES)


def free(dets, clicks, dur):
    best = 0
    for d in dets:
        for s in SCALES:
            span = s * clicks[-1]
            if span >= dur or len(d) == 0:
                continue
            offs = STEP * np.arange(int(math.floor((dur - span) / STEP)) + 1)
            best = max(best, int(hits(d, offs[:, None] + s * clicks[None, :]).max()))
    return best


def edge_rank(emax, fs):
    dur, w = len(emax) / fs, int(0.005 * fs)

    def top(t):
        i = int(round(t * fs))
        seg = emax[max(0, i - w):min(len(emax), i + w + 1)]
        return seg.max() if len(seg) else None

    out = []
    for t0 in (EDGE, dur - EDGE):
        ref = top(t0)
        others = [top(t0 + sgn * k * 0.025) for k in range(1, 19) for sgn in (-1, 1)
                  if 0.0 <= t0 + sgn * k * 0.025 <= dur]
        others = [v for v in others if v is not None]
        out.append(round((sum(v < ref for v in others) + 0.5 * sum(v == ref for v in others)) / len(others), 4))
    return out


def blk(fs, nch):
    return {120000: "120k", 96000: "96k", 48000: "48k"}.get(fs, "44.1k mono" if nch == 1 else "44.1k stereo")


def clip_job(job):
    path, row, decoys = job
    x, fs = wav(path)
    e = env(x, fs)
    out = dict(block=blk(fs, x.shape[1]), fs=fs, nch=x.shape[1], edge=edge_rank(e.max(axis=1), fs))
    if row is not None:
        dets = [peaks(e[:, c], fs) for c in range(e.shape[1])]
        clicks = np.concatenate([[0.0], np.cumsum(row["ici"])])
        f = anchored(dets, clicks) / row["n"]
        ff = free(dets, clicks, x.shape[0] / fs) / row["n"]
        q = sum(anchored(dets, np.concatenate([[0.0], np.cumsum(r["ici"])])) / r["n"] >= 0.8 for r in decoys) / len(decoys)
        if max(len(d) for d in dets) < 3 or q > 0.25:
            cls = "unreadable"
        elif f >= 0.8:
            cls = "supported"
        elif f < 0.5 and ff < 0.8:
            cls = "contradicted"
        else:
            cls = "unclear"
        out.update(cls=cls, q=q)
    return out


def wilson(k, n):
    z = 1.96
    p, den = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / den, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def num(v):
    try:
        return float(v)
    except ValueError:
        return 0.0


def rows_of(dcf):
    rows = {}
    with open(dcf, encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            n = int(num(r["nClicks"]))
            ici = [num(r[f"ICI{k}"]) for k in range(1, n)] if n <= 10 else []
            day, mon, yr = r["Date"].replace("-", "/").split("/")
            rows[line] = dict(n=n, ici=ici, date=(yr, mon, day),
                              ok=2 <= n <= 10 and all(g > 0 for g in ici))
    return rows


def run(d, out_dir):
    s07, dcf = os.path.join(d, "S07"), os.path.join(d, "S01", "DominicaCodas.csv")
    if hashlib.sha256(open(dcf, "rb").read()).hexdigest() != SHA_DC:
        raise SystemExit("DominicaCodas.csv checksum differs")
    if hashlib.sha256(b"".join(digest(os.path.join(s07, f"{c}.wav")) for c in range(1, 1502))).hexdigest() != SHA_S07:
        raise SystemExit("S07 digest differs")
    rows = rows_of(dcf)
    with open(MAP, newline="") as f:
        joined = {int(r["clip"]): int(r["line"]) for r in csv.DictReader(f)}
    same_n = defaultdict(list)
    for line in sorted(rows):
        if rows[line]["ok"]:
            same_n[rows[line]["n"]].append(line)
    jobs = []
    for c in range(1, 1502):
        r = rows[joined[c]] if c in joined else None
        if r is None or not r["ok"] or r["n"] < 3:
            jobs.append((os.path.join(s07, f"{c}.wav"), None, None))
            continue
        pool = [ln for ln in same_n[r["n"]] if rows[ln]["date"] != r["date"]]
        pick = random.Random(c).sample(pool, min(NDEC, len(pool)))
        jobs.append((os.path.join(s07, f"{c}.wav"), r, [rows[ln] for ln in pick]))
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = dict(zip(range(1, 1502), ex.map(clip_job, jobs, chunksize=16)))

    print("(a) frozen classes by block: supported / readable and informative, Wilson 95%")
    for b in BLOCKS:
        rs = [v for v in res.values() if v["block"] == b and "cls" in v]
        inf = [v for v in rs if v["cls"] != "unreadable"]
        k = sum(v["cls"] == "supported" for v in inf)
        lo, hi = wilson(k, len(inf))
        print(f"{b:13s} clips {len(rs):4d} | supported {k}/{len(inf)} = {k / len(inf):.3f} [{lo:.3f}, {hi:.3f}] | "
              f"contradicted {sum(v['cls'] == 'contradicted' for v in inf)} | unclear {sum(v['cls'] == 'unclear' for v in inf)} | "
              f"unreadable {len(rs) - len(inf)} | chance {sum(v['q'] for v in inf) / len(inf):.3f}")
    print("(b) crop-edge rank >= 0.9: start / end / both (chance 0.10 / 0.10 / 0.01)")
    groups = defaultdict(list)
    for c, v in res.items():
        groups[v["block"] if "cls" in v else f"unjoined {v['fs']} Hz x{v['nch']}"].append(v["edge"])
    for b in BLOCKS + sorted(g for g in groups if g not in BLOCKS):
        e = groups[b]
        k = sum(s >= 0.9 for s, _ in e)
        lo, hi = wilson(k, len(e))
        print(f"{b:22s} clips {len(e):4d} | start {k / len(e):.3f} [{lo:.3f}, {hi:.3f}] | end "
              f"{sum(t >= 0.9 for _, t in e) / len(e):.3f} | both {sum(s >= 0.9 and t >= 0.9 for s, t in e) / len(e):.3f}")
    if out_dir:
        with open(os.path.join(out_dir, "classes.csv"), newline="") as f:
            main_cls = {int(r["clip"]): r["cls"] for r in csv.DictReader(f)}
        with open(os.path.join(out_dir, "edge_rank.csv"), newline="") as f:
            main_edge = {int(r["clip"]): [float(r["start_rank"]), float(r["end_rank"])] for r in csv.DictReader(f)}
        diff = [c for c in main_cls if res[c].get("cls") != main_cls[c]]
        ediff = [c for c in main_edge if res[c]["edge"] != main_edge[c]]
        print(f"agreement with the main scripts: classes {len(main_cls) - len(diff)}/{len(main_cls)}"
              f" (differ: {diff[:20]}); edge ranks {len(main_edge) - len(ediff)}/{len(main_edge)} (differ: {ediff[:20]})")


def self_test():
    fs, ici = 48000, [0.20, 0.25, 0.18, 0.30]
    clicks = np.concatenate([[0.0], np.cumsum(ici)])
    with tempfile.TemporaryDirectory() as d:
        for name, start, want in (("on", 0.5, True), ("off", 0.7, False)):
            rng = np.random.default_rng(3)
            n = int(round((clicks[-1] + 1.0) * fs))
            x = rng.normal(0, 300, (n, 1))
            t = np.arange(96) / fs
            burst = 12000 * np.sin(2 * np.pi * 9000 * t) * np.exp(-t / 0.0004)
            for c in start + clicks:
                i = int(round(c * fs))
                if i + 96 <= n:
                    x[i:i + 96, 0] += burst
            path = os.path.join(d, name + ".wav")
            with wave.open(path, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(fs)
                w.writeframes(np.clip(np.round(x), -32768, 32767).astype("<i2").tobytes())
            row = dict(n=5, ici=ici)
            decoy = dict(n=5, ici=[0.08, 0.08, 0.08, 0.35])
            out = clip_job((path, row, [decoy]))
            assert out["block"] == "48k"
            assert (out["cls"] == "supported") == want, out
            assert (min(out["edge"]) >= 0.9) == want, out
    assert peaks(np.array([1, 5, 5, 5, 1, 1, 1, 1, 9, 1, 1.0]), 1000.0).tolist() == [0.002, 0.008]
    lo, hi = wilson(0, 21)
    assert lo == 0 and abs(hi - 0.1546) < 1e-3
    print("check self-test passed")


if __name__ == "__main__":
    if sys.argv[1] == "--self-test":
        self_test()
    else:
        run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
