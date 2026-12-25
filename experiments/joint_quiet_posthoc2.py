"""POST HOC checks after the second independent review of the joint
settling recheck. Nothing here enters the planned verdict.

Usage: python3 -I experiments/joint_quiet_posthoc2.py RETAGGED_CSV S06_DIR

Cues come from @eugeneasib's merged #1112 selector (recount_quiet.select).
Windows are scored with the numpy helpers of joint_quiet_posthoc.py, and
the cue rows are also rebuilt with joint_quiet_recheck.py to compare them.
Adds:
(e) the 51 cue row pairs of joint_quiet_recheck.py equal the merged ones;
(f) reconciliation with #1112's own numbers, one change at a time;
(g) Test 1 Monte Carlo p and verdict recomputed by this second scorer;
(h) pre-window percentile: cues above 0.5 on both, one or neither tag;
(i) 2015-03-31 time clusters (a new cluster after a gap > 600 s, so that
    the +-300 s shift ranges of two clusters do not overlap):
    per cluster, shifts matched for every cue of the cluster (needed for a
    common-shift cluster null), leave one cluster out, and a cluster
    bootstrap of cues with their control rates held fixed;
(j) also matching the [-6,-4) s block (regression to a local baseline);
(k) Test 2 codas with a <= 2 ms pattern match on another tag.
Seed 20261222.
Note added after the maintainer's review (2026-12-22): (k) compares
only with external codas on other tags, not with wearer rows. With them,
164 of the 475 candidates match, not 7; see joint_quiet_posthoc3.py.
Code and output here are unchanged.
"""
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint_quiet_posthoc as ph  # noqa: E402  second scorer (window helpers)
import joint_quiet_recheck as jq  # noqa: E402  first selector (row comparison)
import recount_quiet as rq  # noqa: E402  merged #1112 code by @eugeneasib

SEED = 20261222
DRAWS = 10000
APRIL1 = "2015091"
MARCH19 = "2015078"
MARCH31 = "2015090"
SHIFTS = [d for d in range(-300, 301) if abs(d) >= 10]
GAP = 600


def passes(T, i):
    a, b = ph.pp(T, i)
    return b < 0.8 * a


def within(c, e, factor):
    return c > 0 and e > 0 and abs(math.log(c / e)) <= math.log(factor)


def eqd(by_day, skip=()):
    vals = [np.mean(v) for d, v in sorted(by_day.items()) if d not in skip and len(v)]
    return float(np.mean(vals))


def rates(cues, key, skip=()):
    obs, ctl = defaultdict(list), defaultdict(list)
    for c in cues:
        if c["day"] in skip:
            continue
        obs[c["day"]].append(float(c["hit"]))
        ctl[c["day"]].append(c[key])
    return obs, ctl


def line(label, cues, key, skip=()):
    obs, ctl = rates(cues, key, skip)
    out = []
    for drop in ((), (APRIL1,)):
        o, e = eqd(obs, drop), eqd(ctl, drop)
        out.append("%.4f vs %.4f, gain %+.4f" % (o, e, o - e))
    print("  %-52s all: %s | without 2015-04-01: %s" % (label, out[0], out[1]))


def clusters(cues):
    out, cur, last = [], [], None
    for c in sorted(cues, key=lambda z: z["t"]):
        if last is not None and c["t"] - last > GAP:
            out.append(cur)
            cur = []
        cur.append(c)
        last = c["t"]
    return out + [cur] if cur else out


def gain_no91(groups_by_day):
    gs = []
    for day, groups in groups_by_day.items():
        cs = [c for g in groups for c in g]
        gs.append(np.mean([c["hit"] for c in cs]) - np.mean([c["ctl"] for c in cs]))
    return float(np.mean(gs))


def main(csv_path, folder):
    merged = rq.select(Path(csv_path))
    mine, matched_rows = jq.build_cues(jq.read_codas(csv_path))
    pairs_m = sorted((c[5], c[6]) for c in merged)
    pairs_j = sorted((c["ra"], c["rb"]) for c in mine)
    assert pairs_m == pairs_j, sorted(set(pairs_m) ^ set(pairs_j))
    print("(e) cue row pairs identical in the merged and recheck selectors:", len(pairs_m))

    tr = {t: ph.load(folder, t) for t in rq.HASHES}
    cues = []
    for day, left, right, t, u, i, j in merged:
        A, B = tr[left], tr[right]
        ia, ib = math.ceil(t * 10), math.ceil(u * 10)
        assert ph.ok(A, ia) and ph.ok(B, ib)
        pa, pb = ph.pp(A, ia)[0], ph.pp(B, ib)[0]
        la, lb = ph.blk(A, ia - 60), ph.blk(B, ib - 60)  # [-6,-4) s blocks
        c = dict(day=day, row=i, t=float(t), pa=pa, pb=pb,
                 hit=passes(A, ia) and passes(B, ib),
                 sh12=float(np.mean([passes(A, ia + 120 * s) and passes(B, ib + 120 * s)
                                     for s in (-1, 1)])))
        allv, prea, preb, res, dels = [], [], [], [], set()
        local = {1.25: [], 1.5: []}
        for d in SHIFTS:
            ja, jb = ia + 10 * d, ib + 10 * d
            if not (ph.ok(A, ja) and ph.ok(B, jb)):
                continue
            ca, cb = ph.pp(A, ja)[0], ph.pp(B, jb)[0]
            prea.append(ca)
            preb.append(cb)
            both = passes(A, ja) and passes(B, jb)
            allv.append(both)
            if within(ca, pa, 1.25) and within(cb, pb, 1.25):
                res.append(both)
                dels.add(d)
                for f in local:
                    if within(ph.blk(A, ja - 60), la, f) and within(ph.blk(B, jb - 60), lb, f):
                        local[f].append(both)
        ref = ph.matched(A, ia, pa, 1, (B, ib, pb)) if pa > 0 and pb > 0 else []
        assert len(ref) == len(res) and sum(ref) == sum(res)
        c["unm"] = float(np.mean(allv))
        c["scored"] = len(res) >= 5
        c["res"] = np.array(res, float)
        c["dels"] = dels
        c["ctl"] = float(np.mean(res)) if c["scored"] else None
        for f, v in local.items():
            c["local%s" % f] = float(np.mean(v)) if len(v) >= 5 else None
        for k, arr, pre in (("pcta", prea, pa), ("pctb", preb, pb)):
            arr = np.array(arr)
            c[k] = ((arr < pre).sum() + 0.5 * (arr == pre).sum()) / len(arr)
        cues.append(c)
    scored = [c for c in cues if c["scored"]]
    print("    scored", len(scored), "of", len(cues))

    print("(f) reconciliation with #1112 (cue rate vs control rate, equal-date)")
    line("1. #1112 design: 51 cues, 4 dates, +-12 s", cues, "sh12")
    line("2. same cues, all valid 10-300 s joint shifts", cues, "unm")
    line("3. drop 2015-03-19 (no cue scored): 49 cues", cues, "unm", (MARCH19,))
    line("4. 36 scored cues, all valid 10-300 s shifts", scored, "unm")
    line("5. 36 scored cues, pre-matched (Test 1)", scored, "ctl")
    obs, ctl = rates(scored, "ctl")
    g = {d: np.mean(obs[d]) - np.mean(ctl[d]) for d in obs}
    g[MARCH19] = 0.0
    print("  6. Test 1 with 2015-03-19 entered at zero gain: all %+.4f, without 2015-04-01 %+.4f"
          % (np.mean(list(g.values())), np.mean([v for d, v in g.items() if d != APRIL1])))

    print("(g) Test 1 Monte Carlo recomputed by the second scorer (one matched shift per cue)")
    rng = np.random.default_rng(SEED)
    pick = np.array([c["res"][rng.integers(len(c["res"]), size=DRAWS)] for c in scored])
    days = np.array([c["day"] for c in scored])
    obs, ctl = rates(scored, "ctl")
    verdict = []
    for drop in ((), (APRIL1,)):
        keep = [d for d in sorted(set(days)) if d not in drop]
        draws = np.mean([pick[days == d].mean(axis=0) for d in keep], axis=0)
        o, e = eqd(obs, drop), eqd(ctl, drop)
        p = float((draws >= o - 1e-12).mean())
        verdict.append((o - e, p))
        print("  %s: cue %.4f, control %.4f, gain %.4f; draws 95%% %.4f-%.4f, p %.4f"
              % ("all dates" if not drop else "without 2015-04-01", o, e, o - e,
                 np.quantile(draws, .025), np.quantile(draws, .975), p))
    ok = verdict[0][0] >= .10 and verdict[0][1] <= .05 and verdict[1][0] >= .10
    print("  planned rule applied by the second scorer:", "survives" if ok else "fails")

    print("(h) pre percentile among the same tag's shifted pre values (51 cues)")
    a = np.array([c["pcta"] for c in cues])
    b = np.array([c["pctb"] for c in cues])
    print("  median first tag %.3f, second tag %.3f; above 0.5: first %d, second %d; both %d,"
          " at least one %d, neither %d"
          % (np.median(a), np.median(b), (a > .5).sum(), (b > .5).sum(),
             ((a > .5) & (b > .5)).sum(), ((a > .5) | (b > .5)).sum(),
             ((a <= .5) & (b <= .5)).sum()))

    print("(i) 2015-03-31 time clusters (first-tag seconds, new cluster after > %d s)" % GAP)
    all90 = clusters([c for c in cues if c["day"] == MARCH31])
    print("  all 40 cues:", [(round(k[0]["t"]), round(k[-1]["t"]), len(k)) for k in all90])
    by_day = {d: clusters([c for c in scored if c["day"] == d]) for d in sorted({c["day"] for c in scored})
              if d != APRIL1}
    k90 = by_day[MARCH31]
    print("  30 scored cues: %d clusters" % len(k90))
    for k in k90:
        print("   %6d-%6d s  n %2d  hits %d  cue %.3f  control %.3f  shifts matched for every cue %d"
              % (round(k[0]["t"]), round(k[-1]["t"]), len(k), sum(c["hit"] for c in k),
                 np.mean([c["hit"] for c in k]), np.mean([c["ctl"] for c in k]),
                 len(set.intersection(*[c["dels"] for c in k]))))
    print("  clusters with cue rate above control: %d of %d"
          % (sum(np.mean([c["hit"] for c in k]) > np.mean([c["ctl"] for c in k]) for k in k90), len(k90)))
    print("  2014-04-29 scored cues form %d cluster(s)" % len(by_day["2014119"]))
    loo = []
    for n in range(len(k90)):
        rest = dict(by_day)
        rest[MARCH31] = [k for m, k in enumerate(k90) if m != n]
        loo.append(gain_no91(rest))
    print("  leave one 2015-03-31 cluster out, gain without 2015-04-01: %.4f to %.4f"
          % (min(loo), max(loo)))
    rng = np.random.default_rng(SEED)
    boot = np.empty(DRAWS)
    for r in range(DRAWS):
        res = {d: [ks[m] for m in rng.integers(len(ks), size=len(ks))] for d, ks in by_day.items()}
        boot[r] = gain_no91(res)
    print("  cluster bootstrap within each date (clusters resampled, %d draws), gain without"
          " 2015-04-01: 95%% %.4f-%.4f; draws below 0.10: %.4f; at or below 0: %.4f"
          % (DRAWS, np.quantile(boot, .025), np.quantile(boot, .975),
             (boot < .10).mean(), (boot <= 0).mean()))

    print("(j) also match each tag's [-6,-4) s block (on top of the planned x1.25 pre match)")
    for f in (1.25, 1.5):
        key = "local%s" % f
        sub = [c for c in cues if c[key] is not None]
        o, e = rates(sub, key)
        per = {d: len(v) for d, v in sorted(o.items())}
        if o:
            print("  [-6,-4) within x%.2f: %d cues %s, gain %.4f" % (f, len(sub), per, eqd(o) - eqd(e)))

    print("(k) Test 2 pool: codas with a <= 2 ms match on another tag of the same day")
    codas = jq.read_codas(csv_path)
    ext = defaultdict(list)
    for c in codas:
        if not c.wearer:
            ext[c.day].append(c)

    def dual(c):
        return any(o.tag != c.tag and jq.same_pattern(c, o) for o in ext[c.day])

    eight = [c for c in codas if not c.wearer and c.tag in tr]
    per_tag = defaultdict(list)
    for c in eight:
        if c.row not in matched_rows:
            per_tag[c.tag].append(c)
    n = dict(cand=0, cand_dual=0, taken=0, taken_dual=0)
    for tag in sorted(per_tag):
        last = None
        for c in sorted(per_tag[tag], key=lambda z: z.t):
            dd = dual(c)
            n["cand"] += 1
            n["cand_dual"] += dd
            if last is not None and c.t - last < 8:
                continue
            last = c.t
            n["taken"] += 1
            n["taken_dual"] += dd
    in_matched = sum(c.row in matched_rows for c in eight)
    print("  external codas on the 8 tags %d, of them merged matched rows %d (all dual by"
          " construction: %s)" % (len(eight), in_matched,
                                  all(dual(c) for c in eight if c.row in matched_rows)))
    print("  Test 2 candidates %d, with a match on another tag %d; taken %d, with a match %d"
          % (n["cand"], n["cand_dual"], n["taken"], n["taken_dual"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
