"""Block summary under the frozen decision rule (PLAN.md).

usage: python3 -I summarize.py OUT_DIR > OUT_DIR/summary.txt   (reads score.csv, writes classes.csv)
"""
import csv
import os
import random
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ORDER, wilson

OUT = sys.argv[1]
with open(os.path.join(OUT, "score.csv"), newline="") as f:
    rows = list(csv.DictReader(f))
for r in rows:
    for k in ("f", "f_free", "q", "q_free", "rank", "dec_f_mean", "det_per_s"):
        r[k] = float(r[k])
    for k in ("n", "ndet_max", "inwin", "echo", "start_hit", "end_hit", "clip"):
        r[k] = int(r[k])
    r["readable"] = r["ndet_max"] >= 3
    r["informative"] = r["q"] <= 0.25
    if not (r["readable"] and r["informative"]):
        r["cls"] = "unreadable"
    elif r["f"] >= 0.8:
        r["cls"] = "supported"
    elif r["f"] < 0.5 and r["f_free"] < 0.8:
        r["cls"] = "contradicted"
    else:
        r["cls"] = "unclear"
    r["nb"] = {int(k): (float(v) if v else None) for k, v in (x.split(":") for x in r["neigh"].split("|"))}

by = defaultdict(list)
for r in rows:
    by[r["block"]].append(r)


def boot(rs, stat, B=2000, seed=11):
    dates = sorted({r["date"] for r in rs})
    g = defaultdict(list)
    for r in rs:
        g[r["date"]].append(r)
    rng = random.Random(seed)
    vals = []
    for _ in range(B):
        s = [r for d in (rng.choice(dates) for _ in dates) for r in g[d]]
        v = stat(s)
        if v == v:
            vals.append(v)
    return (np.percentile(vals, 2.5), np.percentile(vals, 97.5)) if vals else (float("nan"),) * 2


def rate(rs, cls):
    inf = [r for r in rs if r["cls"] != "unreadable"]
    return sum(r["cls"] == cls for r in inf) / len(inf) if inf else float("nan")


print("== Frozen rule per block (rows with nClicks >= 3)")
pc = [r for b in ("44.1k mono", "120k") for r in by[b]]
pc_rate = rate(pc, "supported")
print(f"positive-control support rate (44.1k mono + 120k pooled): {pc_rate:.3f}; half = {pc_rate / 2:.3f}")
for b in ORDER:
    rs = by[b]
    inf = [r for r in rs if r["cls"] != "unreadable"]
    cnt = {c: sum(r["cls"] == c for r in rs) for c in ("supported", "contradicted", "unclear", "unreadable")}
    k = cnt["supported"]
    lo, hi = wilson(k, len(inf))
    blo, bhi = boot(rs, lambda s: rate(s, "supported"))
    chance = np.mean([r["q"] for r in inf]) if inf else float("nan")
    kc = cnt["contradicted"]
    clo, chi = wilson(kc, len(inf))
    cblo, cbhi = boot(rs, lambda s: rate(s, "contradicted"))
    if blo >= 0.5 * pc_rate:
        verdict = "join supported"
    elif bhi < 0.5 * pc_rate and kc > k:
        verdict = "join contradicted"
    else:
        verdict = "unresolved"
    print(f"{b:13s} clips {len(rs):4d} dates {len({r['date'] for r in rs}):2d} | supported {k}, contradicted {kc}, "
          f"unclear {cnt['unclear']}, unreadable {cnt['unreadable']} | support {k}/{len(inf)} = {k / max(len(inf), 1):.3f} "
          f"Wilson [{lo:.3f}, {hi:.3f}] date-boot [{blo:.3f}, {bhi:.3f}] chance {chance:.3f} | "
          f"contradicted {kc / max(len(inf), 1):.3f} Wilson [{clo:.3f}, {chi:.3f}] boot [{cblo:.3f}, {cbhi:.3f}] -> {verdict}")

print("\n== Per-clip score distributions")
for b in ORDER:
    rs = by[b]
    f = np.array([r["f"] for r in rs])
    ff = np.array([r["f_free"] for r in rs])
    q = np.array([r["q"] for r in rs])
    rk = np.array([r["rank"] for r in rs])
    print(f"{b:13s} f>=0.8 {np.mean(f >= .8):.3f}  f_free>=0.8 {np.mean(ff >= .8):.3f} (decoys q_free {np.mean([r['q_free'] for r in rs]):.3f})"
          f"  mean f {f.mean():.3f}  decoy mean f {np.mean([r['dec_f_mean'] for r in rs]):.3f}  q mean {q.mean():.3f}  rank>=0.9 {np.mean(rk >= .9):.3f}  readable {np.mean([r['readable'] for r in rs]):.3f}")

print("\n== Readability: detections per second, click count in the coda window")
for b in ORDER:
    rs = by[b]
    d = np.array([r["det_per_s"] for r in rs])
    diff = np.array([r["inwin"] - r["n"] for r in rs])
    print(f"{b:13s} det/s median {np.median(d):.1f} IQR [{np.percentile(d, 25):.1f}, {np.percentile(d, 75):.1f}]  "
          f"window count == n {np.mean(diff == 0):.3f}, within 1 {np.mean(np.abs(diff) <= 1):.3f}, more {np.mean(diff > 1):.3f}, fewer {np.mean(diff < -1):.3f}")

print("\n== Artefact 1: echoes / several whales")
for b in ORDER:
    rs = by[b]
    ech = [r for r in rs if r["echo"] >= 3]
    clean = [r for r in rs if r["inwin"] <= r["n"] + 2 and r["readable"]]
    print(f"{b:13s} repeated-delay copies (>=3 pairs at one 0.5 ms delay bin, 2-60 ms) {len(ech) / len(rs):.3f}; "
          f"clean window (<= n+2 dets) {len(clean)}: f>=0.8 {np.mean([r['f'] >= .8 for r in clean]) if clean else float('nan'):.3f}, "
          f"decoy q {np.mean([r['q'] for r in clean]) if clean else float('nan'):.3f}")

print("\n== Artefact 2: channels")
for b in ORDER:
    rs = by[b]
    chf = [[float(v) for v in r["f_ch"].split("|")] for r in rs]
    if len(chf[0]) < 2:
        print(f"{b:13s} mono")
        continue
    c1 = np.mean([v[0] >= .8 for v in chf])
    c2 = np.mean([v[1] >= .8 for v in chf])
    dead = [r for r in rs if r["live"] != "11"]
    print(f"{b:13s} ch1 f>=0.8 {c1:.3f}  ch2 {c2:.3f}  either {np.mean([max(v) >= .8 for v in chf]):.3f}  "
          f"one channel >=30 dB down: {len(dead)} (f>=0.8 there {np.mean([r['f'] >= .8 for r in dead]) if dead else float('nan'):.3f})")

print("\n== Artefact 3: crop edges (transient within 5 ms of 0.5 s / end-0.5 s vs 36 displaced positions)")
for b in ORDER:
    rs = by[b]
    print(f"{b:13s} start {np.mean([r['start_hit'] for r in rs]):.3f} vs displaced {np.mean([float(r['start_disp']) for r in rs]):.3f} | "
          f"end {np.mean([r['end_hit'] for r in rs]):.3f} vs displaced {np.mean([float(r['end_disp']) for r in rs]):.3f} | "
          f"both {np.mean([r['start_hit'] and r['end_hit'] for r in rs]):.3f}")

print("\n== Artefact 4: time scale (joined row; support f>=0.8 anchored at 0.5*s / free anywhere)")
scl = [k[5:] for k in rows[0] if k.startswith("anc_s")]
for b in ORDER:
    rs = by[b]
    parts = []
    for s in scl:
        a = np.mean([float(r["anc_s" + s]) >= .8 for r in rs])
        fr = np.mean([float(r["free_s" + s]) >= .8 for r in rs])
        parts.append(f"{s}:{a:.2f}/{fr:.2f}")
    print(f"{b:13s} " + "  ".join(parts))

print("\n== Artefact 5: ordering, anchored support f>=0.8 of row line+k (k=0 is the join)")
ks = list(range(-20, 21))
for b in ORDER:
    rs = by[b]
    vals = []
    for k in ks:
        if k == 0:
            v = [r["f"] for r in rs]
        else:
            v = [r["nb"].get(k) for r in rs if r["nb"].get(k) is not None]
        vals.append(np.mean([x >= .8 for x in v]) if v else float("nan"))
    best = ks[int(np.nanargmax(vals))]
    print(f"{b:13s} k=0 {vals[20]:.3f}; best k {best} ({np.nanmax(vals):.3f}); k=-3..3: "
          + " ".join(f"{vals[20 + k]:.2f}" for k in range(-3, 4)) + f"; median over k!=0 {np.nanmedian(vals[:20] + vals[21:]):.3f}")

# per date-run for the 48k / 44.1k stereo blocks
print("\n== Support by date (48k, 44.1k stereo, 96k)")
for b in ("48k", "44.1k stereo", "96k"):
    g = defaultdict(list)
    for r in by[b]:
        g[r["date"]].append(r)
    for d in sorted(g):
        rs = g[d]
        inf = [r for r in rs if r["cls"] != "unreadable"]
        print(f"  {b:12s} {d} clips {len(rs):3d} [{min(r['clip'] for r in rs)}-{max(r['clip'] for r in rs)}] "
              f"supported {sum(r['cls'] == 'supported' for r in rs)} contradicted {sum(r['cls'] == 'contradicted' for r in rs)} "
              f"unreadable {sum(r['cls'] == 'unreadable' for r in rs)} | f_free>=.8 {np.mean([r['f_free'] >= .8 for r in rs]):.2f} q_free {np.mean([r['q_free'] for r in rs]):.2f}")

with open(os.path.join(OUT, "classes.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["clip", "block", "line", "date", "cls", "f", "f_free", "q", "q_free"])
    for r in rows:
        w.writerow([r["clip"], r["block"], r["line"], r["date"], r["cls"], r["f"], r["f_free"], r["q"], r["q_free"]])
