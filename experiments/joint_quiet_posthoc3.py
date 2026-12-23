"""POST HOC after the maintainer's review of #1179. Nothing here enters
the planned verdict.

Usage: python3 -I experiments/joint_quiet_posthoc3.py RETAGGED_CSV S06_DIR

The maintainer, @DenisSergeevitch, found that checks (d) and (k)
compared each external coda only with other external codas. They missed
codas that another tag logged as its own wearer's (Whale 1, Focal 1).
Example: row 2315 on 090b and wearer row 2030 on 090a.

Rule here: a coda is "logged on another tag" when a coda on a different
tag of the same date, wearer or external, has the same number of clicks
and every inter-click interval within 2 ms (joint_quiet_recheck
.same_pattern). There is no time condition, as in (d) and (k). Every tag
of the date in the CSV counts, including 078a, which has no pitch trace
here. Clock offsets are only reported, in (l).

(l) recount of (k) with wearer rows: Test 2 candidates and taken codas
    with a match on another tag; partner roles; clock offset of each
    match against the tag pair's median offset over all cross-tag
    matches of the two tags;
(m) (d) rerun: the original (d) is reproduced first (asserted), then the
    same scoring on the pool that also excludes matches to wearer rows;
    the 237 codas scored in (d) that match a wearer row elsewhere;
    a sensitivity that excludes only matches within 0.1 s of the pair's
    median clock offset;
(n) descriptive only: the same scoring on the excluded candidates
    (codas also logged on another tag), and the 2015-03-31 comparison
    with check (c) of joint_quiet_posthoc.py.
Window scoring uses the helpers of joint_quiet_posthoc.py (ok, pp,
matched), exactly as (d) did. No random draws.
"""
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint_quiet_posthoc as ph  # noqa: E402  second scorer (window helpers)
import joint_quiet_recheck as jq  # noqa: E402  reader, pattern match, matched rows
import recount_quiet as rq  # noqa: E402  merged #1112 code by @eugeneasib (hashes)

MARCH31 = "2015090"
OFFSET_TOL = 0.1  # s, the tolerance of the merged alignment rule (there a local median)


def eqd(by_day):
    return float(np.mean([np.mean(v) for d, v in sorted(by_day.items()) if v]))


def score(pool, tr, exclude):
    """(d)'s loop: drop excluded codas, then 8 s spacing per tag, then score."""
    obs, ctl, cnt, scored_rows = defaultdict(list), defaultdict(list), defaultdict(int), []
    per_tag = defaultdict(list)
    for c in pool:
        per_tag[c.tag].append(c)
    for tag in sorted(per_tag):
        T, last = tr[tag], None
        for c in sorted(per_tag[tag], key=lambda z: z.t):
            cnt["all"] += 1
            if exclude(c):
                cnt["excluded"] += 1
                continue
            if last is not None and c.t - last < 8:
                continue
            last = c.t
            cnt["taken"] += 1
            i = math.ceil(float(c.t) * 10)
            if not ph.ok(T, i):
                cnt["invalid"] += 1
                continue
            a, b = ph.pp(T, i)
            m = ph.matched(T, i, a, 1) if a > 0 else []
            if len(m) < 5:
                cnt["abstain"] += 1
                continue
            cnt["scored"] += 1
            obs[c.day].append(float(b < 0.8 * a))
            ctl[c.day].append(float(np.mean(m)))
            scored_rows.append(c.row)
    return obs, ctl, dict(cnt), scored_rows


def show(label, res):
    obs, ctl, cnt, _ = res
    per = {d: (len(obs[d]), round(float(np.mean(obs[d])), 3), round(float(np.mean(ctl[d])), 3))
           for d in sorted(obs)}
    gains = {d: round(float(np.mean(obs[d]) - np.mean(ctl[d])), 5) for d in sorted(obs)}
    print("  %s" % label)
    print("   counts", cnt)
    print("   per date (n, cue rate, matched control)", per)
    print("   equal-date %.4f vs %.4f, gain %+.4f; per-date gains %s"
          % (eqd(obs), eqd(ctl), eqd(obs) - eqd(ctl), gains))
    return eqd(obs) - eqd(ctl)


def main(csv_path, folder):
    codas = jq.read_codas(csv_path)
    cues, matched_rows = jq.build_cues(codas)
    assert len(cues) == 51 and len(matched_rows) == 222
    tr = {t: ph.load(folder, t) for t in rq.HASHES}
    by_day = defaultdict(list)
    for c in codas:
        by_day[c.day].append(c)

    def partners(c, wearer=True):
        return [o for o in by_day[c.day] if o.tag != c.tag and (wearer or not o.wearer)
                and jq.same_pattern(c, o)]

    def signed(c, o):  # clock offset, first tag minus second tag in name order
        return float(c.t - o.t) if c.tag < o.tag else float(o.t - c.t)

    pair_off = defaultdict(list)
    for day, lst in by_day.items():
        for x in lst:
            for o in lst:
                if x.tag < o.tag and jq.same_pattern(x, o):
                    pair_off[(x.tag, o.tag)].append(signed(x, o))
    pair_med = {k: median(v) for k, v in pair_off.items()}

    def consistent(c, o):
        return abs(signed(c, o) - pair_med[tuple(sorted((c.tag, o.tag)))]) <= OFFSET_TOL

    eight = [c for c in codas if not c.wearer and c.tag in tr]
    cand = [c for c in eight if c.row not in matched_rows]

    print("(l) recount of (k) with wearer rows (<= 2 ms on every interval, any coda on"
          " another tag of the same date)")
    ex = {c.row: (c, partners(c)) for c in eight}
    n = defaultdict(int)
    for c in cand:
        p = ex[c.row][1]
        if not p:
            continue
        n["any"] += 1
        has_w, has_e = any(o.wearer for o in p), any(not o.wearer for o in p)
        n["external only"] += has_e and not has_w
        n["wearer only"] += has_w and not has_e
        n["both"] += has_w and has_e
        n["offset within %.1f s" % OFFSET_TOL] += any(consistent(c, o) for o in p)
    print("  Test 2 candidates %d; with a match on another tag %d (partners external only %d,"
          " wearer only %d, both %d); with a match within %.1f s of the pair's median clock"
          " offset %d" % (len(cand), n["any"], n["external only"], n["wearer only"], n["both"],
                          OFFSET_TOL, n["offset within %.1f s" % OFFSET_TOL]))
    taken, taken_dual, last_by_tag = 0, 0, {}
    for c in sorted(cand, key=lambda z: (z.tag, z.t)):
        last = last_by_tag.get(c.tag)
        if last is not None and c.t - last < 8:
            continue
        last_by_tag[c.tag] = c.t
        taken += 1
        taken_dual += bool(ex[c.row][1])
    print("  Test 2 taken (8 s spacing over all candidates) %d; with a match %d" % (taken, taken_dual))
    print("  matched rows %d of %d on the eight tags all have an external match: %s"
          % (sum(c.row in matched_rows for c in eight), len(eight),
             all(partners(c, False) for c in eight if c.row in matched_rows)))
    print("  median clock offset per tag pair over all cross-tag matches (s, n):",
          {"%s-%s" % k: (round(pair_med[k], 2), len(pair_off[k])) for k in sorted(pair_med)})
    dev = []
    for c in cand:
        p = ex[c.row][1]
        if p:
            dev.append(min(abs(signed(c, o) - pair_med[tuple(sorted((c.tag, o.tag)))]) for o in p))
    dev = np.array(dev)
    print("  closest-partner deviation from that median: <= 0.01 s %d, <= 0.05 s %d,"
          " <= 0.1 s %d, > 0.1 s %d; largest within 0.1 s: %.3f s"
          % ((dev <= .01).sum(), (dev <= .05).sum(), (dev <= .1).sum(), (dev > .1).sum(),
             dev[dev <= .1].max()))
    print("  matches off the median offset (row, tag, intervals, deviation s):",
          [(c.row, c.tag, len(c.ici), round(min(abs(signed(c, o) - pair_med[tuple(sorted((c.tag, o.tag)))])
                                                for o in ex[c.row][1]), 1))
           for c in cand if ex[c.row][1] and not any(consistent(c, o) for o in ex[c.row][1])])
    rows = {c.row: c for c in codas}
    a, b = rows[2315], rows[2030]
    print("  example: row %d (%s, wearer %s) vs row %d (%s, wearer %s): same pattern %s,"
          " largest interval difference %.3f ms, time on %s minus time on %s %.3f s"
          % (a.row, a.tag, a.wearer, b.row, b.tag, b.wearer, jq.same_pattern(a, b),
             1000 * float(max(abs(x - y) for x, y in zip(a.ici, b.ici))), a.tag, b.tag,
             float(a.t - b.t)))

    print("(m) (d) rerun")
    old = score(eight, tr, lambda c: bool(partners(c, False)))
    g_old = show("original (d): exclude only matches to external codas", old)
    assert old[2]["scored"] == 237 and old[2]["excluded"] == 226 and round(g_old, 4) == 0.0452
    w_in_d = [r for r in old[3] if any(o.wearer for o in ex[r][1])]
    print("  of the %d codas scored in (d), %d match a wearer row on another tag"
          % (len(old[3]), len(w_in_d)))
    by90 = sum(rows[r].day == MARCH31 for r in w_in_d)
    print("   of them on 2015-03-31: %d of %d scored there" % (by90, len(old[0][MARCH31])))
    new = score(eight, tr, lambda c: bool(ex[c.row][1]))
    print("  corrected pool: %d candidates after removing all codas with a match"
          % (new[2]["all"] - new[2]["excluded"]))
    g_new = show("corrected (d): also exclude matches to wearer rows", new)
    off = score(eight, tr, lambda c: any(consistent(c, o) for o in ex[c.row][1]))
    show("sensitivity: exclude only matches within %.1f s of the pair's median offset" % OFFSET_TOL, off)

    print("(n) descriptive only")
    dual = [c for c in cand if ex[c.row][1]]
    dres = score(dual, tr, lambda c: False)
    show("the %d Test 2 candidates that do match a coda on another tag (same scoring)" % len(dual), dres)
    o90, c90 = new[0][MARCH31], new[1][MARCH31]
    print("  2015-03-31: corrected (d) %.3f vs %.3f, gain %+.4f (n %d); quoted from check (c)"
          " of joint_quiet_posthoc.py, not recomputed here: at the joint cues 0.488 vs 0.406,"
          " +0.082 (80 tag-cues)"
          % (np.mean(o90), np.mean(c90), np.mean(o90) - np.mean(c90), len(o90)))
    print("  equal-date gain: original (d) %+.4f, corrected (d) %+.4f" % (g_old, g_new))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
