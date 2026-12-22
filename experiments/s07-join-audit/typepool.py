"""Reviewer check (exploratory, added after review): do the clips hold other
codas of the paired row's type or date?

Free placement only. For each 44.1 kHz (mono and stereo) and 48 kHz clip whose
row has 3-10 clicks, the paired row (J) and up to 20 rows from each of four
pools with the same click count are placed anywhere in the clip:
  SS  same date, same CodaType      SD  same date, other type
  OS  other date, same type         OD  other date, other type
If a clip holds codas of its encounter or of the paired type, SS and OS should
fit better than SD and OD. The 44.1 kHz mono clips show how much type structure
the test picks up when codas are present.

The detector is a separate implementation written by a reviewer from the plan's
description (2-20 kHz band-pass, 0.5 ms smoothing, peaks above 15 MAD and 5% of
the maximum, 5 ms apart, 2 ms tolerance). From the other scripts it uses only
the input checks, the WAV reader and the map.

usage: python3 -I typepool.py D OUT_DIR     (writes OUT_DIR/typepool.csv; about 2 min)
"""
import csv
import os
import random
import statistics as st
import sys
from collections import defaultdict

import numpy as np
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import block, inputs, inventory, load_map, read_wav

TOL, K, REL, SEP = 0.002, 15, 0.05, 0.005
BLOCKS = ("44.1k mono", "44.1k stereo", "48k")
POOLS = ("SS", "SD", "OS", "OD")


def load_rows(path):
    """line -> (Date, nClicks, CodaType, click times from 0) for rows with 3-10 clicks."""
    rows = {}
    with open(path, encoding="utf-8-sig") as f:
        r = csv.reader(f)
        h = next(r)
        for i, x in enumerate(r, start=2):
            d = dict(zip(h, x))
            n = int(d["nClicks"])
            ici = [float(d[f"ICI{k}"]) for k in range(1, 10)][:n - 1]
            if 3 <= n <= 10 and all(v > 0 for v in ici):
                rows[i] = (d["Date"], n, d["CodaType"], np.concatenate([[0], np.cumsum(ici)]))
    return rows


def dets(path):
    x, fs = read_wav(path)
    sos = butter(4, [2000, min(20000, 0.45 * fs)], btype="band", fs=fs, output="sos")
    w = max(1, int(round(0.0005 * fs)))
    out = []
    for c in range(x.shape[1]):
        e = np.abs(hilbert(sosfiltfilt(sos, x[:, c])))
        e = np.convolve(e, np.ones(w) / w, "same")
        e = e / (np.median(e) + 1e-12)
        mad = np.median(np.abs(e - 1))
        pk, _ = find_peaks(e, height=max(1 + K * mad, REL * e.max()), distance=max(1, int(SEP * fs)))
        out.append(pk / fs)
    return out


def free(ts, p):
    """Largest share of the pattern's clicks within TOL of a detection, any offset, either channel."""
    best = 0
    for t in ts:
        if len(t) == 0:
            continue
        offs = (t[None, :] - p[:, None]).ravel()
        q = p[None, :] + offs[:, None]
        j = np.clip(np.searchsorted(t, q), 1, len(t) - 1)
        d = np.minimum(np.abs(t[j] - q), np.abs(t[j - 1] - q))
        best = max(best, int((d <= TOL).sum(1).max()))
    return best / len(p)


def summarize(path):
    per = defaultdict(lambda: defaultdict(list))
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            per[(r["block"], r["clip"])][r["pool"]].append(float(r["score"]))
    for blk in BLOCKS:
        clips = [v for (b, _), v in per.items() if b == blk]
        print(f"{blk}: clips {len(clips)}")
        for pool in ("J",) + POOLS:
            fit = [st.mean([s >= 0.8 for s in v[pool]]) for v in clips if v[pool]]
            mean = [st.mean(v[pool]) for v in clips if v[pool]]
            print(f"  {pool}: clips {len(fit):4d}  share fitting (>= 0.8) {st.mean(fit):.3f}  mean fit {st.mean(mean):.3f}")
        both = [v for v in clips if all(v[p] for p in POOLS)]
        for a, b in (("SS", "SD"), ("OS", "OD"), ("SS", "OS")):
            d = [st.mean(v[a]) - st.mean(v[b]) for v in both]
            if len(d) > 1:
                print(f"  {a}-{b} mean fit difference over {len(both)} clips: {st.mean(d):+.4f} "
                      f"(sd {st.pstdev(d):.3f}, se {st.pstdev(d) / len(d) ** .5:.4f})")


def main():
    S07, DCF = inputs(sys.argv[1])
    out = os.path.join(sys.argv[2], "typepool.csv")
    rows, inv, jm = load_rows(DCF), inventory(S07), load_map()
    by_n = defaultdict(list)
    for ln, (_, n, _, _) in rows.items():
        by_n[n].append(ln)
    with open(out, "w", newline="") as f:
        W = csv.writer(f)
        W.writerow(["clip", "block", "line", "pool", "cand", "score"])
        for clip, line in jm.items():
            blk = block(clip, inv)
            if line not in rows or blk not in BLOCKS:
                continue
            dt, n, ty, p = rows[line]
            ts = dets(os.path.join(S07, f"{clip}.wav"))
            rng = random.Random(clip)
            pools = {k: [] for k in POOLS}
            for c in by_n[n]:
                if c == line:
                    continue
                cd, _, ct, _ = rows[c]
                pools[("S" if cd == dt else "O") + ("S" if ct == ty else "D")].append(c)
            W.writerow([clip, blk, line, "J", line, free(ts, p)])
            for k, v in pools.items():
                for c in (rng.sample(v, 20) if len(v) > 20 else v):
                    W.writerow([clip, blk, line, k, c, free(ts, rows[c][3])])
    summarize(out)


if __name__ == "__main__":
    main()
