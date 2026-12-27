"""POST HOC checks, chosen after score.txt was seen (26 December 2026). See README.md.

1. Is the A2 imbalance (O click count, prior match) only an artefact of the coarse p_hat strata?
   Re-run the A2 tests with 10 strata and with 20 strata.
2. Regression check: linear model covariate ~ C + p_hat + p_hat^2 + date dummies; coefficient of C with a
   date-bootstrap 95% interval.
3. Sample needed: eligible cases needed for MDE = E at the observed per-case SE (scaling 1/sqrt(n)).

python3 -I experiments/cause-own-click-mask/posthoc.py --csv PATH --out experiments/cause-own-click-mask/posthoc.txt
"""
import argparse, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S


def ols_c(z, v):
    X = pd.get_dummies(z.dstr, drop_first=True, dtype=float)
    X["C"] = z.C.astype(float)
    X["p"] = z.ph
    X["p2"] = z.ph ** 2
    X["const"] = 1.0
    y = z[v].astype(float).values
    b, *_ = np.linalg.lstsq(X.values, y, rcond=None)
    return b[list(X.columns).index("C")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d = pd.read_csv(a.csv)
    d = d[d.Focal.notna()].copy()
    c, _ = S.build(d)
    out = ["POST HOC (chosen after the score)"]
    for nb in (10, 20):
        cc = c.copy()
        cc["stratum"] = np.minimum((cc.ph * nb).astype(int), nb - 1)
        for v in ["o_n", "prior"]:
            obs, p = S.perm(cc, cc[v].astype(float).values, B=5000)
            out.append(f"{nb} strata: {v} diff={obs:+.4f} perm p={p:.4f}")
    for v in ["o_n", "prior"]:
        b = ols_c(c, v)
        ci, _ = S.date_boot(c, lambda z: ols_c(z, v))
        out.append(f"OLS {v} ~ C + p_hat + p_hat^2 + date: C coef {b:+.4f}  95% date CI {ci[0]:+.4f} to {ci[1]:+.4f}")
    for k in (1, 0):
        z = c[c.prior == k]
        ci, _ = S.date_boot(z, lambda q: q.C.sum() / q.ph.sum())
        out.append(f"prior match={k}: cases {len(z)} C=1 {int(z.C.sum())} sum p_hat {z.ph.sum():.1f} "
                   f"R {z.C.sum() / z.ph.sum():.3f} 95% date CI {ci[0]:.3f} to {ci[1]:.3f}")
    # sample needed
    e = c[(c.prior == 0) & c.ntype.notna()].reset_index(drop=True)
    e["Y"] = (e.ntype == e.otype).astype(int)
    _, se = S.date_boot(e, lambda z: S.mh_rd(z.Y.values, z.C.values, z.stratum.values))
    ee = e[e.decoy.notna()]
    E = ee.Y.mean() - ee.decoy.mean()
    need = len(e) * (2.8 * se / E) ** 2
    out.append(f"eligible cases {len(e)}, SE {se:.4f}, E {E:.4f}: cases needed for MDE = E about {need:.0f} "
               f"({need / len(e):.0f} times this sample)")
    txt = "\n".join(out) + "\n"
    open(a.out, "w").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
