"""Usage: python3 -I experiments/who_adjusts_posthoc.py DATA_DIR

Post hoc, added after scoring on 21 December 2026, following review of #901. Not part of the frozen plan.
Imports who_adjusts.py unchanged and rebuilds its pooled design, then prints:
  1. the two definitions of the gate's "began after" count (the scorer's and the recount's);
  2. the spread of the 499 rotation coefficients beta_pre and beta_post, beside the date-jackknife SE;
  3. the smallest pre-committed hazard ratio each spread detects (two-sided 0.05, power 0.8);
  4. O and E_own of both cues on each date.
Same DATA_DIR as who_adjusts.py. Nothing is written. Takes about 8 minutes.
"""

import math
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import who_adjusts as wa

Z_ALPHA, Z_POWER = 1.959964, 0.841621  # two-sided 0.05; power 0.8


def began_after(ivs, tags, oc):
    """Scorer: start > E and end <= E + 60 s. Recount: E < start <= E + 60 s, wherever it ends."""
    c = Counter()
    for v in ivs:
        T, E = tags[v["tag"]], v["E"]
        for s, e in zip(T.starts, T.ends):
            if E < s <= E + oc.HORIZON:
                c["recount"] += 1
                c["scorer"] += e <= E + oc.HORIZON
                c["begin within 60 s, end after it"] += e > E + oc.HORIZON
    return c


def main():
    data = Path(sys.argv[1])
    m, oc = wa.load(data)
    groups, own, _ = wa.cohorts(m, oc, data)
    cohort_of, ivs = {}, []
    for name, (_, _, c_ivs, _, c_ctx) in groups.items():
        cohort_of.update(dict.fromkeys(c_ctx, name))
        ivs += c_ivs
    ctx = {**groups["S19A"][4], **groups["S04"][4]}
    tags = wa.tags_from(oc, ctx, own)

    print("== Gate 'began after' (other codas, interval-coda pairs)")
    for name in groups:
        c = began_after([v for v in ivs if cohort_of[v["tag"]] == name], tags, oc)
        print(
            f"   {name}: scorer {c['scorer']}, recount {c['recount']}, "
            f"begin within 60 s and end after it {c['begin within 60 s, end after it']}"
        )

    rs = oc.risk_sets(ivs)
    D = wa.design(ivs, rs, tags)
    beta, ci = wa.jackknife(oc, D, wa.PRIMARY)
    rot = [
        wa.fit(oc, wa.design(ivs, rs, wa.tags_from(oc, ctx, own, shift)), wa.PRIMARY)[:2]
        for shift in oc.rotation_shifts(ctx, oc.ROTATIONS)
    ]
    print(f"== Spread of beta under {len(rot)} rotations vs the date jackknife (pooled primary)")
    for k, name in ((0, "pre"), (1, "post")):
        r = sorted(b[k] for b in rot)
        sd = statistics.stdev(r)
        se = math.log(ci[k][1] / ci[k][0]) / (2 * 1.96)
        print(
            f"   {name}: observed beta {beta[k]:.6f}; rotation median {statistics.median(r):.6f}, mean "
            f"{statistics.fmean(r):.6f}, SD {sd:.6f}, 2.5% {r[round(0.025 * (len(r) - 1))]:.6f}, 97.5% "
            f"{r[round(0.975 * (len(r) - 1))]:.6f}, at or below observed {sum(x <= beta[k] for x in r)}; "
            f"date jackknife SE {se:.6f}"
        )
        print(
            f"   {name}: smallest HR below 1 detected (two-sided 0.05, power 0.8): with the jackknife SE "
            f"{math.exp(-(Z_ALPHA + Z_POWER) * se):.3f}; with the rotation SD {math.exp(-(Z_ALPHA + Z_POWER) * sd):.3f}"
        )

    print("== By date (pooled primary design): O and E_own")
    for date in sorted({d for d, _, _ in D}):
        Dd = [x for x in D if x[0] == date]
        (o0, e0), (o1, e1) = wa.counts(Dd, 0), wa.counts(Dd, 1)
        print(f"   {date}: events {len(Dd)}; pre O {o0}, E_own {e0:.2f}; post O {o1}, E_own {e1:.2f}")


if __name__ == "__main__":
    main()
