"""POST HOC, after a second independent review (26 December 2026). Not planned;
the frozen verdict does not change.

posthoc_split.py pools each sea. This script repeats its split of the frozen
gain region by region (S782M loc, S28V LocName), because regions can behave in
opposite ways, and refits both models inside each Mediterranean region.
Built on check.py and posthoc_split.py; the frozen score.py is not touched.

Usage: python3 -I experiments/slowdown-heldout/posthoc_regions.py DATA_DIR
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check as C  # noqa: E402
import posthoc_split as Q  # noqa: E402

FEW = 10  # no interval for regions with fewer groups


def prob(z):
    return 1 / (1 + np.exp(-z))


def show(d):
    if len(d) < FEW:
        return f"{d.mean():+.4f}"
    lo, hi = Q.interval(d)
    return f"{d.mean():+.4f} (95% {lo:+.4f} to {hi:+.4f})"


def main():
    dev, _, tests = Q.load(sys.argv[1])
    Fd, Sd, yd, _ = C.features(dev)
    rival, slow = C.train(Fd, yd), C.train(np.column_stack([Fd, Sd]), yd)
    for name, codas in tests.items():
        regions = {}
        for c in codas:
            regions.setdefault(c[1][2], []).append(c)
        groups = {r: {c[1][0] for c in cc} for r, cc in regions.items()}
        total_groups = len({c[1][0] for c in codas})
        print(f"\n== {name}: {total_groups} groups; groups seen in more than one region: "
              f"{sum(len(g) for g in groups.values()) - total_groups}")
        print("bits per coda, groups weighted equally; intervals resample groups, "
              f"none for regions with fewer than {FEW} groups")
        parts = {}
        for r in sorted(regions):
            cc = regions[r]
            F, S, y, cid = C.features(cc)
            FW, on, n = np.column_stack([F, S]), S == 1, len(cc)
            zr, zw = Q.logit(rival, F), Q.logit(slow, FW)
            g = C.logloss_bits(rival, F, y) - C.logloss_bits(slow, FW, y)
            full, at, rest = (Q.by_group(Q.per_coda(v, cid, n), cc) for v in (g, g * on, g * ~on))
            parts[r] = full.sum()
            print(f"{r}: {len(full)} groups, {n} codas, {len(y)} clicks, {int(on.sum())} after a slowdown")
            print(f"  gain of W* {show(full)}")
            print(f"  part at clicks after a slowdown {show(at)}")
            print(f"  part at all other clicks {show(rest)}")
            if not name.startswith("S782M"):
                continue
            K = Q.click_numbers(F)
            for s, lab in ((True, "after a slowdown"), (False, "other")):
                for k in range(3, 10):
                    m = (on == s) & (K == k)
                    if m.sum() >= 50:
                        print(f"    click {k}, {lab}: {int(m.sum())} clicks, {y[m].mean():.3f} end, "
                              f"mean forecast R2 {prob(zr[m]).mean():.3f} W* {prob(zw[m]).mean():.3f}, "
                              f"{g[m].sum():+.0f} raw bits")
        whole = sum(parts.values())
        print("share of the summed group gains: "
              + ", ".join(f"{r} {100 * v / whole:.0f}%" for r, v in sorted(parts.items())))

    print("\n== S782M, both models fitted inside one region (5 folds), gain in % of R2's loss")
    for r in ("BAL", "HEL"):
        cc = [c for c in tests["S782M"] if c[1][2] == r]
        F, S, y, cid = C.features(cc)
        for which, lab in ((0, "group"), (1, "social unit")):
            v, top, says = [], [], []
            for seed in [Q.SEED] + list(range(1, 31)):
                a, b = Q.local(cc, F, S, y, cid, which, seed)
                A = Q.by_group(Q.per_coda(a, cid, len(cc)), cc)
                d = A - Q.by_group(Q.per_coda(b, cid, len(cc)), cc)
                if seed == Q.SEED:
                    print(f"{r}, folds by {lab}: " + Q.line(d, A.mean()))
                    continue
                v.append(100 * d.mean() / A.mean())
                top.append(100 * Q.interval(d)[1] / A.mean())
                says.append(Q.rule(d, A.mean()))
            print(f"  30 other fold draws: median {np.median(v):+.2f}, range {min(v):+.2f} to {max(v):+.2f}, "
                  f"highest upper bound {max(top):+.2f}; "
                  + ", ".join(f"{says.count(s)} of 30 {s}" for s in sorted(set(says))))


if __name__ == "__main__":
    main()
