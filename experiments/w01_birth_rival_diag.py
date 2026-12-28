"""Post hoc diagnostics for w01_birth_rival.py (run after the frozen FAIL; not part of the verdict).

python3 -I experiments/w01_birth_rival_diag.py --dominica S01.csv --pacific S02.csv --birth S05.csv
"""
import argparse
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
S = run_path(str(HERE / "w01_birth_rival.py"))
opportunities = S["opportunities"]


def split(train, test, label):
    out = {}
    for m in ("R2", "W", "C"):
        _, p, y, _ = S["coda_losses"](train, test, m)
        out[m] = (p, y)
    trig = np.array([f["trig"] for c in test for _, f, _ in opportunities(c)]) > 0
    y = out["R2"][1]
    owner = np.array([i for i, c in enumerate(test) for _ in opportunities(c)])
    print(f"\n== {label}: {len(test)} codas, {len(y)} opportunities, {trig.sum()} trigger clicks, "
          f"{int((trig & (y == 0)).sum())} trigger misses")
    for m, (p, _) in out.items():
        bits = -(y * np.log2(p) + (1 - y) * np.log2(1 - p))
        acc = ((p >= 0.5) == (y == 1))
        print(f"  {m}: total bits {bits.sum():.2f} (trigger clicks {bits[trig].sum():.2f}, "
              f"misses {bits[trig & (y == 0)].sum():.2f}, hits {bits[trig & (y == 1)].sum():.2f}, "
              f"other {bits[~trig].sum():.2f}); accuracy at p>=0.5 {acc.mean():.4f} "
              f"(trigger {acc[trig].mean():.4f}, other {acc[~trig].mean():.4f})")
    pr, pw = out["R2"][0], out["W"][0]
    br = -(y * np.log2(pr) + (1 - y) * np.log2(1 - pr))
    bw = -(y * np.log2(pw) + (1 - y) * np.log2(1 - pw))
    n = len(test)
    print(f"  per coda: trigger-click part of gain {(br[trig]-bw[trig]).sum()/n:+.5f}, "
          f"other clicks {(br[~trig]-bw[~trig]).sum()/n:+.5f} (coda-weighted)")
    miss_rows = sorted({test[i]["row"] for i in owner[trig & (y == 0)]})
    print(f"  trigger misses at S05 CSV rows {miss_rows}")
    return br, bw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--birth", type=Path, required=True)
    a = ap.parse_args()
    dom = S["H"]["load"]("dominica", a.dominica)
    pac = S["H"]["load"]("pacific", a.pacific)
    for c in dom + pac:
        c["group"] = c["day"]
    birth, _, _ = S["load_birth"](a.birth)
    split(dom + pac, birth, "Primary S01+S02 -> S05 (90 codas)")
    # All 96 eligible rows, withheld shared rows put back.
    S["WITHHELD"].clear()
    full, _, _ = S["load_birth"](a.birth)
    keys, gr, gw, r, w = S["gain_of"](dom + pac, full)
    print(f"\n== Without withholding shared rows: {len(full)} codas, recordings-equal gain "
          f"{(gr-gw).mean():+.5f}, coda-weighted {(r-w).mean():+.5f}")


if __name__ == "__main__":
    main()
