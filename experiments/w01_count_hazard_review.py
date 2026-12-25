"""POST HOC after review: recount safeguards and add year-level uncertainty.

Built only on w01_count_hazard_check.py (separately written reader and
fitter), never on the main scorer. It recomputes:
  * omit-one-date, block omissions, dates won/lost, the 1% rule, verdict;
  * Dominica trigger hit rate (training base rate);
  * a bootstrap over whole years (9,999, seed 20261222) and coda-weighted gains;
  * the post hoc diagnostics: R1 + trigger, trigger-click calibration and ridge 0.1 / 10.
None of these is a confirmatory criterion.

python3 -I experiments/w01_count_hazard_review.py S01.csv S02.csv
"""
import sys
from collections import defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

K = run_path(str(Path(__file__).resolve().with_name("w01_count_hazard_check.py")))


def fold_parts(d, p, split):
    if split == "A":
        return [(d, list(range(len(p))))]
    out = []
    for yr in sorted({c[0][:4] for c in p}):
        out.append(([c for c in p if c[0][:4] != yr], [i for i, c in enumerate(p) if c[0][:4] == yr]))
    return out


def losses(d, p, split, model, lam=1.0):
    L = np.zeros(len(p))
    trig = []
    for tr, idx in fold_parts(d, p, split):
        te = [p[i] for i in idx]
        L[idx] = K["per_coda"](tr, te, model, lam)
        f = K["train"](*K["rows"](tr, model)[:2], lam)
        X, y, who = K["rows"](te, model)
        # The trigger click is the last opportunity of a coda when its gap >= 100 ms.
        q = f(X)
        for ci in set(who):
            last = np.where(who == ci)[0][-1]
            g = te[ci][2]
            j = 9 + int((who == ci).sum()) - 1
            if g[j - 2] >= 0.1:
                trig.append((q[last], y[last]))
    return L, np.array(trig)


def date_diff(p, a, b):
    dd = defaultdict(list)
    for c, x, z in zip(p, a, b):
        dd[c[0]].append(x - z)
    days = sorted(dd)
    return days, np.array([np.mean(dd[k]) for k in days])


def main():
    d = K["read_dominica"](sys.argv[1])
    p = K["read_other"](sys.argv[2], "S02")
    dt = [c for c in d if any(c[2][i] >= 0.1 for i in range(7, len(c[2])))]
    hits = sum(1 for c in dt if len(c[2]) - next(i + 1 for i in range(7, len(c[2])) if c[2][i] >= 0.1) <= 2)
    print(f"Dominica training: {hits}/{len(dt)} triggers end within two clicks")
    gal13 = {c[0] for c in p if c[1] == "GAL" and c[0][:4] == "2013"}
    oga = {c[0] for c in p if c[1] == "JPN_Og" and c[0][:4] in ("2007", "2008")}
    verdict_fail = False
    for split in ("A", "B"):
        L = {m: losses(d, p, split, m) for m in ("R1", "R1T", "R2", "W")}
        days, diff = date_diff(p, L["R2"][0], L["W"][0])
        r2 = np.mean([np.mean([L["R2"][0][i] for i, c in enumerate(p) if c[0] == k]) for k in days])
        gain = diff.mean()
        omit = [np.delete(diff, i).mean() for i in range(len(diff))]
        b1 = diff[[k not in gal13 for k in days]].mean()
        b2 = diff[[k not in oga for k in days]].mean()
        years = sorted({k[:4] for k in days})
        rng = np.random.default_rng(20261222)
        yb = []
        for _ in range(9999):
            pick = rng.choice(years, len(years))
            sel = np.concatenate([diff[[k[:4] == y for k in days]] for y in pick])
            yb.append(sel.mean())
        pooled = float(np.mean(L["R2"][0] - L["W"][0]))
        _, d1 = date_diff(p, L["R1"][0], L["R1T"][0])
        print(f"\nSplit {split}: gain {gain:+.5f} ({100*gain/r2:+.2f}% of R2); omit one date {min(omit):+.5f} to {max(omit):+.5f}; "
              f"won/lost {(diff>1e-12).sum()}/{(diff<-1e-12).sum()}; without GAL 2013 {b1:+.5f}; without Ogasawara 07-08 {b2:+.5f}")
        print(f"  year bootstrap ({len(years)} years) 95%: {np.percentile(yb,2.5):+.5f} to {np.percentile(yb,97.5):+.5f}; "
              f"coda-weighted gain {pooled:+.5f}")
        print(f"  post hoc: R1 - (R1+trigger) {d1.mean():+.5f}")
        for m in ("R1", "R2", "W"):
            t = L[m][1]
            print(f"  post hoc: {len(t)} trigger clicks, hit rate {t[:,1].mean():.4f}, mean {m} probability {t[:,0].mean():.4f}")
        for lam in (0.1, 10.0):
            _, dl = date_diff(p, losses(d, p, split, "R2", lam)[0], losses(d, p, split, "W", lam)[0])
            print(f"  post hoc: ridge {lam} gain {dl.mean():+.5f}")
        verdict_fail |= gain <= 0
    print("\nrecount verdict:", "FAIL" if verdict_fail else "not FAIL")


if __name__ == "__main__":
    main()
