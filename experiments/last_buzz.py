"""T-NEW last buzz: does a feeding buzz's own sound say it is the caller's last of the dive?

Usage:
  python3 -I experiments/last_buzz.py DIR dev    # DSWP 2014-18 only, leave-one-whale-out
  python3 -I experiments/last_buzz.py DIR test   # frozen model fitted on DSWP, scored on CETI 2024

DIR holds buzz_events.csv (DSWP) and buzz_features.csv (CETI 2024) from
Zaffina et al. release 8ae26d8 (data/dswp/ and data/ceti2024/).
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

SHA = {
    "buzz_events.csv": "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a",
    "buzz_features.csv": "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27",
}
BASE = ["log_order", "depth", "depth_rel", "pre_vz", "dir_before"]
SOUND = ["log_dur", "rate"]
LAMBDA = 0.01
SEED = 20261222
NBOOT = 10000


def load(path):
    p = Path(path)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != SHA[p.name]:
        raise SystemExit(f"checksum mismatch for {p.name}: {h}")
    return pd.read_csv(p)


def prepare(df, unit, depth, pre_vz, rate):
    """Common columns. Outcome: no later buzz listed in the same dive."""
    x = pd.DataFrame({
        "unit": df[unit].astype(str),
        "dive": df["dive_id"].astype(str),
        "order": df["buzz_order_in_dive"].astype(int),
        "depth": df[depth].astype(float),
        "pre_vz": df[pre_vz].astype(float),
        "dir_before": df["vertical_direction_before"].astype(float),
        "dur": df["buzz_duration_s"].astype(float),
        "rate": df[rate].astype(float),
    })
    x["key"] = x["unit"] + "|" + x["dive"]
    x = x.sort_values(["key", "order"]).reset_index(drop=True)
    x["last"] = (x["order"] == x.groupby("key")["order"].transform("max")).astype(int)
    # depth relative to the deepest earlier buzz of the same dive (known at buzz end)
    prev_max = x.groupby("key")["depth"].transform(lambda s: s.cummax().shift(1))
    x["depth_rel"] = (x["depth"] - prev_max).fillna(0.0)
    x["log_order"] = np.log(x["order"])
    x["log_dur"] = np.log(x["dur"])
    return x


def complete(x, cols):
    return x.dropna(subset=cols + ["last"]).copy()


def weights(x):
    """Each unit equal, then each event in it equal."""
    n_unit = x["unit"].nunique()
    return 1.0 / (n_unit * x.groupby("unit")["unit"].transform("size").to_numpy())


def fit(x, cols):
    X = x[cols].to_numpy(float)
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    Z = np.column_stack([np.ones(len(Z)), Z])
    y = x["last"].to_numpy(float)
    w = weights(x)

    def obj(b):
        eta = Z @ b
        ll = np.logaddexp(0, eta) - y * eta
        return (w * ll).sum() + LAMBDA * (b[1:] ** 2).sum()

    def grad(b):
        p = 1 / (1 + np.exp(-(Z @ b)))
        g = Z.T @ (w * (p - y))
        g[1:] += 2 * LAMBDA * b[1:]
        return g

    b = minimize(obj, np.zeros(Z.shape[1]), jac=grad, method="BFGS").x
    return mu, sd, b


def predict(model, x, cols):
    mu, sd, b = model
    Z = (x[cols].to_numpy(float) - mu) / sd
    eta = b[0] + Z @ b[1:]
    return np.clip(1 / (1 + np.exp(-eta)), 1e-6, 1 - 1e-6)


def logloss(y, p):
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def per_unit(x, pb, pf):
    y = x["last"].to_numpy(float)
    t = pd.DataFrame({"unit": x["unit"].to_numpy(), "lb": logloss(y, pb), "lf": logloss(y, pf),
                      "bb": (pb - y) ** 2, "bf": (pf - y) ** 2, "y": y})
    u = t.groupby("unit").agg(n=("y", "size"), last=("y", "sum"), lb=("lb", "mean"), lf=("lf", "mean"),
                              bb=("bb", "mean"), bf=("bf", "mean"))
    u["gain"] = u["lb"] - u["lf"]
    return u


def report(u, label):
    gain = u["gain"].mean()
    rng = np.random.default_rng(SEED)
    g = u["gain"].to_numpy()
    boot = np.array([g[rng.integers(0, len(g), len(g))].mean() for _ in range(NBOOT)])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    print(f"{label}: units {len(u)}, events {int(u['n'].sum())}, last buzzes {int(u['last'].sum())}")
    print(f"  log loss base {u['lb'].mean():.6f}  base+sound {u['lf'].mean():.6f}  gain {gain:+.6f}")
    print(f"  Brier base {u['bb'].mean():.6f}  base+sound {u['bf'].mean():.6f}")
    print(f"  unit bootstrap 95% CI for gain {lo:+.6f} to {hi:+.6f}")
    print(f"  units with positive gain {(u['gain'] > 0).sum()} of {len(u)}")
    return gain, lo, (u["gain"] > 0).mean()


def main():
    d = Path(sys.argv[1])
    mode = sys.argv[2]
    dev = prepare(load(d / "buzz_events.csv"), "individual_id", "avg_depth_m",
                  "pre_buzz_vertical_velocity_m_s", "median_click_rate_hz")
    full = BASE + SOUND
    devc = complete(dev, full)
    print(f"DSWP rows {len(dev)}, complete {len(devc)}, dives {devc['key'].nunique()}, "
          f"whales {devc['unit'].nunique()}, last {int(devc['last'].sum())}")
    if mode == "dev":
        pb = np.zeros(len(devc)); pf = np.zeros(len(devc))
        for w in devc["unit"].unique():
            tr = devc[devc["unit"] != w]; te = devc["unit"] == w
            pb[te.to_numpy()] = predict(fit(tr, BASE), devc[te], BASE)
            pf[te.to_numpy()] = predict(fit(tr, full), devc[te], full)
        report(per_unit(devc, pb, pf), "DSWP leave-one-whale-out")
        for c in SOUND:
            cols = BASE + [c]
            pc = np.zeros(len(devc))
            for w in devc["unit"].unique():
                tr = devc[devc["unit"] != w]; te = devc["unit"] == w
                pc[te.to_numpy()] = predict(fit(tr, cols), devc[te], cols)
            u = per_unit(devc, pb, pc)
            print(f"  base+{c} only: gain {u['gain'].mean():+.6f}, positive {(u['gain'] > 0).sum()}/{len(u)}")
        m = fit(devc, full)
        print("full-data coefficients (standardized):", dict(zip(["const"] + full, np.round(m[2], 4))))
        return
    if mode != "test":
        raise SystemExit("mode must be dev or test")
    raw = load(d / "buzz_features.csv")
    test = prepare(raw, "unit_id", "depth_mean_m", "pre_buzz_vertical_speed_mps", "median_click_rate_hz")
    testc = complete(test, full)
    print(f"CETI rows {len(test)}, complete {len(testc)}, dives {testc['key'].nunique()}, "
          f"tags {testc['unit'].nunique()}, last {int(testc['last'].sum())}")
    print("  excluded for missing fields:", len(test) - len(testc))
    mb, mf = fit(devc, BASE), fit(devc, full)
    pb, pf = predict(mb, testc, BASE), predict(mf, testc, full)
    u = per_unit(testc, pb, pf)
    print(u.round(4).to_string())
    gain, lo, share = report(u, "CETI 2024 frozen")
    held = gain > 0 and lo > 0 and share >= 0.6
    weak = gain > 0 and not held
    print("VERDICT:", "held" if held else ("weakened" if weak else "failed"))
    # descriptive: within-dive comparison of the last buzz with the dive's other buzzes
    for c in ["dur", "rate", "depth"]:
        ups = []
        for k, x in testc.groupby("key"):
            if len(x) < 3:
                continue
            L = x[x["last"] == 1][c].iloc[0]
            ups.append(L > x[x["last"] == 0][c].median())
        print(f"  dives with >=3 buzzes where last {c} > median of others: {sum(ups)}/{len(ups)}")
    if len(sys.argv) > 3 and sys.argv[3] == "posthoc":
        posthoc(devc, testc, u, pb, pf)


def posthoc(devc, testc, u, pb, pf):
    """Post hoc sensitivities, added after the frozen verdict was printed."""
    print("POST HOC (not part of the frozen verdict)")
    y = testc["last"].to_numpy(float)
    print(f"  event-weighted log loss base {logloss(y, pb).mean():.6f} full {logloss(y, pf).mean():.6f}"
          f" gain {(logloss(y, pb) - logloss(y, pf)).mean():+.6f}")
    keep = u[u["n"] >= 3]
    report(keep, "  tags with >=3 complete buzzes")
    multi = testc.groupby("key")["order"].transform("size") >= 2
    t2 = testc[multi.to_numpy()]
    u2 = per_unit(t2, pb[multi.to_numpy()], pf[multi.to_numpy()])
    report(u2, "  dives with >=2 complete buzzes")
    for c in SOUND:
        cols = BASE + [c]
        pc = predict(fit(devc, cols), testc, cols)
        uc = per_unit(testc, pb, pc)
        print(f"  base+{c} only: tag-mean gain {uc['gain'].mean():+.6f}, positive {(uc['gain'] > 0).sum()}/{len(uc)},"
              f" without U006 {uc.drop(index='U006', errors='ignore')['gain'].mean():+.6f}")
    r = testc[testc["unit"] == "U006"]
    print("  U006 rows:", r[["dive", "order", "depth", "depth_rel", "pre_vz", "dir_before", "dur", "rate", "last"]]
          .round(3).to_string(index=False))
    print(f"  U006 predictions base {pb[(testc['unit'] == 'U006').to_numpy()]} full {pf[(testc['unit'] == 'U006').to_numpy()]}")


if __name__ == "__main__":
    main()
