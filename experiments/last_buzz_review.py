"""T-NEW last buzz: post hoc checks after the second independent review.

Not part of the frozen verdict. Written after the frozen test and both reviews.
It reuses the frozen reader, model and fit from last_buzz.py, so the 2024
models are the same objects that gave the frozen verdict.

  python3 -I experiments/last_buzz_review.py DIR

DIR holds buzz_events.csv (DSWP) and buzz_features.csv (CETI 2024) from
Zaffina et al. release 8ae26d8 (data/dswp/ and data/ceti2024/).

Prints:
  1. DSWP within-dive shares quoted in the plan (longer, faster, deeper) and
     what the plan's "88 % rising" figure actually was.
  2. The sign of vertical_direction_before in both collections.
  3. Gaps in DSWP buzz_order_in_dive (CETI for comparison).
  4. The two tested 2024 dives without a dive maximum depth, the pause after
     their last buzz, and the frozen models rescored without them.
  5. A recount of the frozen 2024 means at the exact optimum (Newton steps
     from the BFGS solution).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import last_buzz as lb  # noqa: E402  (the frozen scorer)


def within_dive(x, cols):
    """Share of dives (>= 3 buzzes) where the last buzz exceeds the median of the others."""
    out = {c: [] for c in cols}
    for _, g in x.groupby("key"):
        if len(g) < 3:
            continue
        last, rest = g[g["last"] == 1], g[g["last"] == 0]
        for c in cols:
            out[c].append(bool(last[c].iloc[0] > rest[c].median()))
    return {c: (sum(v), len(v)) for c, v in out.items()}


def boot(g):
    rng = np.random.default_rng(lb.SEED)
    b = np.array([g[rng.integers(0, len(g), len(g))].mean() for _ in range(lb.NBOOT)])
    return np.percentile(b, [2.5, 97.5])


def newton(x, cols, start):
    """Refine the frozen BFGS coefficients to the exact optimum of the same objective."""
    mu, sd, b = start
    Z = np.column_stack([np.ones(len(x)), (x[cols].to_numpy(float) - mu) / sd])
    y = x["last"].to_numpy(float)
    w = lb.weights(x)
    pen = np.diag([0.0] + [2 * lb.LAMBDA] * len(cols))
    b = b.copy()
    for _ in range(100):
        p = 1 / (1 + np.exp(-(Z @ b)))
        step = np.linalg.solve((Z * (w * p * (1 - p))[:, None]).T @ Z + pen, Z.T @ (w * (p - y)) + pen @ b)
        b -= step
        if np.abs(step).max() < 1e-13:
            break
    return mu, sd, b


def main():
    d = Path(sys.argv[1])
    full = lb.BASE + lb.SOUND
    dev_raw = lb.load(d / "buzz_events.csv")
    dev = lb.prepare(dev_raw, "individual_id", "avg_depth_m", "pre_buzz_vertical_velocity_m_s",
                     "median_click_rate_hz")
    devc = lb.complete(dev, full)
    raw = lb.load(d / "buzz_features.csv")
    test = lb.prepare(raw, "unit_id", "depth_mean_m", "pre_buzz_vertical_speed_mps", "median_click_rate_hz")
    testc = lb.complete(test, full)
    print("POST HOC AFTER SECOND REVIEW (not part of the frozen verdict)")

    print("1. DSWP within-dive shares (dives with >= 3 buzzes)")
    labels = [("dur", "longer than"), ("rate", "faster than"), ("depth", "deeper than"),
              ("dir_before", "with a direction code above")]
    for rows, x in [("all 3,686 listed rows (basis of the plan's exploratory summary)", dev),
                    ("3,685 complete rows (the rows the model used)", devc)]:
        s = within_dive(x, [c for c, _ in labels])
        print(f"  on {rows}:")
        for c, label in labels:
            k, n = s[c]
            print(f"    last buzz {label} the median of the others: {k}/{n} = {100 * k / n:.1f} %")
    L = devc[devc["last"] == 1]
    print(f"  last buzzes with vertical_direction_before = -1 (rising): {(L['dir_before'] == -1).sum()}/{len(L)}"
          f" = {100 * (L['dir_before'] == -1).mean():.1f} %;"
          f" with pre-buzz vertical velocity < 0: {(L['pre_vz'] < 0).sum()}/{len(L)}")
    k, n = s["dir_before"]
    print(f"  the plan's '88 %' equals 1 - {k}/{n} = {100 * (1 - k / n):.1f} % (direction code not above"
          f" the others' median), not the share that began while rising")

    print("2. Sign of vertical_direction_before (depth is positive downward)")
    for name, x in [("DSWP", devc), ("CETI", testc)]:
        x = x.sort_values(["key", "order"])
        step = x.groupby("key")["depth"].diff()
        m = x.groupby("dir_before")["pre_vz"].mean().round(3).to_dict()
        print(f"  {name}: mean pre-buzz velocity by code {m};"
              f" corr(pre-buzz velocity, depth minus previous buzz depth) {np.corrcoef(x['pre_vz'][step.notna()], step.dropna())[0, 1]:+.2f}")
    print("  so -1 goes with negative velocity and shallower buzzes: rising")

    print("3. Gaps in buzz_order_in_dive")
    for name, x in [("DSWP", dev), ("CETI", test)]:
        g = x.groupby("key")["order"].agg(["min", "max", "size"])
        gap = g["max"] != g["size"]
        print(f"  {name}: {gap.sum()} of {len(g)} dives have missing orders ({int((g['max'] - g['size']).sum())} missing),"
              f" {(g['min'] != 1).sum()} do not start at 1")

    print("4. Tested 2024 dives without depth_max_dive_m")
    rk = raw["unit_id"].astype(str) + "|" + raw["dive_id"].astype(str)
    tested = set(testc["key"])
    nomax = sorted(set(rk[raw["depth_max_dive_m"].isna()]) & tested)
    for k in nomax:
        r = raw[rk == k].sort_values("buzz_order_in_dive").iloc[-1]
        print(f"  {k}: {int((rk == k).sum())} buzzes; last buzz order {int(r['buzz_order_in_dive'])},"
              f" post_buzz_pause_s {r['post_buzz_pause_s']:.2f}, time_to_next_buzz_s {r['time_to_next_buzz_s']}")
    lastp = raw[(rk.isin(tested)).to_numpy()].sort_values("buzz_order_in_dive").groupby(rk)["post_buzz_pause_s"].last()
    print(f"  pause after the last listed buzz is present in {lastp.notna().sum()} of {len(lastp)} tested dives")
    mb, mf = lb.fit(devc, lb.BASE), lb.fit(devc, full)
    pb, pf = lb.predict(mb, testc, lb.BASE), lb.predict(mf, testc, full)
    keep = (~testc["key"].isin(nomax)).to_numpy()
    u = lb.per_unit(testc[keep], pb[keep], pf[keep])
    lo, hi = boot(u["gain"].to_numpy())
    print(f"  frozen models without these dives: tags {len(u)}, buzzes {int(u['n'].sum())},"
          f" gain {u['gain'].mean():+.6f} (tag bootstrap {lo:+.6f} to {hi:+.6f}),"
          f" positive {(u['gain'] > 0).sum()}/{len(u)}")

    print("5. Recount at the exact optimum of the frozen objective (Newton steps from BFGS)")
    eb, ef = newton(devc, lb.BASE, mb), newton(devc, full, mf)
    ue = lb.per_unit(testc, lb.predict(eb, testc, lb.BASE), lb.predict(ef, testc, full))
    print(f"  log loss base {ue['lb'].mean():.6f}  base+sound {ue['lf'].mean():.6f}  gain {ue['gain'].mean():+.6f},"
          f" positive {(ue['gain'] > 0).sum()}/{len(ue)}")
    uf = lb.per_unit(testc, pb, pf)
    print(f"  frozen BFGS output for comparison: {uf['lb'].mean():.6f}  {uf['lf'].mean():.6f}  {uf['gain'].mean():+.6f}")


if __name__ == "__main__":
    main()
