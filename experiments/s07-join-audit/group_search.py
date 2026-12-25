"""Artefact check 3b: search each clip's joined row in the stitched audio of its
exact-overlap group (identical PCM places all members on one time line), and
report where the best free placement falls relative to the 0.5 s crop anchor.

usage: python3 -I group_search.py D OUT_DIR   (reads OUT_DIR/overlaps.csv, writes
       OUT_DIR/group_search.csv; 3 processes)
"""
import csv
import os
import random
import statistics as st
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (ORDER, PAD, block, clip_detections, decoy_pool, inputs, inventory, load_dc,
                    load_map, match_counts, pattern)

TOL, STEP, NDEC = 0.002, 0.00025, 20


def free_best(det, pred, lo, hi):
    """Best count and offset with pattern start in [lo, hi - span]."""
    if len(det) == 0 or pred[-1] >= hi - lo:
        return 0, None
    sub = np.arange(-TOL, TOL + STEP / 2, STEP)
    offs = (det[:, None] - pred[None, :]).ravel()
    offs = np.unique(np.round((offs[:, None] + sub[None, :]).ravel() / STEP) * STEP)
    offs = offs[(offs >= lo) & (offs + pred[-1] <= hi)]
    if len(offs) == 0:
        return 0, None
    cnt = match_counts(det, pred, offs, TOL)
    i = int(cnt.argmax())
    return int(cnt[i]), float(offs[i])


def one(job):
    c, members, row, decoys, S07 = job  # members: list of (clip, start_s)
    dets_ch = defaultdict(list)
    spans = []
    own = None
    for m, st in members:
        fs, dur, ts, hs, live = clip_detections(f"{S07}/{m}.wav")
        spans.append((st, st + dur))
        for ch, t in enumerate(ts):
            dets_ch[ch].append(t + st)
        if m == c:
            own = (st, dur)
    lo, hi = min(s for s, _ in spans), max(e for _, e in spans)
    dets = []
    for ch in dets_ch:
        t = np.sort(np.concatenate(dets_ch[ch]))
        if len(t):
            keep = np.concatenate([[True], np.diff(t) > 0.0005])
            t = t[keep]
        dets.append(t)
    pj = pattern(row["ici"])
    st, dur = own
    best_g, off_g = max((free_best(d, pj, lo, hi) for d in dets), key=lambda v: v[0])
    best_c, off_c = max((free_best(d, pj, st, st + dur) for d in dets), key=lambda v: v[0])
    dg = []
    for r in decoys:
        p = pattern(r["ici"])
        dg.append(max(free_best(d, p, lo, hi)[0] for d in dets) / r["n"])
    return dict(clip=c, group_size=len(members), group_span=round(hi - lo, 3), n=row["n"],
                f_clip_free=round(best_c / row["n"], 3),
                off_clip=("" if off_c is None else round(off_c - st - PAD, 4)),
                f_group_free=round(best_g / row["n"], 3),
                off_group=("" if off_g is None else round(off_g - st - PAD, 4)),
                q_group=round(float(np.mean([v >= 0.8 for v in dg])), 3))


def main():
    S07, DCF = inputs(sys.argv[1])
    OV = os.path.join(sys.argv[2], "overlaps.csv")
    OUT = os.path.join(sys.argv[2], "group_search.csv")
    dc = load_dc(DCF)
    inv = inventory(S07)
    jm = load_map()
    adj = defaultdict(list)
    with open(OV, newline="") as f:
        ovl = list(csv.DictReader(f))
    for p in ovl:
        a, b, fs = int(p["a"]), int(p["b"]), int(p["fs"])
        d = (int(p["a0"]) - int(p["b0"])) / fs  # start_b - start_a
        adj[a].append((b, d))
        adj[b].append((a, -d))
    byn = decoy_pool(dc)
    jobs = []
    for c in sorted(jm):
        row = dc[jm[c]]
        if not row["ok"] or row["n"] < 3:
            continue
        pos = {c: 0.0}
        stack = [c]
        while stack:
            u = stack.pop()
            for v, d in adj[u]:
                if v not in pos:
                    pos[v] = pos[u] + d
                    stack.append(v)
        rng = random.Random(c + 99)
        pool = [ln for ln in byn[row["n"]] if dc[ln]["date"] != row["date"]]
        decoys = [dc[ln] for ln in rng.sample(pool, min(NDEC, len(pool)))]
        jobs.append((c, sorted(pos.items()), row, decoys, S07))
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(one, jobs, chunksize=8))
    for r in res:
        r["block"] = block(r["clip"], inv)
    keys = ["clip", "block"] + [k for k in res[0] if k not in ("clip", "block")]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(res)
    print("joined row searched in the stitched exact-overlap group (free placement)")
    by = defaultdict(list)
    for r in res:
        by[r["block"]].append(r)
    for b in ORDER:
        rs = by[b]
        grp = [r for r in rs if r["group_size"] > 1]
        fc = [r for r in rs if r["f_clip_free"] >= 0.8]
        fg = sum(r["f_group_free"] >= 0.8 for r in rs)
        offs = [r["off_clip"] for r in fc if r["off_clip"] != ""]
        print(f"{b:13s} clips {len(rs)}, in groups {len(grp)} (span median "
              f"{st.median(r['group_span'] for r in grp) if grp else 0:.2f} s, max "
              f"{max((r['group_span'] for r in grp), default=0):.2f} s) | clip f_free>=0.8 {len(fc)} | group {fg} "
              f"(decoys {st.mean(r['q_group'] for r in rs):.3f}) | offsets within 5 ms of the 0.5 s anchor "
              f"{sum(abs(o) <= 0.005 for o in offs)}/{len(offs)}, within 15 ms {sum(abs(o) <= 0.015 for o in offs)}")


if __name__ == "__main__":
    main()
