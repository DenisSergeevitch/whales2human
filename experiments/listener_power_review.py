#!/usr/bin/env python3
"""Review check for T-970: what the published counts can and cannot bound.

Written after the first result, in answer to the maintainer's review of pull
request 970. The frozen script listener_power.py and its input
listener-power-rows.csv are unchanged. This script reads the corrected
dispositions in listener-power-rows-reviewed.csv and prints, for every page
that states a two-group comparison:

1. the minimum detectable risk ratio of the plan (the smallest observed result
   that would have been significant), recomputed;
2. exact power of the same two-sided Fisher test at stated true effects, both
   groups binomial, the comparison group at its published rate;
3. the smallest true risk ratio the test would find 80% of the time;
4. the observed risk ratio with a 95% interval.

Every figure in 2 to 4 treats the cases as independent. They are not (dates,
recordings and matched pairs repeat), so the figures are an optimistic bound.
Section 5 prints what the pages publish about that dependence: the exact
paired test for the two matched designs, and a date-stratified exact test for
the two pages that publish their counts by date.

Plan: experiments/listener-power-plan.md. Standard library only.
"""
import argparse
import csv
import math
import os
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import listener_power as frozen  # noqa: E402

ALPHA = 0.05
EFFECTS = (1.25, 1.5, 2.0, 3.0)
TARGET = 0.80
FIRST = {"listener-2x2": 6, "listener-no-two-group": 43, "no-summary": 25, "out-of-scope": 11}

# Published on the pages themselves (base commit 9fd51e07); see the result page.
BY_DATE = {  # page: [(date, cue_k, cue_n, cmp_k, cmp_n)]
    "timing-risk.md": [("2014-04-16", 0, 15, 0, 7), ("2014-04-24", 3, 9, 2, 3),
                       ("2014-04-29", 0, 3, 1, 2), ("2015-03-02", 72, 162, 48, 162),
                       ("2015-03-19", 8, 26, 5, 24), ("2015-03-26", 8, 40, 4, 17),
                       ("2015-03-31", 3, 20, 5, 19)],
    "thirdvoice.md": [("2014-04-16", 0, 1, 0, 4), ("2015-03-02", 26, 42, 41, 103),
                      ("2015-03-19", 3, 5, 5, 9), ("2015-03-26", 0, 2, 1, 8),
                      ("2015-03-31", 0, 6, 1, 8)],
}
PAIRED = {  # page: (matched pairs, cue-only successes, comparison-only successes)
    "overlap.md": (24, 0, 0),
    "trio-effort.md": (96, 17, 26),
}


def lcomb(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]], rows are the two groups."""
    n1, n2, m = a + b, c + d, a + c
    lo, hi = max(0, m - n2), min(n1, m)
    if lo == hi:
        return 1.0
    total = lcomb(n1 + n2, m)
    logs = [lcomb(n1, x) + lcomb(n2, m - x) - total for x in range(lo, hi + 1)]
    obs = logs[a - lo]
    return min(1.0, sum(math.exp(v) for v in logs if v <= obs + 1e-9))


def critical(n1, k0, n0):
    """Smallest cue count above the comparison rate with p < ALPHA, or None."""
    start = math.floor(n1 * k0 / n0) + 1
    if start > n1 or fisher(n1, 0, k0, n0 - k0) >= ALPHA:
        return None
    lo, hi = start, n1  # p falls as the cue count rises above the comparison rate
    while lo < hi:
        mid = (lo + hi) // 2
        if fisher(mid, n1 - mid, k0, n0 - k0) < ALPHA:
            hi = mid
        else:
            lo = mid + 1
    return lo


def pmf(n, p):
    if p <= 0:
        return [1.0] + [0.0] * n
    if p >= 1:
        return [0.0] * n + [1.0]
    return [math.exp(lcomb(n, k) + k * math.log(p) + (n - k) * math.log(1 - p)) for k in range(n + 1)]


def power(n1, n0, p0, rr, cache):
    """P(significant, cue rate above comparison) when the true rates are p0 and p0*rr."""
    p1 = p0 * rr
    if p1 > 1:
        return None
    tail = [0.0] * (n1 + 2)
    cue = pmf(n1, p1)
    for k in range(n1, -1, -1):
        tail[k] = tail[k + 1] + cue[k]
    total = 0.0
    for k0, w in enumerate(pmf(n0, p0)):
        if w < 1e-13:
            continue
        if k0 not in cache:
            cache[k0] = critical(n1, k0, n0)
        if cache[k0] is not None:
            total += w * tail[cache[k0]]
    return total


def found_80(n1, n0, p0, cache):
    """Smallest true risk ratio found TARGET of the time, by bisection."""
    top = 1 / p0
    if power(n1, n0, p0, top, cache) < TARGET:
        return None
    lo, hi = 1.0, top
    for _ in range(40):
        mid = (lo + hi) / 2
        if power(n1, n0, p0, mid, cache) >= TARGET:
            hi = mid
        else:
            lo = mid
    return hi


def katz(k1, n1, k0, n0):
    """Observed risk ratio and its 95% log interval; None with an empty cell."""
    if 0 in (k1, k0):
        return None
    rr = (k1 / n1) / (k0 / n0)
    se = math.sqrt(1 / k1 - 1 / n1 + 1 / k0 - 1 / n0)
    return rr, rr * math.exp(-1.959964 * se), rr * math.exp(1.959964 * se)


def mcnemar(b, c):
    """Exact two-sided sign test on the discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def stratified(strata):
    """Exact test of the cue-success total with every date's margins fixed."""
    dist = {0: 1.0}
    expected = 0.0
    for _, k1, n1, k0, n0 in strata:
        m = k1 + k0
        lo, hi = max(0, m - n0), min(n1, m)
        total = lcomb(n1 + n0, m)
        expected += n1 * m / (n1 + n0)
        new = {}
        for t, w in dist.items():
            for x in range(lo, hi + 1):
                new[t + x] = new.get(t + x, 0.0) + w * math.exp(lcomb(n1, x) + lcomb(n0, m - x) - total)
        dist = new
    obs = sum(s[1] for s in strata)
    p = sum(w for t, w in dist.items() if abs(t - expected) >= abs(obs - expected) - 1e-9)
    return obs, expected, min(1.0, p)


def self_test():
    for a, b, c, d in ((20, 37, 37, 252), (12, 12, 12, 12), (0, 9, 2, 26), (3, 1, 1, 3), (94, 181, 65, 169)):
        assert abs(fisher(a, b, c, d) - frozen.fisher_two_sided(a, c, b, d)) < 1e-9, (a, b, c, d)
    for n1, k0, n0 in ((57, 37, 289), (24, 12, 24), (9, 2, 28), (56, 48, 132), (42, 0, 9)):
        want = frozen.minimum_detectable(n1, k0, n0) if k0 else None
        got = critical(n1, k0, n0)
        assert (want[0] if want else None) == got or k0 == 0, (n1, k0, n0, want, got)
        if got is not None:  # the rejection region is an upper tail
            assert all((fisher(k, n1 - k, k0, n0 - k0) < ALPHA) == (k >= got)
                       for k in range(math.floor(n1 * k0 / n0) + 1, n1 + 1))
    assert abs(sum(pmf(30, 0.3)) - 1) < 1e-12
    assert abs(power(20, 20, 0.5, 1.0, {}) - sum(
        pmf(20, .5)[a] * pmf(20, .5)[c] for a in range(21) for c in range(21)
        if a > c and fisher(a, 20 - a, c, 20 - c) < ALPHA)) < 1e-12
    assert abs(mcnemar(0, 6) - 0.03125) < 1e-12 and mcnemar(0, 5) > ALPHA
    obs, exp, p = stratified([("d", 3, 4, 1, 4)])
    assert obs == 3 and abs(exp - 2) < 1e-12 and abs(p - fisher(3, 1, 1, 3)) < 1e-12
    print("self-test passed")


def show_p(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def pct(x):
    return "   —" if x is None else f"{100 * x:3.0f}%"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--rows", default="experiments/listener-power-rows-reviewed.csv")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    rows = list(csv.DictReader(open(args.rows, encoding="utf-8", newline="")))
    counts = Counter(r["disposition"] for r in rows)
    print("REVIEW CHECK. Written after the first result; the frozen script and its input are unchanged.\n")
    print("1. Dispositions after the reread (the page says what was read in full)")
    print(f"   {'':<24}first  now")
    for name in ("listener-2x2", "listener-no-two-group", "no-summary", "out-of-scope"):
        print(f"   {name:<24}{FIRST[name]:5d}{counts[name]:5d}")
    moved = Counter((r["first_disposition"], r["disposition"]) for r in rows if r["first_disposition"])
    for (was, now), n in sorted(moved.items()):
        names = ", ".join(r["page"][:-3] for r in rows if (r["first_disposition"], r["disposition"]) == (was, now))
        print(f"   {was} -> {now}: {n} ({names})")
    scope = counts["listener-2x2"] + counts["listener-no-two-group"]
    two = [r for r in rows if r["disposition"] == "listener-2x2"]
    missed = sum(1 for r in two if r["first_disposition"])
    print(f"   in-scope listener tests {scope}; stating a two-group comparison {len(two)}; "
          f"stating none {counts['listener-no-two-group']} ({counts['listener-no-two-group'] / scope:.0%})")
    print(f"   the first extraction missed {missed} of the {len(two)} two-group pages "
          f"and gave {sum(1 for r in rows if r['first_disposition'])} of {len(rows)} pages another disposition")

    print("\n2. What each two-group test could resolve, cases treated as independent (an optimistic bound)")
    print(f"   {'page':<20}{'cue':>9}{'comparison':>12}  MDRR  power at MDRR " +
          " ".join(f"{e:g}x".rjust(5) for e in EFFECTS) + "  found 80%   observed (95%)          Fisher p")
    mdrrs, eighty = [], []
    for r in sorted(two, key=lambda r: r["page"]):
        k1, n1, k0, n0 = (int(r[c]) for c in ("cue_k", "cue_n", "cmp_k", "cmp_n"))
        head = f"   {r['page'][:-3]:<20}{f'{k1}/{n1}':>9}{f'{k0}/{n0}':>12}"
        p_obs = fisher(k1, n1 - k1, k0, n0 - k0)
        if k0 == 0:
            print(f"{head}  comparison rate 0: no ratio is defined; Fisher p {show_p(p_obs)}")
            continue
        p0, cache = k0 / n0, {}
        k = critical(n1, k0, n0)
        mdrr = (k / n1) / p0
        mdrrs.append((r["page"], mdrr))
        f80 = found_80(n1, n0, p0, cache)
        if f80 is not None:
            eighty.append((r["page"], f80))
        obs = katz(k1, n1, k0, n0)
        obs_s = "no interval, empty cell" if obs is None else f"{obs[0]:.2f}x ({obs[1]:.2f} to {obs[2]:.2f})"
        f80_s = "never" if f80 is None else f"{f80:.2f}x"
        print(f"{head} {mdrr:5.2f}x {pct(power(n1, n0, p0, mdrr, cache)):>13}  " +
              " ".join(pct(power(n1, n0, p0, e, cache)).rjust(5) for e in EFFECTS) +
              f"  {f80_s:>9}   {obs_s:<24}{show_p(p_obs)}")
    print("   power: share of repeated samples in which the two-sided Fisher test reaches p < 0.05 with the")
    print("   cue rate above the comparison rate; — means the effect would need a rate above 100%.")
    print(f"   power at 1x (no effect) is the false-alarm rate in the predicted direction, at most {ALPHA / 2:.3f}.")
    print("   'never': no true effect reaches 80% power because the rate cannot pass 100%.")

    print("\n3. The plan's median, shown and not claimed")
    for label, vals in (("MDRR", mdrrs), ("found 80% of the time", eighty)):
        kept = [v for p, v in vals if p != "fast-listener.md"]
        print(f"   {label}: {len(vals)} tests, median {statistics.median(v for _, v in vals):.2f}x; "
              f"without fast-listener (seen before the plan) {len(kept)} tests, median {statistics.median(kept):.2f}x")
    print("   No median is claimed. The plan's second rule: an independent check that disagrees with more than")
    print(f"   10% of the extraction means no median. The review found {missed} of {len(two)} two-group pages missing.")

    print("\n4. Paired designs: the unit is the matched pair, not the case")
    for page, (pairs, b, c) in PAIRED.items():
        need = next(n for n in range(1, pairs + 1) if mcnemar(0, n) < ALPHA)
        print(f"   {page[:-3]}: {pairs} matched pairs, {b + c} discordant ({b} cue only, {c} comparison only); "
              f"exact sign test p {mcnemar(b, c):.4f}; at least {need} discordant pairs, all one way, are needed for p < 0.05")

    print("\n5. Pages that publish their counts by date: every date's margins held fixed")
    for page, strata in BY_DATE.items():
        k1, n1, k0, n0 = (sum(s[i] for s in strata) for i in (1, 2, 3, 4))
        obs, exp, p = stratified(strata)
        big = max(strata, key=lambda s: s[2] + s[4])
        rest = [s for s in strata if s is not big]
        r1, rn1, r0, rn0 = (sum(s[i] for s in rest) for i in (1, 2, 3, 4))
        print(f"   {page[:-3]}: pooled {k1}/{n1} vs {k0}/{n0}, Fisher p {fisher(k1, n1 - k1, k0, n0 - k0):.4f}; "
              f"within dates {obs} vs {exp:.1f} expected, exact p {p:.4f}")
        print(f"     {big[0]} supplies {big[2] + big[4]} of {n1 + n0} cases: {big[1]}/{big[2]} vs {big[3]}/{big[4]}, "
              f"Fisher p {fisher(big[1], big[2] - big[1], big[3], big[4] - big[3]):.4f}; "
              f"the other {len(rest)} dates {r1}/{rn1} vs {r0}/{rn0}, Fisher p {fisher(r1, rn1 - r1, r0, rn0 - r0):.4f}")


if __name__ == "__main__":
    main()
