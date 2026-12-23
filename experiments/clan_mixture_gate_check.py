"""Separate recount for clan_mixture_gate.py: stdlib csv parser, the merged T-203 EM and TV
functions, and whole held-out years (no subsampling). Recomputes the frozen verdict.

POST HOC, AFTER INDEPENDENT REVIEW: a second part recounts the statistic that decides the
verdict (median TV at the EM fit over date-spread draws of 687 codas, all seven years), the
reference-size control, S03 against each year's reduced reference and T-203's p < 0.01 arm.
It uses its own stdlib sampler and random stream, not the scorer's, so its draws are
independent draws from the same rows, not copies."""
import argparse
import bisect
import csv
import itertools
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import galapagos_clan_mixture as g  # noqa: E402  merged on main (T-203)

N_S03 = 687


def length(row):
    gaps = [float(v) if v not in ("", None) else 0.0 for k, v in row.items() if k and k.startswith("ICI")]
    while gaps and gaps[-1] == 0:
        gaps.pop()
    return min(len(gaps) + 1, g.K)


def counts(lens):
    c = [0] * g.K
    for n in lens:
        c[n - 1] += 1
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pacific", required=True)
    ap.add_argument("--galapagos", required=True)
    ap.add_argument("--draws", type=int, default=200, help="post hoc date-spread draws per year")
    ap.add_argument("--pdraws", type=int, default=10, help="post hoc draws per year for the p arm")
    ap.add_argument("--seed", type=int, default=1999)
    a = ap.parse_args()
    rows, dates = [], []
    with open(a.pacific, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["loc"] == "GAL":
                rows.append((int(r["year"]), r["clan_name"], length(r)))
                dates.append(r["date"])
    with open(a.galapagos, newline="") as f:
        s03 = [length(r) for r in csv.DictReader(f)]

    def fit(ref_rows, sample):
        P, names = [], []
        for c in g.CLANS:
            lens = [n for (_, cl, n) in ref_rows if cl == c]
            if len(lens) >= 30:
                P.append(g.counts_to_pmf(counts(lens)))
                names.append(c)
        obs = counts(sample)
        w = g.em_fit(P, obs, iters=20000, tol=1e-12)
        # POST HOC AFTER REVIEW: TV minimum by T-203's own two-phase simplex
        wm = g.tv_min_weights(P, obs)
        return g.tv_distance(g.mix_pmf(P, w), obs), g.tv_distance(g.mix_pmf(P, wm), obs)

    def verdict(s, vals):
        over = sum(t > 0.10 for t in vals)
        if s > max(vals) and over <= 1:
            v = "gate supported"
        elif over >= 3 or s <= max(vals):
            v = "gate uncalibrated (T-203 qualified)"
        else:
            v = "partly calibrated"
        return f"{over}/{len(vals)} years > 0.10; max {max(vals):.5f}; S03 {s:.5f} -> {v}"

    s03_tv, s03_min = fit(rows, s03)
    print(f"S03 TV at EM fit {s03_tv:.5f}; TV minimum {s03_min:.5f}")
    years = sorted({y for (y, _, _) in rows if sum(1 for r in rows if r[0] == y) >= 687})
    tvs, mins = [], []
    for y in years:
        ref = [r for r in rows if r[0] != y]
        held = [n for (yy, _, n) in rows if yy == y]
        t, m = fit(ref, held)
        tvs.append(t)
        mins.append(m)
        left = {c: sum(1 for r in ref if r[1] == c) for c in g.CLANS}
        own = {c: sum(1 for r in rows if r[0] == y and r[1] == c) for c in g.CLANS}
        thin = [f"{c} {left[c]}/{left[c] + own[c]}" for c in g.CLANS if own[c] and left[c] < own[c]]
        print(f"{y}: whole year n={len(held)} TV at EM fit {t:.5f}; TV minimum {m:.5f}; "
              f"clans left with fewer reference rows than held out: {', '.join(thin) or '-'}")
    print("whole-year verdict, EM fit: " + verdict(s03_tv, tvs))
    print("whole-year verdict, TV minimum (post hoc after review): " + verdict(s03_min, mins))

    posthoc_draws(rows, dates, s03, years, s03_tv, verdict, a)


# ---------------------------------------------------------------------------
# POST HOC, AFTER INDEPENDENT REVIEW
# ---------------------------------------------------------------------------

def spread(by_date, n, rnd):
    """n row indices spread as evenly as possible over dates: every date gives up to the
    same cap (the largest cap whose total stays within n); the rest are drawn at random."""
    groups = list(by_date.values())
    if sum(len(x) for x in groups) <= n:
        return [i for x in groups for i in x]
    cap = 0
    while sum(min(len(x), cap + 1) for x in groups) <= n:
        cap += 1
    take, rest = [], []
    for x in groups:
        x = rnd.sample(x, len(x))
        take += x[:cap]
        rest += x[cap:]
    return take + rnd.sample(rest, n - len(take))


def by_date(idx, dates):
    out = {}
    for i in idx:
        out.setdefault(dates[i], []).append(i)
    return out


def pmfs(lens_by_clan):
    return [g.counts_to_pmf(counts(lens_by_clan[c])) for c in g.CLANS
            if len(lens_by_clan.get(c, [])) >= 30]


def em_tv(P, lens):
    obs = counts(lens)
    w = g.em_fit(P, obs, iters=5000, tol=1e-10)
    return g.tv_distance(g.mix_pmf(P, w), obs)


def p_value(P, lens, rnd, B=300):
    """T-203's parametric-bootstrap chi-square p, with T-203's own EM settings."""
    obs = counts(lens)
    pmf = g.mix_pmf(P, g.em_fit(P, obs))
    chi, _ = g.chi_square(pmf, obs)
    cum = list(itertools.accumulate(pmf))
    ge = 0
    for _ in range(B):
        sim = [0] * g.K
        for _ in range(len(lens)):
            sim[min(bisect.bisect_left(cum, rnd.random()), g.K - 1)] += 1
        ge += g.chi_square(g.mix_pmf(P, g.em_fit(P, sim)), sim)[0] >= chi - 1e-9
    return (1 + ge) / (B + 1)


def posthoc_draws(rows, dates, s03, years, s03_tv, verdict, a):
    rnd = random.Random(a.seed)
    lens = [n for (_, _, n) in rows]

    def clan_lens(keep):
        out = {}
        for i, (y, c, n) in enumerate(rows):
            if keep(i):
                out.setdefault(c, []).append(n)
        return out

    print(f"\nPOST HOC AFTER REVIEW: date-spread draws of {N_S03} codas, {a.draws} per year, own sampler "
          f"(stdlib random, seed {a.seed}); TV at EM fit")
    meds, p_share, p_med = {}, {}, {}
    for y in years:
        idx = [i for i, r in enumerate(rows) if r[0] == y]
        P = pmfs(clan_lens(lambda i: rows[i][0] != y))
        groups = by_date(idx, dates)
        tv_y, ps = [], []
        for d in range(a.draws):
            pick = spread(groups, N_S03, rnd)
            sample = [lens[i] for i in pick]
            tv_y.append(em_tv(P, sample))
            if d < a.pdraws:
                ps.append(p_value(P, sample, rnd))
        meds[y] = statistics.median(tv_y)
        p_share[y] = sum(p < 0.01 for p in ps) / len(ps)
        p_med[y] = statistics.median(ps)
        print(f"  {y}: {len(groups):2d} dates; median TV {meds[y]:.5f}; draws > 0.10 "
              f"{sum(t > 0.10 for t in tv_y) / len(tv_y):.3f}; p arm ({len(ps)} draws, 300 sims): "
              f"median p {p_med[y]:.4f}, p < 0.01 in {p_share[y]:.2f}")
    print("  frozen rule on these medians: " + verdict(s03_tv, [meds[y] for y in years]))
    print("  same rule without 1999:       " + verdict(s03_tv, [meds[y] for y in years if y != 1999]))
    P_all = pmfs(clan_lens(lambda i: True))
    print(f"  p arm: median p < 0.01 in {sum(p_med[y] < 0.01 for y in years)}/{len(years)} years; "
          f"S03 p {p_value(P_all, s03, rnd):.4f}")

    print("\nPOST HOC AFTER REVIEW: reference-size control (thin clan reference drawn from the "
          "held-out year itself; test = rest of that year)")
    for y, clan in ((1999, "SI"), (2013, "PALI")):
        base = clan_lens(lambda i: rows[i][0] != y)
        nref = len(base[clan])
        own = [i for i, r in enumerate(rows) if r[0] == y and r[1] == clan]
        tv_c = []
        for _ in range(a.draws):
            chosen = set(rnd.sample(own, nref))
            ref = dict(base)
            ref[clan] = [lens[i] for i in chosen]
            rest = [i for i, r in enumerate(rows) if r[0] == y and i not in chosen]
            pick = spread(by_date(rest, dates), N_S03, rnd)
            tv_c.append(em_tv(pmfs(ref), [lens[i] for i in pick]))
        print(f"  {y}: {clan} reference = {nref} random rows of {y}; median TV {statistics.median(tv_c):.5f}; "
              f"draws > 0.10 {sum(t > 0.10 for t in tv_c) / len(tv_c):.3f}")
    full = clan_lens(lambda i: True)
    tv_s = []
    for _ in range(a.draws):
        ref = dict(full)
        ref["SI"] = rnd.sample(full["SI"], 38)
        tv_s.append(em_tv(pmfs(ref), s03))
    tv_s.sort()
    print(f"  S03 with SI reference thinned to 38 random rows: median TV {statistics.median(tv_s):.5f}; "
          f"lowest {tv_s[0]:.5f}")

    print("\nPOST HOC AFTER REVIEW: S03 against each held-out year's reduced reference (TV at EM fit)")
    red = {y: em_tv(pmfs(clan_lens(lambda i: rows[i][0] != y)), s03) for y in years}
    print("  " + "; ".join(f"without {y} {v:.5f}" for y, v in red.items()))
    print(f"  without 1999, T-203's p: {p_value(pmfs(clan_lens(lambda i: rows[i][0] != 1999)), s03, rnd):.4f}")


if __name__ == "__main__":
    main()
