"""POST HOC after review (written after result.txt, robust.txt and the reviewer's report). Does not change the plan verdict.

python3 -I experiments/caller-click-ascent/review_checks.py --data ~/whales-data --out experiments/caller-click-ascent/review_checks.txt

R1 date-only bootstrap: resample the 5 held-out dates with replacement, keep every dive of a drawn date (two tags of one date
   stay together, so shared descents are never split). 2,000 resamples, seed 0. Plus a one-sided sign test over dates.
R2 the three single-tag held-out dates (097, 103, 133) alone: dive bootstrap and date-only bootstrap.
R3 grid times whose pace window has fewer than 3 intervals (C2 imputed) dropped from development and held-out rows.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import score as S  # noqa: E402


def boot(diff, groups, rng, n=2000, within=False):
    keys = sorted(groups)
    out = []
    for _ in range(n):
        pick = []
        for g in rng.choice(keys, len(keys)):
            ds = groups[g]
            pick += list(rng.choice(ds, len(ds))) if within else list(ds)
        out.append(np.mean([diff[d] for d in pick]))
    return np.percentile(out, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data = Path(a.data).expanduser()
    tags = [t for t in C.TAGS if t not in S.EXCLUDED]
    clall = C.read_clall(data)
    rows, log = [], []
    for t in tags:
        rows += S.rows_for_tag(data, t, clall[C.TAGS[t]], log)
    dev = [r for r in rows if r["dev"]]
    held = [r for r in rows if not r["dev"]]
    fill = float(np.nanmedian([r["C2_pace"] for r in dev]))
    res = S.compare(dev, held, "C2_pace", fill)
    r_l, f_l = res["rival"][0], res["full"][0]
    diff = {d: r_l[d] - f_l[d] for d in r_l}
    date = {r["dive"]: r["date"] for r in held}
    groups = {}
    for d in diff:
        groups.setdefault(date[d], []).append(d)
    L = ["# POST HOC after review; the plan verdict is unchanged by these lines"]
    L.append(f"headline reproduced: {np.mean(list(diff.values())):+.5f} over {len(diff)} dives")
    lo, hi = boot(diff, groups, np.random.default_rng(0))
    pos = sum(np.mean([diff[d] for d in ds]) > 0 for ds in groups.values())
    L.append(f"R1 date-only bootstrap 95%: {lo:+.5f} to {hi:+.5f}; dates positive {pos} of {len(groups)}, "
             f"one-sided sign test p {binomtest(pos, len(groups), 0.5, alternative='greater').pvalue:.4f}")
    single = {g: ds for g, ds in groups.items() if g not in ("sw15_091", "sw15_100")}
    sd = {d: diff[d] for ds in single.values() for d in ds}
    lo1, hi1 = boot(sd, {d: [d] for d in sd}, np.random.default_rng(0))
    lo2, hi2 = boot(sd, single, np.random.default_rng(0), within=True)
    L.append(f"R2 single-tag dates {sorted(single)}: gain {np.mean(list(sd.values())):+.5f} over {len(sd)} dives; "
             f"dive bootstrap {lo1:+.5f} to {hi1:+.5f}; two-stage bootstrap {lo2:+.5f} to {hi2:+.5f}; dives positive {sum(v > 0 for v in sd.values())} of {len(sd)}")
    dev3 = [r for r in dev if not np.isnan(r["C2_pace"])]
    held3 = [r for r in held if not np.isnan(r["C2_pace"])]
    res3 = S.compare(dev3, held3, "C2_pace", fill)
    L.append(f"R3 imputed pace rows dropped (dev {len(dev) - len(dev3)}, held {len(held) - len(held3)}): held-out gain {S.gain_of(res3):+.5f} "
             f"over {len(res3['rival'][0])} dives")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
