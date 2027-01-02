"""Post hoc, after the independent review (second review). Does not change the
frozen verdict. Builds the gains on the separately written checker
(w01_birth_rival_check.py) and compares the main scorer's design() and fit()
with T-1177's (w01_count_hazard.py).

1. Which two recordings are smallest, and what leaving them out gives, against
   the omit-two pair chosen by outcome and cuts by recording size; the width of
   the planned interval against the 1% threshold.
2. Coda-weighted gains under the planned ridge and form sensitivities (the
   plan weights recordings equally there; these combinations were not planned).
3. Coda lengths and training dates (how many dates have eligible codas).
4. Whether the scorer's redefined design() and fit() equal T-1177's.

python3 -I experiments/w01_birth_rival_review2.py --dominica S01.csv --pacific S02.csv --birth S05.csv
"""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
K = run_path(str(HERE / "w01_birth_rival_check.py"))


def gains(tr, te, **kw):
    r = K["train_predict"](tr, te, "R2", **kw)
    w = K["train_predict"](tr, te, "W", **kw)
    keys, gr = K["grouped"](te, r)
    _, gw = K["grouped"](te, w)
    return keys, gr - gw, r - w


def trigger_click(g):
    """First click j >= 9 whose gap is >= 100 ms, or None."""
    for j in range(9, len(g) + 2):
        if g[j - 2] >= 0.1:
            return j
    return None


def part1(tr, te):
    keys, d, _ = gains(tr, te)
    n = {k: sum(1 for c in te if c[0] == k) for k in keys}
    print("1. Recordings, codas and recording gain R2-W (checker fit)")
    for k, x in zip(keys, d):
        print(f"   {k} {n[k]:3d} {x:+.5f}")
    print(f"   all 12 recordings: {d.mean():+.5f}")
    r = K["train_predict"](tr, te, "R2")
    _, gr = K["grouped"](te, r)
    rng = np.random.default_rng(20261223)  # the plan's seed and draws, as in the checker
    b = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(9999)])
    lo, hi = np.percentile(b, [2.5, 97.5])
    print(f"   95% recording bootstrap {lo:+.5f} to {hi:+.5f}, half-width {(hi - lo) / 2:.5f}; "
          f"1% of R2's loss (condition 3) {0.01 * gr.mean():.5f}")
    by_size = sorted(keys, key=lambda k: (n[k], k))
    small = by_size[:2]
    print(f"   two smallest by codas: {small[0]} ({n[small[0]]}) and {small[1]} ({n[small[1]]}); "
          f"next {by_size[2]} ({n[by_size[2]]}) and {by_size[3]} ({n[by_size[3]]})")
    keep = [k not in small for k in keys]
    print(f"   omit the two smallest: {d[keep].mean():+.5f}")
    worst = [keys[i] for i in np.argsort(d)[:2]]
    keep = [k not in worst for k in keys]
    print(f"   omit the two with the lowest recording gain ({', '.join(sorted(worst))}): {d[keep].mean():+.5f}")
    pairs = [(np.delete(d, [i, j]).mean(), keys[i], keys[j]) for i, j in combinations(range(len(d)), 2)]
    pos = sorted([p for p in pairs if p[0] > 0], reverse=True)
    print(f"   omit-two pairs with a positive gain: {len(pos)} of {len(pairs)}")
    for g, a, b in pos:
        print(f"     without {a} ({n[a]}) and {b} ({n[b]}): {g:+.5f}")
    for m in (3, 4, 5):
        keep = np.array([n[k] >= m for k in keys])
        print(f"   recordings with >= {m} codas ({keep.sum()}, {sum(n[k] for k in np.array(keys)[keep])} codas): "
              f"{d[keep].mean():+.5f}")


def part2(tr, te):
    print("2. Recording-equal and coda-weighted gain by planned sensitivity (combinations post hoc)")
    for label, kw in (("primary (ridge 1)", {}), ("ridge 0.1", dict(ridge=0.1)),
                      ("ridge 10", dict(ridge=10.0)), ("log-ratio form", dict(form="ratio"))):
        _, d, cw = gains(tr, te, **kw)
        print(f"   {label}: recordings equal {d.mean():+.5f}, coda-weighted {cw.mean():+.5f}")


def part3(dom, te):
    print("3. Coda lengths and training dates")
    print(f"   S01 development codas by date: {sorted(Counter(c[0] for c in dom).items())}")
    print(f"   dates with eligible codas: {len({c[0] for c in dom})} of {len(set(K['DEV'].values()))} development dates")
    lens = [len(g) + 1 for _, g, _ in te]
    print(f"   S05 scored codas: {len(te)}; with >= 12 clicks {sum(x >= 12 for x in lens)}, "
          f">= 13 clicks {sum(x >= 13 for x in lens)}")
    trig = [(len(g) + 1, trigger_click(g)) for _, g, _ in te]
    fc = [(n, j) for n, j in trig if j is not None]
    print(f"   W01 forecasts {len(fc)}, within two {sum(n - j <= 2 for n, j in fc)}; "
          f"in codas >= 12 clicks {sum(n >= 12 for n, _ in fc)}, >= 13 clicks {sum(n >= 13 for n, _ in fc)}")


def part4(dom_path, pac_path, birth_path):
    print("4. The scorer's design() and fit() against T-1177's")
    S = run_path(str(HERE / "w01_birth_rival.py"))
    H = S["H"]
    dom = H["load"]("dominica", dom_path)
    pac = H["load"]("pacific", pac_path)
    birth, _, _ = S["load_birth"](birth_path)
    train = dom + pac
    assert H["RIDGE"] == 1.0
    for m in ("R2", "W", "C"):
        diff = 0.0
        for c in train + birth:
            for _, f, _ in H["opportunities"](c):
                diff = max(diff, float(np.max(np.abs(np.array(S["design"](f, m, "frozen"))
                                                     - np.array(H["design"](f, m))))))
        Xs, ys, _ = S["matrix"](train, m, "frozen")
        Xh, yh, _ = H["matrix"](train, m)
        ps, ph = S["fit"](Xs, ys, 1.0), H["fit"](Xh, yh)
        dw = float(np.max(np.abs(ps[2] - ph[2])))
        Xt, yt, _ = S["matrix"](birth, m, "frozen")
        ls = S["coda_losses"](train, birth, m)[0]
        Zt = np.hstack([np.ones((len(Xt), 1)), (Xt - ph[0]) / ph[1]])
        p = np.clip(1 / (1 + np.exp(-Zt @ ph[2])), 1e-12, 1 - 1e-12)
        ll = -(yt * np.log2(p) + (1 - yt) * np.log2(1 - p))
        own = np.array([i for i, c in enumerate(birth) for _ in H["opportunities"](c)])
        lh = np.zeros(len(birth)); np.add.at(lh, own, ll)
        print(f"   {m}: max feature difference {diff:.1e}; max coefficient difference {dw:.1e}; "
              f"max held-out coda loss difference {float(np.max(np.abs(ls - lh))):.1e} bits")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    ap.add_argument("--pacific", type=Path, required=True)
    ap.add_argument("--birth", type=Path, required=True)
    a = ap.parse_args()
    dom, pac = K["dominica"](a.dominica), K["pacific"](a.pacific)
    te, elig, _ = K["birth"](a.birth)
    print(f"Training codas {len(dom) + len(pac)} (S01 dev {len(dom)}, S02 {len(pac)}); "
          f"S05 eligible {elig}, scored {len(te)}")
    part1(dom + pac, te)
    part2(dom + pac, te)
    part3(dom, te)
    part4(a.dominica, a.pacific, a.birth)


if __name__ == "__main__":
    main()
