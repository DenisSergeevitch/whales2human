"""Usage: python3 -I experiments/catch_up_posthoc.py DATA_DIR [--per-tag]

Post hoc, after T-929 was scored and after T-949 found no forecast gain within activity clusters: T-929's frozen
band model fitted on all dates with same-cluster risk sets (each start compared only with silences of the same
tag and 30 s activity cluster, T-465's local comparison), beside the frozen tag risk sets. Same inputs as
catch_up.py. Nothing is written.

--per-tag (post hoc, after review of #929): for each tag, its dates and starts, its share of the pooled
0.25-2 s and 2-4 s O - E* (frozen pooled fit), and the frozen model fitted on that tag alone.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import catch_up as cu                                    # noqa: E402


def main():
    data = Path(sys.argv[1])
    m, oc = cu.load(data)
    groups, own, clip_of = cu.cohorts(m, oc, data)
    ivs = groups["S19A"][2] + groups["S04"][2]
    tags = cu.tags_from(oc, {**groups["S19A"][4], **groups["S04"][4]}, own)
    if "--per-tag" in sys.argv[2:]:
        per_tag(oc, ivs, tags)
        return
    for label, rs in (("tag risk sets (frozen)", oc.risk_sets(ivs)),
                      ("same-cluster risk sets (post hoc)", oc.risk_sets(ivs, local=True))):
        C = cu.comp(oc, cu.design(ivs, rs, tags))
        beta, hr, ci = cu.date_jackknife(oc, C)
        c, c8, O, E = cu.catch_up(C, beta)
        print(f"== {label}")
        for k in cu.BANDS:
            print(f"   {cu.NAMES[k]}: O {O[k]}, E* {E[k]:.6f}, HR {math.exp(beta[k]):.6f} "
                  f"(date jackknife {hr[k][0]:.6f} to {hr[k][1]:.6f})")
        print(f"   C {c:.6f}" + ("" if ci is None else f" (date jackknife {ci[0]:.6f} to {ci[1]:.6f})")
              + f"; C_8 {c8:.6f}")


def per_tag(oc, ivs, tags):
    rs = oc.risk_sets(ivs)
    D = cu.design(ivs, rs, tags)
    beta = oc.fit_w(cu.comp(oc, D))
    by_tag = {}
    for d, (i, _, _) in zip(D, rs):
        by_tag.setdefault(ivs[i]["tag"], []).append(d)
    print("== per tag (post hoc): O - E* under the pooled frozen fit; HR and C from the frozen model on the tag alone")
    total = [0.0, 0.0]
    for tag, Dt in sorted(by_tag.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        Ct = cu.comp(oc, Dt)
        O, E = cu.expected(Ct, beta, cu.BANDS)
        total[0] += O[1] - E[1]
        total[1] += O[2] - E[2]
        b = oc.fit_w(Ct)
        c = cu.catch_up(Ct, b)[0]
        dates = ",".join(sorted({d for d, _, _ in Dt}))
        print(f"   {tag} ({dates}): starts {len(Dt)}; pooled O-E* b1 {O[1] - E[1]:+.2f} (O {O[1]}), "
              f"b2 {O[2] - E[2]:+.2f} (O {O[2]}); alone HR b1 {math.exp(b[1]):.3f}, b2 {math.exp(b[2]):.3f}, "
              + ("C undefined (no deficit in b1)" if c is None else f"C {c:.2f}"))
    print(f"   sum over tags: O-E* b1 {total[0]:+.2f}, b2 {total[1]:+.2f}")


if __name__ == "__main__":
    main()
