"""Per-clip evidence (PLAN.md 'Evidence per clip' and artefact checks 1-5).

usage: python3 -I score.py D OUT_DIR      (writes OUT_DIR/score.csv; 3 processes)
Detector frozen by tune.py: k=15, rel=0.05, sep=5 ms, tol=2 ms, 0.5 ms smoothing.
Output: one row per mapped clip with locators and aggregate scores only.
"""
import csv
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (PAD, block, clip_detections, decoy_pool, inputs, inventory,
                    load_dc, load_map, match_counts, pattern)

TOL, WIN, STEP = 0.002, 0.005, 0.00025
SCALES = (0.99, 1.0, 1.01)
TEST_SCALES = (44100 / 48000, 48000 / 44100, 0.5, 2.0) + tuple(np.round(np.arange(0.97, 1.0301, 0.005), 3))
NDEC, NEIGH = 40, 20


def anchored(dets, pred, anchor=PAD, scales=SCALES):
    offs = np.arange(anchor - WIN, anchor + WIN + STEP / 2, STEP)
    best = 0
    for d in dets:
        for s in scales:
            best = max(best, int(match_counts(d, pred * s, offs, TOL).max()))
    return best


def free(dets, pred, dur, scales=SCALES):
    """Pattern anywhere in the clip: evaluate every 0.25 ms grid offset at which
    at least one predicted click can fall within tol of a detection."""
    best = 0
    sub = np.arange(-TOL, TOL + STEP / 2, STEP)
    for d in dets:
        if len(d) == 0:
            continue
        for s in scales:
            p = pred * s
            if p[-1] >= dur:
                continue
            offs = (d[:, None] - p[None, :]).ravel()
            offs = np.unique(np.round((offs[:, None] + sub[None, :]).ravel() / STEP) * STEP)
            offs = offs[(offs >= 0) & (offs + p[-1] <= dur)]
            if len(offs):
                best = max(best, int(match_counts(d, p, offs, TOL).max()))
    return best


def one(args):
    c, path, row, decoys, neigh = args
    fs, dur, ts, hs, live = clip_detections(path)
    dets = [np.sort(t) for t in ts]
    n = row["n"]
    pj = pattern(row["ici"])
    a = anchored(dets, pj)
    a_ch = [anchored([d], pj) for d in dets]
    fr = free(dets, pj, dur)
    dec_a = [anchored(dets, pattern(r["ici"])) / r["n"] for r in decoys]
    dec_f = [free(dets, pattern(r["ici"]), dur) / r["n"] for r in decoys]
    nb = {k: (anchored(dets, pattern(r["ici"])) / r["n"] if r else None) for k, r in neigh.items()}
    loud = int(np.argmax([h.max() if len(h) else 0 for h in hs]))
    dl = dets[loud]
    inwin = int(((dl >= PAD - 0.007) & (dl <= dur - PAD + 0.007)).sum())
    # echo: repeated constant delay 2-60 ms between detections on loudest channel
    diffs = (dl[None, :] - dl[:, None])[np.triu_indices(len(dl), 1)] if len(dl) > 1 else np.array([])
    diffs = diffs[(diffs >= 0.002) & (diffs <= 0.060)]
    echo = int(np.bincount((diffs / 0.0005).astype(int)).max()) if len(diffs) else 0
    # crop-edge transients (any channel) at 0.5 s and end-0.5 s vs 36 displaced positions
    def has(t):
        return any(len(d) and np.min(np.abs(d - t)) <= 0.005 for d in dets)
    disp = [s * k * 0.025 for k in range(1, 19) for s in (-1, 1)]
    start_hit, end_hit = has(PAD), has(dur - PAD)
    start_disp = np.mean([has(PAD + o) for o in disp if 0 <= PAD + o <= dur])
    end_disp = np.mean([has(dur - PAD + o) for o in disp if 0 <= dur - PAD + o <= dur])
    sc = {}
    for s in TEST_SCALES:
        sc[f"free_s{s:.4f}"] = free(dets, pj, dur, scales=(s,)) / n
        sc[f"anc_s{s:.4f}"] = anchored(dets, pj, anchor=PAD * s, scales=(s,)) / n
    out = dict(clip=c, fs=fs, dur=round(dur, 6), n=n, ndet_max=max(len(d) for d in dets),
               det_per_s=round(max(len(d) for d in dets) / dur, 2),
               live="".join(str(int(v)) for v in live), a=a, f=round(a / n, 4),
               f_ch="|".join(f"{v / n:.3f}" for v in a_ch), f_free=round(fr / n, 4),
               q=round(np.mean([v >= 0.8 for v in dec_a]), 4),
               q_free=round(np.mean([v >= 0.8 for v in dec_f]), 4),
               dec_f_mean=round(float(np.mean(dec_a)), 4),
               rank=round((1 + sum(v < a / n for v in dec_a) + 0.5 * sum(v == a / n for v in dec_a)) / (len(dec_a) + 1), 4),
               inwin=inwin, echo=echo, start_hit=int(start_hit), end_hit=int(end_hit),
               start_disp=round(float(start_disp), 4), end_disp=round(float(end_disp), 4),
               neigh="|".join(f"{k}:{'' if v is None else round(v, 3)}" for k, v in nb.items()))
    out.update({k: round(v, 4) for k, v in sc.items()})
    return out


def main():
    S07, DCF = inputs(sys.argv[1])
    OUT = os.path.join(sys.argv[2], "score.csv")
    dc = load_dc(DCF)
    inv = inventory(S07)
    jm = load_map()
    byn = decoy_pool(dc)
    jobs = []
    for c in sorted(jm):
        row = dc[jm[c]]
        if not row["ok"] or row["n"] < 3:
            continue
        rng = random.Random(c)
        pool = [ln for ln in byn[row["n"]] if dc[ln]["date"] != row["date"]]
        decoys = [dc[ln] for ln in rng.sample(pool, min(NDEC, len(pool)))]
        neigh = {}
        for k in range(-NEIGH, NEIGH + 1):
            if k == 0:
                continue
            r = dc.get(jm[c] + k)
            neigh[k] = r if (r and r["ok"] and r["n"] >= 3) else None
        jobs.append((c, f"{S07}/{c}.wav", row, decoys, neigh))
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(one, jobs, chunksize=8))
    for r in res:
        r["block"] = block(r["clip"], inv)
        r["line"] = jm[r["clip"]]
        r["date"] = dc[jm[r["clip"]]]["date"]
    keys = ["clip", "block", "line", "date"] + [k for k in res[0] if k not in ("clip", "block", "line", "date")]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(res)
    print("scored", len(res))


if __name__ == "__main__":
    main()
