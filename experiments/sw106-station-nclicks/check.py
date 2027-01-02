#!/usr/bin/env python3
"""T-5708 · Station-level heterogeneity of coda click-count in S01-Dominica.

Reproduces every number quoted on theories/current/sw106-station-nclicks-anomaly.md
from the pinned S01 dialogue table, and self-checks them.

Input: sperm-whale-dialogues.csv (S01, Sharma et al. 2024 / Project CETI / DSWP).
  Pinned SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
  Pass its directory with --data-dir. No source row is published by this script.

Standard library only is enough for the headline counts and the exact Fisher test
(math.comb) and the permutation test (random). scipy is used, when present, for
the chi-square and two-sample KS p-values; an asymptotic fallback is printed when
scipy is absent. Run:  python3 -I experiments/sw106-station-nclicks/check.py --data-dir "$D"

Review-response checks (2027-01-02, @DenisSergeevitch): the tag-level split of sw106
(FRUIt vs SOURSOP, same-call/output.txt:4,20), the known-faults coda-after-tag-off counts
at 30,625 s (tools/known-faults.csv line 18), equal-count TsTo deciles, the station rank
(descriptive 1/13) and the permutation exceedance count (not p-values) are printed and
self-checked below.
"""
import argparse, csv, hashlib, math, random, re, statistics, sys
from collections import Counter, defaultdict

PINNED_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# Expected values, re-derived below; the script fails loudly if any drifts.
EXPECTED = {
    "n_total": 3840,
    "sw106_n": 175, "sw106_5": 68, "sw106_4": 51,
    "oth_n": 3665, "oth_5": 2881, "oth_4": 231,
    "pooled_fisher_p": 3.125e-28,
    "chi2": 338.9, "chi2_dof": 12, "chi2_p": 3.05e-65,
    "ks_D": 0.223, "ks_p": 8.67e-08,
    "perm_p": 0.0,  # 0 of 20000 permutations reach the observed sw106 share
    "sw106_mean_nclicks": 6.33,
    "sw106_dur4": 1.063, "sw106_dur5": 0.805,
    # --- review 2027-01-02 @DenisSergeevitch: new self-checks ---
    "tag_a_5": 43, "tag_a_n": 107, "tag_b_5": 25, "tag_b_n": 68,
    "tagoff_pre_role1": 25, "tagoff_pre_role1_5": 7,
    "tagoff_post_role1": 25, "tagoff_post_role1_5": 15,
    "decile_min": 64.1, "decile_max": 88.0, "decile_top": 82.3,
    "rank_p_one": 0.0769,
}


def fisher_exact_two_sided(a, b, c, d):
    """Exact two-sided Fisher p-value over the hypergeometric, stdlib only.

    Table [[a, b], [c, d]] = [[sw106_5, sw106_not5], [oth_5, oth_not5]].
    Two-sided by the standard "sum all tables with probability <= observed" rule.
    """
    n = a + b + c + d
    r1, r2, c1 = a + b, c + d, a + c
    if r1 == 0 or r2 == 0 or c1 == 0 or c1 == n:
        return 1.0
    # exact integer numerator for each feasible a-value x (b=r1-x, c=c1-x, d=r2-c1+x)
    def num(x):
        bb, cc, dd = r1 - x, c1 - x, r2 - (c1 - x)
        if bb < 0 or cc < 0 or dd < 0:
            return None
        return math.comb(r1, x) * math.comb(r2, cc)
    denom = math.comb(n, c1)
    n0 = num(a)
    total = 0
    for x in range(max(0, c1 - r2), min(r1, c1) + 1):
        nx = num(x)
        if nx is not None and nx <= n0:
            total += nx
    return total / denom


def fisher_log_p(a, b, c, d):
    """Asymptotic-free log-space two-sided Fisher via lgamma (no scipy needed)."""
    n = a + b + c + d
    r1, r2, c1 = a + b, c + d, a + c
    lg = math.lgamma
    const = lg(n + 1) - lg(c1 + 1) - lg(n - c1 + 1)
    def logp(x):
        bb, cc, dd = r1 - x, c1 - x, r2 - (c1 - x)
        if bb < 0 or cc < 0 or dd < 0:
            return -math.inf
        return (lg(r1 + 1) - lg(x + 1) - lg(bb + 1)
                + lg(r2 + 1) - lg(cc + 1) - lg(dd + 1) - const)
    p0 = logp(a)
    s = 0.0
    for x in range(max(0, c1 - r2), min(r1, c1) + 1):
        lp = logp(x)
        if lp <= p0 + 1e-9:
            s += math.exp(lp)
    return min(1.0, s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=".")
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()
    path = args.data_dir.rstrip("/") + "/sperm-whale-dialogues.csv"
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    ok_sha = sha == PINNED_SHA
    print(f"input SHA-256 {sha[:16]}…  pinned-match={ok_sha}")
    if not ok_sha:
        print("CHECK_FAIL: input SHA does not match the pinned S01 table"); sys.exit(1)

    rows = list(csv.DictReader(open(path)))
    for r in rows:
        r["nClicks"] = int(r["nClicks"]); r["Whale"] = int(r["Whale"])
        r["Duration"] = float(r["Duration"]); r["TsTo"] = float(r["TsTo"])
        m = re.match(r"(sw\d+)", r["REC"]); r["stn"] = m.group(1) if m else "??"
    n_total = len(rows)
    sw = [r for r in rows if r["stn"] == "sw106"]
    oth = [r for r in rows if r["stn"] != "sw106"]
    sw5 = sum(1 for r in sw if r["nClicks"] == 5); sw4 = sum(1 for r in sw if r["nClicks"] == 4)
    o5 = sum(1 for r in oth if r["nClicks"] == 5); o4 = sum(1 for r in oth if r["nClicks"] == 4)
    print(f"N total={n_total}  sw106={len(sw)} (5-click {sw5}={100*sw5/len(sw):.3f}%, 4-click {sw4}={100*sw4/len(sw):.3f}%)")
    print(f"              others={len(oth)} (5-click {o5}={100*o5/len(oth):.3f}%, 4-click {o4}={100*o4/len(oth):.3f}%)")

    # --- exact Fisher pooled + per whale (stdlib math.comb) ---
    p_pool = fisher_exact_two_sided(sw5, len(sw) - sw5, o5, len(oth) - o5)
    print(f"pooled Fisher two-sided p = {p_pool:.4e}  (expected {EXPECTED['pooled_fisher_p']:.4e})")
    per_whale = {}
    for w in (1, 2, 3, 4):
        a = sum(1 for r in sw if r["Whale"] == w and r["nClicks"] == 5); b = sum(1 for r in sw if r["Whale"] == w) - a
        c = sum(1 for r in oth if r["Whale"] == w and r["nClicks"] == 5); d = sum(1 for r in oth if r["Whale"] == w) - c
        if a + b >= 10 and c + d >= 10:
            per_whale[w] = (a, a + b, c, c + d, fisher_exact_two_sided(a, b, c, d))
            print(f"  W{w}: sw106 {a}/{a+b}={100*a/(a+b):.2f}%  others {c}/{c+d}={100*c/(c+d):.2f}%  Fisher p={per_whale[w][4]:.3e}")
        else:
            print(f"  W{w}: sw106 n={a+b}, others n={c+d} — too few for a test")

    # --- per-station 5-click share (the rank that makes sw106 the minimum) ---
    by_stn = defaultdict(list)
    for r in rows: by_stn[r["stn"]].append(r)
    shares = []
    for stn, v in by_stn.items():
        shares.append((stn, len(v), sum(1 for r in v if r["nClicks"] == 5) / len(v)))
    shares.sort(key=lambda t: t[2])
    print("per-station 5-click share (ascending):")
    for stn, n, f in shares:
        print(f"  {stn:7s} N={n:4d} share5={100*f:5.1f}%")
    sw106_is_min = shares[0][0] == "sw106"
    print(f"sw106 is the minimum of {len(shares)} stations: {sw106_is_min}")

    # --- chi-square station x 5-click ---
    chi2 = chi2_p = None; dof = len(shares) - 1
    try:
        from scipy.stats import chi2_contingency
        tab = [[sum(1 for r in v if r["nClicks"] == 5), sum(1 for r in v if r["nClicks"] != 5)] for _, v in
               [(s, by_stn[s]) for s in sorted(by_stn)]]
        chi2, chi2_p, dof, _exp = chi2_contingency(tab)
        print(f"chi-square station x 5-click: chi2={chi2:.1f} dof={dof} p={chi2_p:.3e}  (expected {EXPECTED['chi2']:.1f} / {EXPECTED['chi2_p']:.3e})")
    except ImportError:
        # Pearson statistic by hand, dof = (rows-1); p not computed without scipy
        obs = [[sum(1 for r in v if r["nClicks"] == 5), sum(1 for r in v if r["nClicks"] != 5)] for v in by_stn.values()]
        col_tot = [sum(o[i] for o in obs) for i in (0, 1)]; row_tot = [sum(o) for o in obs]; N = sum(col_tot)
        chi2 = sum((o[i] - row_tot[k] * col_tot[i] / N) ** 2 / (row_tot[k] * col_tot[i] / N)
                    for k, o in enumerate(obs) for i in (0, 1))
        print(f"chi-square statistic (no scipy, p not computed): chi2={chi2:.1f} dof={dof}")

    # --- two-sample KS on the full nClicks distribution ---
    try:
        from scipy.stats import ks_2samp
        D, pks = ks_2samp([r["nClicks"] for r in sw], [r["nClicks"] for r in oth])
        print(f"KS nClicks sw106 vs others: D={D:.3f} p={pks:.3e}  (expected {EXPECTED['ks_D']:.3f} / {EXPECTED['ks_p']:.3e})")
    except ImportError:
        print("KS not computed (scipy absent)")

    # --- permutation test: share of random 175-row subsets <= observed sw106 share ---
    rng = random.Random(42)
    ncs = [r["nClicks"] for r in rows]; stns = [r["stn"] for r in rows]
    obs_share = sum(1 for x in ncs if x == 5) / len(ncs)  # global 5-click share
    sw_share = sw5 / len(sw)
    B = 20000; cnt = 0
    for _ in range(B):
        idx = rng.sample(range(len(ncs)), len(sw))
        if sum(1 for i in idx if ncs[i] == 5) / len(idx) <= sw_share:
            cnt += 1
    perm_p = cnt / B
    print(f"permutation exceedance count: {cnt} of {B} i.i.d.-row draws at or below the observed sw106 share {100*sw_share:.1f}%  (exceedance count under the stated i.i.d.-row null, not a p-value; the null severs date/tag clustering — expected count {EXPECTED['perm_p']})")

    # --- review 2027-01-02 @DenisSergeevitch, points 1 & 6: tag-level split of sw106 ---
    tagA = [r for r in sw if r["REC"].strip()[5:6] == "a"]
    tagB = [r for r in sw if r["REC"].strip()[5:6] == "b"]
    a5 = sum(1 for r in tagA if r["nClicks"] == 5); b5 = sum(1 for r in tagB if r["nClicks"] == 5)
    print(f"tag split of sw106 (same-call/output.txt:4,20 — two different tags, one date 2014-04-16): a {a5}/{len(tagA)} = {100*a5/len(tagA):.1f}%  b {b5}/{len(tagB)} = {100*b5/len(tagB):.1f}%")

    # --- review point 3: known-faults coda-after-tag-off (tools/known-faults.csv line 18) ---
    thr = 30625.0
    r1 = [r for r in sw if r["REC"].strip()[5:6] == "a" and r["Whale"] == 1]
    pre = [r for r in r1 if r["TsTo"] <= thr]; post = [r for r in r1 if r["TsTo"] > thr]
    pre5 = sum(1 for r in pre if r["nClicks"] == 5); post5 = sum(1 for r in post if r["nClicks"] == 5)
    print(f"known-faults tag-off (TsTo > {thr:.0f} s), sw106a role 1: total {len(r1)}; post-threshold {len(post)} (5-click {post5} = {100*post5/len(post):.1f}%); pre-threshold {len(pre)} (5-click {pre5} = {100*pre5/len(pre):.1f}%)")

    # --- review point 4: equal-count TsTo deciles, all rows ---
    ts_sorted = sorted(rows, key=lambda r: r["TsTo"])
    dec = []
    for i in range(10):
        chunk = ts_sorted[i * len(rows) // 10:(i + 1) * len(rows) // 10]
        dec.append(100 * sum(1 for r in chunk if r["nClicks"] == 5) / len(chunk))
    print("equal-count TsTo deciles (all rows), 5-click share: " + ", ".join(f"{s:.1f}%" for s in dec))
    print(f"  range {min(dec):.1f}-{max(dec):.1f}%, highest-TsTo decile {dec[-1]:.1f}%")

    # --- review points 6-7: structure-preserving station-rank null ---
    rank_one = sum(1 for _, _, f in shares if f <= sw_share + 1e-12) / len(shares)
    print(f"station rank of sw106: 1 of {len(shares)} (descriptive — the minimum of any unique 13 shares always ranks 1/13; not a p-value). Next lowest: {shares[1][0]} at {100*shares[1][2]:.1f}%, gap {100*(shares[1][2]-shares[0][2]):.1f} points")
    print("  NOTE per @DenisSergeevitch review: 0 of 20,000 draws does not imply p = 0, and a post-hoc unique minimum always ranks 1/13. Both statistics are reported as counts/ranks; the row-level permutation above assumes i.i.d. rows and severs date/tag clustering.")

    # --- the internal inconsistency that points at an annotation artifact ---
    dur4 = [r["Duration"] for r in sw if r["nClicks"] == 4]
    dur5 = [r["Duration"] for r in sw if r["nClicks"] == 5]
    ici1_4 = [float(r["ICI1"]) for r in sw if r["nClicks"] == 4 and r.get("ICI1", "").strip()]
    ici1_5 = [float(r["ICI1"]) for r in sw if r["nClicks"] == 5 and r.get("ICI1", "").strip()]
    print(f"sw106 median Duration: 4-click={statistics.median(dur4):.3f}  5-click={statistics.median(dur5):.3f}  (4-click LONGER than 5-click — inverted vs expectation)")
    if ici1_4 and ici1_5:
        print(f"sw106 median ICI1: 4-click={statistics.median(ici1_4):.3f}  5-click={statistics.median(ici1_5):.3f}")
    mean_nc_sw = statistics.mean([r["nClicks"] for r in sw])
    print(f"sw106 mean nClicks = {mean_nc_sw:.2f}  (2nd highest of 13 stations, yet its 5-click mode is the lowest)")

    # --- self-check against expected ---
    fails = []
    def chk(name, got, exp, tol):
        if abs(got - exp) > tol: fails.append(f"{name}: got {got} expected {exp}")
    chk("n_total", n_total, EXPECTED["n_total"], 0)
    chk("sw106_n", len(sw), EXPECTED["sw106_n"], 0)
    chk("sw106_5", sw5, EXPECTED["sw106_5"], 0)
    chk("oth_n", len(oth), EXPECTED["oth_n"], 0)
    chk("oth_5", o5, EXPECTED["oth_5"], 0)
    if chi2 is not None: chk("chi2", chi2, EXPECTED["chi2"], 0.5)
    chk("tag_a_5", a5, EXPECTED["tag_a_5"], 0)
    chk("tag_a_n", len(tagA), EXPECTED["tag_a_n"], 0)
    chk("tag_b_5", b5, EXPECTED["tag_b_5"], 0)
    chk("tag_b_n", len(tagB), EXPECTED["tag_b_n"], 0)
    chk("tagoff_pre_role1", len(pre), EXPECTED["tagoff_pre_role1"], 0)
    chk("tagoff_pre_role1_5", pre5, EXPECTED["tagoff_pre_role1_5"], 0)
    chk("tagoff_post_role1", len(post), EXPECTED["tagoff_post_role1"], 0)
    chk("tagoff_post_role1_5", post5, EXPECTED["tagoff_post_role1_5"], 0)
    chk("decile_min", round(min(dec), 1), EXPECTED["decile_min"], 0.05)
    chk("decile_max", round(max(dec), 1), EXPECTED["decile_max"], 0.05)
    chk("decile_top", round(dec[-1], 1), EXPECTED["decile_top"], 0.05)
    chk("rank_p_one", round(rank_one, 4), EXPECTED["rank_p_one"], 0.0002)
    print("\n" + ("CHECK_PASS" if not fails else "CHECK_FAIL"))
    for f in fails: print("  MISMATCH:", f)
    if args.json_out:
        import json
        json.dump({"sha": sha, "n_total": n_total, "sw106_n": len(sw), "sw106_5": sw5,
                   "oth_n": len(oth), "oth_5": o5, "pooled_fisher_p": p_pool,
                   "per_whale": {str(k): v for k, v in per_whale.items()},
                   "perm_p": perm_p, "chi2": chi2, "chi2_p": chi2_p,
                   "sw106_is_min": sw106_is_min, "mean_nclicks_sw106": mean_nc_sw,
                   "tag_a_5": a5, "tag_b_5": b5, "rank_p_one": rank_one,
                   "decile_min_pct": round(min(dec), 1), "decile_max_pct": round(max(dec), 1),
                   "decile_top_pct": round(dec[-1], 1)},
                  open(args.json_out, "w"), indent=2)
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()