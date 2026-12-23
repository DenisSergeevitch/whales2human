"""Phase 2 (recovery), exploratory variant added after the frozen recovery outcome:
candidates = all DC rows of the clip's own date (the date assignment is supported
by exact-overlap pairs), null = the same number of rows drawn from years with no
S07 clip (2011, 2012, 2014, 2016). Same scores and uniqueness rule as recover.py.

usage: python3 -I recover_date.py D OUT_DIR   (writes OUT_DIR/recover_date.csv; 3 processes)
"""
import csv
import os
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ORDER, block, clip_detections, inputs, inventory, load_dc, load_map, pattern
from recover import BIN, NULL_YEARS, SCALES, occupancy, scores, unique


def one(job):
    c, path, cand, pats, ns, date_idx, null_idx, joined = job
    fs, dur, ts, hs, live = clip_detections(path)
    nb = int(round(dur / BIN))
    occs = [occupancy(np.sort(t), nb) for t in ts]
    anc, fre = scores(occs, pats, nb)
    out = dict(clip=c, joined=joined, n_date=len(date_idx))
    for name, cnt in (("anc", anc), ("free", fre)):
        for sub, idx in (("date", date_idx), ("null", null_idx)):
            b, bc, sc = unique(cnt, ns, idx)
            out[f"{name}_{sub}_line"] = cand[b] if b >= 0 else ""
            out[f"{name}_{sub}_best"] = bc
            out[f"{name}_{sub}_second"] = sc
    return out


def main():
    S07, DCF = inputs(sys.argv[1])
    OUT = os.path.join(sys.argv[2], "recover_date.csv")
    dc = load_dc(DCF)
    inv = inventory(S07)
    jm = load_map()
    good = [ln for ln in sorted(dc) if dc[ln]["ok"] and dc[ln]["n"] >= 3]
    nullpool = [ln for ln in good if dc[ln]["date"][:4] in NULL_YEARS]
    bydate = {}
    for ln in good:
        bydate.setdefault(dc[ln]["date"], []).append(ln)
    cache, jobs = {}, []
    for c in sorted(jm):
        blk = block(c, inv)
        d = dc[jm[c]]["date"]
        if d not in cache:
            dl = bydate.get(d, [])
            nl = sorted(random.Random(int(d.replace("-", ""))).sample(nullpool, min(len(dl), len(nullpool))))
            cand = sorted(set(dl) | set(nl))
            pats = [(dc[ln]["n"], [np.round(pattern(dc[ln]["ici"]) * s / BIN).astype(int) for s in SCALES]) for ln in cand]
            pos = {ln: i for i, ln in enumerate(cand)}
            cache[d] = (cand, pats, np.array([dc[ln]["n"] for ln in cand]),
                        np.array([pos[ln] for ln in dl]), np.array([pos[ln] for ln in nl]))
        cand, pats, nsa, di, ni = cache[d]
        if len(di) < 2:
            continue
        jobs.append((c, f"{S07}/{c}.wav", cand, pats, nsa, di, ni, jm[c]))
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(one, jobs, chunksize=8))
    for r in res:
        r["block"] = block(r["clip"], inv)
    keys = ["clip", "block", "joined"] + [k for k in res[0] if k not in ("clip", "block", "joined")]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(res)
    with open(OUT, newline="") as f:
        rows = list(csv.DictReader(f))
    print("candidates = DC rows of the clip's own date; null = the same number of impossible-year rows")
    by = defaultdict(list)
    for r in rows:
        by[r["block"]].append(r)
    for b in ORDER:
        rs = by[b]
        for mode in ("anc", "free"):
            hd = [r for r in rs if r[f"{mode}_date_line"]]
            hn = [r for r in rs if r[f"{mode}_null_line"]]
            corr = sum(int(r[f"{mode}_date_line"]) == int(r["joined"]) for r in hd)
            durok = sum(abs(inv[int(r["clip"])][2] / inv[int(r["clip"])][0] - 1 - dc[int(r[f"{mode}_date_line"])]["dur"])
                        <= 0.0006 for r in hd)
            gap = Counter(abs(int(r[f"{mode}_date_line"]) - int(r["joined"])) for r in hd)
            print(f"{b:13s} {mode:4s} clips {len(rs):4d} | confident same-date {len(hd):3d} (= joined {corr}, "
                  f"Duration fits clip {durok}) | null {len(hn):3d} | |row - joined| {sorted(gap.items())[:12]}")
    for r in rows:
        if r["block"] == "48k" and (r["anc_date_line"] or r["free_date_line"]):
            print(f"  48k clip {r['clip']}: joined line {r['joined']}, anchored {r['anc_date_line'] or '-'}, "
                  f"free {r['free_date_line'] or '-'}")


if __name__ == "__main__":
    main()
