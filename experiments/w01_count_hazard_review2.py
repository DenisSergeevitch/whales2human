"""POST HOC after a second independent review: where the split-A loss sits,
and how much rewriting the rival changes its score.

Built only on w01_count_hazard_check.py (separately written reader and
fitter), never on the main scorer. For splits A and B it reports:
  * the R2 - W gain split into the W01 trigger clicks and all other
    opportunities (losses summed within coda, codas averaged within date,
    dates equal), and the bits each model loses on trigger hits and misses;
  * R2 written as R1 plus log(elapsed through click j / elapsed through
    click j - 1), called R2r. R2 already holds both elapsed times, so
    without a penalty R2r is the same model as R2; with ridge it is not.
    Wr is R2r plus the 100 ms indicator;
  * how far R2's gap term, log(1 + gap / earlier elapsed time), separates
    trigger clicks from other opportunities (S01 and S02 pooled);
  * with an optional S28V workbook, its W01-eligible codas by length and
    the triggers among them (only a 12-click coda triggered at click nine
    could miss there).
None of these is a confirmatory criterion. The verdict stays as the
frozen plan's rule gives it.

python3 -I experiments/w01_count_hazard_review2.py S01.csv S02.csv [rsos211737_si_002.xlsx]
"""
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

K = run_path(str(Path(__file__).resolve().with_name("w01_count_hazard_check.py")))
E_BEFORE = 6  # column of log elapsed time through click j - 1 in the checker's rows
S28V_SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def design(codas, model):
    if model in ("R2r", "Wr"):
        x1, y, who = K["rows"](codas, "R1T" if model == "Wr" else "R1")
        x2 = K["rows"](codas, "R2")[0]
        return np.column_stack([x1, x2[:, -1] - x2[:, E_BEFORE]]), y, who
    return K["rows"](codas, model)


def folds(d, p, split):
    if split == "A":
        return [(d, list(range(len(p))))]
    return [([c for c in p if c[0][:4] != yr], [i for i, c in enumerate(p) if c[0][:4] == yr])
            for yr in sorted({c[0][:4] for c in p})]


def row_losses(d, p, split, model, lam=1.0):
    """Row log losses (bits), outcomes, global coda index and trigger flag."""
    out = [[], [], [], []]
    for tr, idx in folds(d, p, split):
        te = [p[i] for i in idx]
        f = K["train"](*design(tr, model)[:2], lam)
        x, y, who = design(te, model)
        q = np.clip(f(x), 1e-12, 1 - 1e-12)
        out[0].append(-(y * np.log2(q) + (1 - y) * np.log2(1 - q)))
        out[1].append(y)
        out[2].append(np.asarray(idx)[who])
        out[3].append(K["rows"](te, "W")[0][:, -1] == 1)
    return [np.concatenate(a) for a in out]


def date_mean(p, values, who):
    per = np.bincount(who, values, minlength=len(p))
    d = defaultdict(list)
    for c, v in zip(p, per):
        d[c[0]].append(v)
    return float(np.mean([np.mean(d[k]) for k in sorted(d)]))


def s28v_lengths(path):
    """W01-eligible S28V codas by click count, and (clicks, trigger click) pairs."""
    import pandas as pd  # only needed for the optional workbook
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != S28V_SHA:
        sys.exit("S28V checksum mismatch")
    elig, trig, miss = Counter(), Counter(), 0
    for _, r in pd.read_excel(path, sheet_name="FULL").iterrows():
        n = int(r["NumClicks"])
        if n < 9:
            continue
        g = [float(r[f"ICI{i}"]) for i in range(1, n)]
        if min(g) <= 0 or K["pace_of"](g) is None:
            continue
        elig[n] += 1
        k = next((i + 2 for i in range(7, len(g)) if g[i] >= 0.1), None)  # click ending the first long gap
        if k is not None:
            trig[(n, k)] += 1
            miss += n - k > 2
    print(f"\nS28V eligible codas by clicks {dict(sorted(elig.items()))}; "
          f"triggers (clicks, trigger click) {dict(sorted(trig.items()))}; misses {miss}")


def main():
    d = K["read_dominica"](sys.argv[1])
    p = K["read_other"](sys.argv[2], "S02")
    for split in ("A", "B"):
        L = {m: row_losses(d, p, split, m) for m in ("R2", "W", "R2r", "Wr")}
        l2, y, who, trig = L["R2"]
        lw = L["W"][0]
        assert (L["W"][2] == who).all() and (L["W"][1] == y).all()
        mean = {m: date_mean(p, L[m][0], L[m][2]) for m in L}
        print(f"\nSplit {split}: R2 {mean['R2']:.5f}, W {mean['W']:.5f}, gain R2-W {mean['R2'] - mean['W']:+.5f}")
        for label, mask in (("trigger clicks", trig), ("other opportunities", ~trig)):
            print(f"  {label}: {int(mask.sum())} rows, share of gain {date_mean(p, (l2 - lw) * mask, who):+.5f}")
        for label, mask in (("misses", trig & (y == 0)), ("hits", trig & (y == 1))):
            print(f"  trigger {label}: {int(mask.sum())}, bits lost W {lw[mask].sum():.2f}, R2 {l2[mask].sum():.2f}, "
                  f"share of gain {date_mean(p, (l2 - lw) * mask, who):+.5f}")
        print(f"  rewritten rival R2r {mean['R2r']:.5f} (R2r-R2 {mean['R2r'] - mean['R2']:+.5f}); "
              f"Wr {mean['Wr']:.5f}; gain R2r-W {mean['R2r'] - mean['W']:+.5f}, gain R2r-Wr {mean['R2r'] - mean['Wr']:+.5f}")
        for lam in (1e-6, 0.1, 10.0):
            a = date_mean(p, *row_losses(d, p, split, "R2", lam)[0:3:2])
            b = date_mean(p, *row_losses(d, p, split, "R2r", lam)[0:3:2])
            print(f"  ridge {lam:g}: R2 {a:.5f}, R2r {b:.5f}")
    x, _, _ = K["rows"](d + p, "R2")
    ratio = x[:, -1] - x[:, E_BEFORE]
    trig = K["rows"](d + p, "W")[0][:, -1] == 1
    top = ratio[~trig].max()
    print(f"\nGap term log(1 + gap / elapsed): largest on other opportunities {top:.4f}, "
          f"smallest on trigger clicks {ratio[trig].min():.4f}; "
          f"{(ratio[trig] > top).sum()}/{int(trig.sum())} trigger clicks lie above every other opportunity")
    if len(sys.argv) > 3:
        s28v_lengths(sys.argv[3])


if __name__ == "__main__":
    main()
