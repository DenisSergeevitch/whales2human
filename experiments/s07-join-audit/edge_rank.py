"""Artefact check 3c (exploratory, threshold-free crop-edge test, added after the
frozen outcome): is the envelope at the inferred crop edges (0.5 s and end - 0.5 s,
maximum within +-5 ms) higher than at 36 displaced positions (+-25..450 ms)?
It uses no table row, so a faint coda hidden by a loud click elsewhere still ranks
high. Clips are labelled by block if the map gives them a row with >= 3 clicks
(the scored set), otherwise "unjoined <rate> Hz x<channels>".

usage: python3 -I edge_rank.py D OUT_DIR      (writes OUT_DIR/edge_rank.csv; 3 processes)
"""
import csv
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ORDER, PAD, block, envelopes, inputs, inventory, load_dc, load_map, read_wav, wilson


def one(path):
    c = int(os.path.basename(path)[:-4])
    x, fs = read_wav(path)
    e = envelopes(x, fs, 0.5).max(axis=1)
    dur = len(e) / fs
    w = int(0.005 * fs)

    def v(t):
        i = int(round(t * fs))
        lo, hi = max(0, i - w), min(len(e), i + w + 1)
        return float(e[lo:hi].max()) if hi > lo else np.nan

    disp = [s * k * 0.025 for k in range(1, 19) for s in (-1, 1)]
    out = dict(clip=c, fs=fs, ch=x.shape[1])
    for name, t0 in (("start", PAD), ("end", dur - PAD)):
        ev = v(t0)
        dv = [v(t0 + o) for o in disp if 0.0 <= t0 + o <= dur]
        dv = [u for u in dv if u == u]
        out[name + "_rank"] = round((sum(u < ev for u in dv) + 0.5 * sum(u == ev for u in dv)) / len(dv), 4)
        with np.errstate(divide="ignore"):  # a silent edge window gives -inf
            out[name + "_db"] = round(10 * np.log10(ev), 2)
    return out


def main():
    S07, DCF = inputs(sys.argv[1])
    out_csv = os.path.join(sys.argv[2], "edge_rank.csv")
    with ProcessPoolExecutor(max_workers=3) as ex:
        res = list(ex.map(one, [os.path.join(S07, f"{c}.wav") for c in range(1, 1502)], chunksize=16))
    with open(out_csv, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(res[0]))
        wr.writeheader()
        wr.writerows(res)
    dc, inv, jm = load_dc(DCF), inventory(S07), load_map()
    by = defaultdict(list)
    for r in res:
        c = r["clip"]
        row = dc[jm[c]] if c in jm else None
        lab = block(c, inv) if row and row["ok"] and row["n"] >= 3 else f"unjoined {r['fs']} Hz x{r['ch']}"
        by[lab].append(r)
    print("crop-edge rank: share of clips whose edge beats >= 90% of displaced positions (chance 0.10 / 0.10 / 0.01)")
    for b in ORDER + sorted(k for k in by if k not in ORDER):
        rs = by[b]
        s = [r["start_rank"] for r in rs]
        e = [r["end_rank"] for r in rs]
        k = sum(v >= 0.9 for v in s)
        lo, hi = wilson(k, len(s))
        print(f"{b:22s} clips {len(rs):4d} | start {k:4d} = {k / len(s):.3f} [{lo:.3f}, {hi:.3f}] | "
              f"end {sum(v >= 0.9 for v in e) / len(e):.3f} | both {sum(a >= 0.9 and z >= 0.9 for a, z in zip(s, e)) / len(s):.3f}")


if __name__ == "__main__":
    main()
