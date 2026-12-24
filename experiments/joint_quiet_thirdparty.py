"""Separate recount of the third-party joint-settling diagnostics posted on #1179.

Usage: python3 -I experiments/joint_quiet_thirdparty.py RETAGGED_CSV S06_DIR

Post hoc, after #1179 was opened. The checks are @abarsegov's, posted on #1179:
https://github.com/abarsegov/whales2human/blob/dc4c8b78b4813cad33b8c836eb30e5226942fa26/experiments/joint-mirror-results.md

Specification: the third party's write-up and plans only (joint-mirror-results.md,
joint-mirror-plan.md, joint-pairing-plan.md, joint-shifts-plan.md). Their code was
not read or run. Cues come from the merged #1112 selector (recount_quiet.select);
traces, release stops, breaks, window validity (jq.Trace.valid) and the 2 s block
sums (jq.Trace.block) come from joint_quiet_recheck.Trace. Their replay also runs on
joint_quiet_recheck.py and recount_quiet.py, sharing at least the selector and the
trace loader, so the agreement checks mainly what is built on these parts. Written
here: sides, pairing, clusters, shifts and weighting.

PLAN (written before computing anything new)
--------------------------------------------
This plan sits in this docstring and was committed together with the code and its
output, so the commit history does not show that it predates the computation.

Definitions
* Cue: one of the 51 merged cues; first tag = the alphabetically first tag of the
  pair (rq.select's `left`, e.g. 119a, 078b, 090a, 091a), second tag = `right`.
* Onset sample: ceil(10 * TsTo) per tag, computed in Decimal (as rq.flags). The
  float version used in joint_quiet_recheck.onset is compared and differences
  reported.
* Block at sample s: sum of the 19 absolute increments of samples s..s+19
  (jq.Trace.block). L = block(i-60) = [-6,-4) s, C = block(i-20) = [-2,0),
  R = block(i+20) = [2,4).
* Side pass on one tag: R < 0.8 C (later) or L < 0.8 C (earlier). Joint side pass
  H(R), H(L): both tags pass.
* Window validity (#1179 "parent validity"): jq.Trace.valid, i.e. samples
  [i-141, i+161) inside the trace, before release stop minus 30 s, not across the
  trace break and all finite. Checked per tag at each (shifted) onset.
* Equal dates: mean over dates of the per-date value. Pooled: mean over cues.
  April 1 (2015091, one cue) is excluded from the primary rows.
* Item 2 controls: for every integer shift 10..300 s in either direction where both
  tags are valid, keep it if both C levels are within x1.25 (|log ratio| <=
  log 1.25, both > 0) of the cue's C on the same tag; >= 5 kept shifts and both cue
  C > 0 needed. Per cue excess = H(side) at cue - mean H(side) over kept shifts.
  Note: our Test 1 "pre" = block(i-20) = C and "post" = block(i+20) = R, so the
  later-side excess here is the same quantity as Test 1's gain (checked below).
* Clusters: within each date, cues sorted by first-tag onset time (seconds), a new
  cluster after a gap > 600 s (posthoc2 (i) definition), recomputed within each
  sample. Alternatives tried if sizes do not match 8 / 2 / 7,14,12,6,+1: gap >= 600,
  gap on the second tag, whole date.
* Item 3 pairing, within a cluster of n cues with tag-A pass a_i and tag-B pass b_i
  (each from that tag's own three blocks at its own event):
  same = sum a_i b_i / n; different = (sum a * sum b - sum a_i b_i) / (n(n-1));
  product = sum a * sum b / n^2. Excluded: April 1 and clusters with n < 2.
  Date value = n-weighted mean over the date's clusters; then equal dates or pooled.
  E = same_R - diff_R; D = E_R - E_L. Exact rationals (fractions) so ties are exact.
  Cyclic-shift check: mean over k=1..n-1 of mean_i a_i b_{(i+k) mod n} == different.
* Item 4: for each s in {-300..-10, 10..300}, add 10 s samples to every cue's onset
  on both tags, keep cluster membership; shift valid if every panel cue is valid on
  both tags (primary: the 49 panel cues; alternative: all 51 cues). Count shifts with
  statistic >= observed (ties count against). Report means, middle 90 % (5th and
  95th empirical quantiles, two conventions) and the subsets in their table.

Ambiguities and choices
* "earlier"/"later" shifts in item 4: earlier = negative s (clock moved back), later
  = positive s. Will report which reading gives 291/145.
* "valid ... on every cue": primary = the 49 panel cues; the 51-cue variant reported.
* Item 1 offsets: the nine (tag A, tag B) onset offsets in {-1,0,+1} samples,
  validity checked at the unshifted onset (as rq.flags does).
* Middle 90 %: their shift plan says "empirical order statistics" but not which
  ones; two conventions printed, no tuning. (Corrected after review: this line first
  said the convention was not stated.)

Added after the first run (post hoc, recorded here; items 1-4 had all matched by
then): a third middle-90 % convention (k-th smallest and k-th largest,
k = ceil(0.05 n)); diagnostics of what drives the tail counts; and an extra check
outside the four requested items: cluster-unit shifts with no annotated start (any
CSV row on that tag, all click counts and roles, TsTo) inside any shifted [-6,+4) s
window on the same tag's clock. Window first anchored at the exact onset; then the
variants no-validity, closed window and window anchored at the rounded-up onset
sample (the last one reproduces their counts; the others are off by 1 in two clusters).

Added after an independent review (post hoc): the count of shifted cue windows that
contain an annotated start; and the printed note "rounding of x.xx5 explains a 0.01
difference" after each shift mean was removed. It was wrong for E: the exact mean
2.06503 rounds to 2.07, against their 2.06.
"""
import math
import statistics
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint_quiet_recheck as jq  # noqa: E402  trace loader, validity, block sums
import recount_quiet as rq  # noqa: E402  merged #1112 selector by @eugeneasib

APRIL1, MARCH19, MARCH31, APRIL29 = "2015091", "2015078", "2015090", "2014119"
SHIFTS = [d for d in range(-300, 301) if abs(d) >= 10]
FACTOR = math.log(1.25)
GAP = 600
TR = {}
MARGINS = []  # relative distance of every scored comparison from its 0.8 threshold


class Cue:
    def __init__(self, day, ta, tb, t, u, ra, rb):
        self.day, self.ta, self.tb, self.t, self.u, self.ra, self.rb = day, ta, tb, t, u, ra, rb
        self.ia = math.ceil(t * 10)          # Decimal arithmetic, exact
        self.ib = math.ceil(u * 10)


def blocks(tag, i):
    T = TR[tag]
    return T.block(i - 60), T.block(i - 20), T.block(i + 20)


def passes(x, c, track=True):
    if track and c > 0:
        MARGINS.append(abs(x - 0.8 * c) / c)
    return x < 0.8 * c


def flags(c, s=0, off=(0, 0), check=True, track=True):
    """(aR, bR, aL, bL) at shift s seconds, or None if a window is invalid."""
    ja, jb = c.ia + 10 * s, c.ib + 10 * s
    if check and not (TR[c.ta].valid(ja) and TR[c.tb].valid(jb)):
        return None
    La, Ca, Ra = blocks(c.ta, ja + off[0])
    Lb, Cb, Rb = blocks(c.tb, jb + off[1])
    return (passes(Ra, Ca, track), passes(Rb, Cb, track),
            passes(La, Ca, track), passes(Lb, Cb, track))


def eqd(by_day, skip=(), only=None):
    vals = [statistics.mean(v) if isinstance(v, list) else v
            for d, v in sorted(by_day.items())
            if d not in skip and (only is None or d in only) and (not isinstance(v, list) or v)]
    return sum(vals, F(0)) / len(vals) if isinstance(vals[0], F) else statistics.mean(vals)


def pct(x):
    return "%+.2f" % (100 * float(x))


def show(label, claimed, ours, tol=0.005):
    """Print claimed vs ours; values in percentage points or counts."""
    if isinstance(claimed, str):
        tag = "MATCH" if claimed == ours else "DIFF"
    else:
        tag = "MATCH" if abs(claimed - ours) <= tol + 1e-9 else (
            "CLOSE" if abs(claimed - ours) <= 0.1 else "DIFF")
    print("  %-58s claimed %-18s ours %-18s %s" % (label, claimed, ours, tag))


def split(cues, key="t", gap=GAP, strict=True):
    out, cur, last = [], [], None
    for c in sorted(cues, key=lambda z: getattr(z, key)):
        v = getattr(c, key)
        if last is not None and ((v - last > gap) if strict else (v - last >= gap)):
            out.append(cur)
            cur = []
        cur.append(c)
        last = v
    return out + [cur] if cur else out


def clusters_by_day(cues, **kw):
    days = defaultdict(list)
    for c in cues:
        days[c.day].append(c)
    return {d: split(v, **kw) for d, v in sorted(days.items())}


# ---------------------------------------------------------------- item 1
def mirror_counts(cues, off=(0, 0)):
    per = defaultdict(lambda: [0, 0, 0, 0])   # later-only, earlier-only, both, neither
    for c in cues:
        aR, bR, aL, bL = flags(c, off=off, track=off == (0, 0))
        hR, hL = aR and bR, aL and bL
        per[c.day][0 if hR and not hL else 1 if hL and not hR else 2 if hR else 3] += 1
    return per


def mirror_rates(per):
    later = {d: F(v[0] + v[2], sum(v)) for d, v in per.items()}
    earlier = {d: F(v[1] + v[2], sum(v)) for d, v in per.items()}
    return later, earlier


def item1(cues):
    print("\n== Item 1: reflection with C as fixed reference (all 51 cues) ==")
    per = mirror_counts(cues)
    tot = [sum(v[k] for v in per.values()) for k in range(4)]
    show("later-only/earlier-only/both/neither, all", "12/4/5/30", "/".join(map(str, tot)))
    claimed = {APRIL29: "2/0/1/5", MARCH19: "0/0/0/2", MARCH31: "9/4/4/23", APRIL1: "1/0/0/0"}
    for d in sorted(per):
        show("  date %s" % d, claimed[d], "/".join(map(str, per[d])))
    later, earlier = mirror_rates(per)
    lo, eo = eqd(later, (APRIL1,)), eqd(earlier, (APRIL1,))
    show("equal dates w/o Apr 1: later %", 23.33, round(100 * float(lo), 2))
    show("equal dates w/o Apr 1: earlier %", 10.83, round(100 * float(eo), 2))
    show("equal dates w/o Apr 1: difference pp", 12.50, round(100 * float(lo - eo), 2))
    no91 = [c for c in cues if c.day != APRIL1]
    pl = F(sum(v[0] + v[2] for d, v in per.items() if d != APRIL1), len(no91))
    pe = F(sum(v[1] + v[2] for d, v in per.items() if d != APRIL1), len(no91))
    show("pooled w/o Apr 1: difference pp", 14.00, round(100 * float(pl - pe), 2))
    show("pooled all 51: difference pp", 15.69, round(100 * float(F(tot[0] - tot[1], 51)), 2))
    show("equal dates with Apr 1: difference pp", 34.38, round(100 * float(eqd(later) - eqd(earlier)), 2))

    # counterchecks
    prior = sum(1 for c in cues if _prior(c))
    show("#1112 prior C<0.8L both tags, hits", 9, prior)
    show("reflected earlier L<0.8C both tags, hits", 9, tot[1] + tot[2])
    lat = [c for c in cues if (lambda f: f[0] and f[1])(flags(c, track=False))]
    rl = sum(1 for c in lat if _rl(c))
    show("later hits (of 17) with R<0.8L on both", 10, rl)
    show("later hits with both declining L->C (C<L on both)", 3, sum(1 for c in lat if _decl(c)))
    tf = defaultdict(list)
    for c in no91:
        tf[c.day].append(F(int(_both_lt(c, "R", "L")) - int(_both_lt(c, "L", "R"))))
    show("threshold-free both R<L minus both L<R, eq dates w/o Apr 1", 2.50, round(100 * float(eqd(tf)), 2))

    # nine offsets
    vals = []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            lt, et = mirror_rates(mirror_counts(cues, (x, y)))
            vals.append(100 * float(eqd(lt, (APRIL1,)) - eqd(et, (APRIL1,))))
    show("nine +-1 sample offsets, min (pp)", 8.33, round(min(vals), 2))
    show("nine +-1 sample offsets, max (pp)", 13.33, round(max(vals), 2))
    print("  offsets below 10 pp: %d (claimed 3); all positive: %s" % (sum(v < 10 for v in vals), all(v > 0 for v in vals)))

    # clusters without April 1
    kb = clusters_by_day(no91)
    ks = [(d, k) for d, kk in kb.items() for k in kk]
    print("  clusters w/o Apr 1 (first-tag gap > 600 s):", [(d, len(k)) for d, k in ks])
    diffs = [F(sum(_hR(c) for c in k) - sum(_hL(c) for c in k), len(k)) for d, k in ks]
    show("clusters favouring later (of 7)", "5", str(sum(x > 0 for x in diffs)))
    eqc = eqd({d: sum((F(sum(_hR(c) - _hL(c) for c in k), len(k)) for k in kk), F(0)) / len(kk)
               for d, kk in kb.items()})
    show("equal clusters within date, pp", 17.54, round(100 * float(eqc), 2))
    loo = []
    for n in range(len(ks)):
        rest = defaultdict(list)
        for m, (d, k) in enumerate(ks):
            if m != n:
                rest[d] += k
        if len(rest) < len(kb):
            continue
        loo.append(100 * float(eqd({d: F(sum(_hR(c) - _hL(c) for c in v), len(v)) for d, v in rest.items()})))
    show("leave one cluster out (dates kept), min", 11.75, round(min(loo), 2))
    show("leave one cluster out (dates kept), max", 13.46, round(max(loo), 2))
    print("  deletions keeping all dates: %d (claimed 5)" % len(loo))


def _b(c, tag_i):
    return blocks(c.ta, c.ia) if tag_i == 0 else blocks(c.tb, c.ib)


def _prior(c):
    return all(C < 0.8 * L for L, C, R in (_b(c, 0), _b(c, 1)))


def _rl(c):
    return all(R < 0.8 * L for L, C, R in (_b(c, 0), _b(c, 1)))


def _decl(c):
    return all(C < L for L, C, R in (_b(c, 0), _b(c, 1)))


def _both_lt(c, x, y):
    ix = {"L": 0, "R": 2}
    return all(b[ix[x]] < b[ix[y]] for b in (_b(c, 0), _b(c, 1)))


def _hR(c):
    f = flags(c, track=False)
    return int(f[0] and f[1])


def _hL(c):
    f = flags(c, track=False)
    return int(f[2] and f[3])


# ---------------------------------------------------------------- item 2
def matched_controls(c):
    """Per-cue (hR, hL, mean ctl R, mean ctl L, n kept) or None if unsupported."""
    La, Ca, Ra = blocks(c.ta, c.ia)
    Lb, Cb, Rb = blocks(c.tb, c.ib)
    kr, kl = [], []
    for s in SHIFTS:
        ja, jb = c.ia + 10 * s, c.ib + 10 * s
        if not (TR[c.ta].valid(ja) and TR[c.tb].valid(jb)):
            continue
        la, ca, ra = blocks(c.ta, ja)
        lb, cb, rb = blocks(c.tb, jb)
        if not (Ca > 0 and Cb > 0 and ca > 0 and cb > 0 and abs(math.log(ca / Ca)) <= FACTOR
                and abs(math.log(cb / Cb)) <= FACTOR):
            continue
        kr.append(int(ra < 0.8 * ca and rb < 0.8 * cb))
        kl.append(int(la < 0.8 * ca and lb < 0.8 * cb))
    if len(kr) < 5 or Ca <= 0 or Cb <= 0:
        return None
    hR = int(Ra < 0.8 * Ca and Rb < 0.8 * Cb)
    hL = int(La < 0.8 * Ca and Lb < 0.8 * Cb)
    return hR, hL, F(sum(kr), len(kr)), F(sum(kl), len(kl)), len(kr)


def item2(cues):
    print("\n== Item 2: same subtraction against Test 1 matched controls ==")
    sup = []
    for c in cues:
        m = matched_controls(c)
        if m is not None:
            sup.append((c, m))
    hits = sum(m[0] for c, m in sup)
    show("supported cues", "36", str(len(sup)))
    show("later hits among supported", "13", str(hits))
    exR, exL, cnt = defaultdict(list), defaultdict(list), defaultdict(lambda: [0, 0, 0, 0])
    for c, (hR, hL, cr, cl, n) in sup:
        exR[c.day].append(hR - cr)
        exL[c.day].append(hL - cl)
        cnt[c.day][0 if hR and not hL else 1 if hL and not hR else 2 if hR else 3] += 1
    claimed = {APRIL29: ("1/0/1/3", 31.43, 15.60, 15.82), MARCH31: ("8/4/2/16", 17.09, 2.56, 14.53),
               APRIL1: ("1/0/0/0", 100.0, 0.0, 100.0)}
    for d in sorted(exR):
        r, e = statistics.mean(exR[d]), statistics.mean(exL[d])
        cc = claimed[d]
        show("date %s n=%d counts" % (d, len(exR[d])), cc[0], "/".join(map(str, cnt[d])))
        show("  later excess", cc[1], round(100 * float(r), 2))
        show("  earlier excess", cc[2], round(100 * float(e), 2))
        show("  difference", cc[3], round(100 * float(r - e), 2))
    r, e = eqd(exR, (APRIL1,)), eqd(exL, (APRIL1,))
    show("equal dates w/o Apr 1 (35 cues): later excess", 24.26, round(100 * float(r), 2))
    show("equal dates w/o Apr 1: earlier excess", 9.08, round(100 * float(e), 2))
    show("equal dates w/o Apr 1: difference", 15.18, round(100 * float(r - e), 2))
    ra, ea = eqd(exR), eqd(exL)
    show("all dates: later excess", 49.51, round(100 * float(ra), 2))
    show("all dates: earlier excess", 6.06, round(100 * float(ea), 2))
    show("all dates: difference", 43.45, round(100 * float(ra - ea), 2))

    # identity with Test 1: jq.Trace.pre_post(i) = (block(i-20), block(i+20)) = (C, R)
    t1 = defaultdict(list)
    for c, (hR, hL, cr, cl, n) in sup:
        pa, qa = TR[c.ta].pre_post(c.ia)
        pb, qb = TR[c.tb].pre_post(c.ib)
        assert (pa, qa) == blocks(c.ta, c.ia)[1:] and (pb, qb) == blocks(c.tb, c.ib)[1:]
        assert int(jq.passes(pa, qa) and jq.passes(pb, qb)) == hR
        t1[c.day].append(hR - cr)
    print("  Test 1 later-side quantity recomputed with jq.Trace.pre_post/jq.passes:"
          " w/o Apr 1 %.4f, all dates %.4f (Test 1 printed 0.2426 / 0.4951)"
          % (float(eqd(t1, (APRIL1,))), float(eqd(t1))))

    # clusters on the supported sample without April 1
    s91 = [(c, m) for c, m in sup if c.day != APRIL1]
    mm = {id(c): m for c, m in s91}
    kb = clusters_by_day([c for c, m in s91])
    ks = [(d, k) for d, kk in kb.items() for k in kk]
    print("  supported clusters w/o Apr 1:", [(d, len(k)) for d, k in ks])

    def dif(k):
        return sum(((mm[id(c)][0] - mm[id(c)][2]) - (mm[id(c)][1] - mm[id(c)][3]) for c in k), F(0)) / len(k)

    show("clusters with positive difference (of 7)", "6", str(sum(dif(k) > 0 for d, k in ks)))
    eqc = eqd({d: sum((dif(k) for k in kk), F(0)) / len(kk) for d, kk in kb.items()})
    show("equal clusters within date, difference", 23.78, round(100 * float(eqc), 2))
    loo = []
    for n, (d, k) in enumerate(ks):
        if d != MARCH31:
            continue
        rest = defaultdict(list)
        for m, (dd, kk) in enumerate(ks):
            if m != n:
                rest[dd] += kk
        loo.append(100 * float(eqd({dd: sum((dif([c]) for c in v), F(0)) / len(v) for dd, v in rest.items()})))
    show("drop each Mar 31 cluster, min", 12.67, round(min(loo), 2))
    show("drop each Mar 31 cluster, max", 17.18, round(max(loo), 2))
    return [c for c, m in sup]


# ---------------------------------------------------------------- item 3
def panel_from(cues, **kw):
    kb = clusters_by_day([c for c in cues if c.day != APRIL1], **kw)
    return [(d, k) for d, kk in kb.items() for k in kk if len(k) >= 2]


def cluster_stats(k, fl):
    """fl: list of (aR, bR, aL, bL) for the cues of cluster k."""
    n = len(k)
    out = {}
    for side, (ia, ib) in (("R", (0, 1)), ("L", (2, 3))):
        a = [int(f[ia]) for f in fl]
        b = [int(f[ib]) for f in fl]
        s = sum(x * y for x, y in zip(a, b))
        out["same" + side] = F(s, n)
        out["diff" + side] = F(sum(a) * sum(b) - s, n * (n - 1))
        out["prod" + side] = F(sum(a) * sum(b), n * n)
        cyc = sum((F(sum(a[i] * b[(i + j) % n] for i in range(n)), n) for j in range(1, n)), F(0)) / (n - 1)
        assert cyc == out["diff" + side]
    return out


def aggregate(stats, mode="eqdate", skip=(), only=None, eqcluster=False):
    """stats: list of (day, n, dict). Returns dict of aggregated values."""
    keys = ("sameR", "diffR", "sameL", "diffL", "prodR", "prodL")
    by = defaultdict(list)
    for d, n, st in stats:
        if d in skip or (only is not None and d not in only):
            continue
        by[d].append((n, st))
    if mode == "pooled":
        N = sum(n for v in by.values() for n, st in v)
        agg = {k: sum((n * st[k] for v in by.values() for n, st in v), F(0)) / N for k in keys}
    else:
        per = {}
        for d, v in by.items():
            if eqcluster:
                per[d] = {k: sum((st[k] for n, st in v), F(0)) / len(v) for k in keys}
            else:
                N = sum(n for n, st in v)
                per[d] = {k: sum((n * st[k] for n, st in v), F(0)) / N for k in keys}
        agg = {k: sum((p[k] for p in per.values()), F(0)) / len(per) for k in keys}
    agg["E"] = agg["sameR"] - agg["diffR"]
    agg["EL"] = agg["sameL"] - agg["diffL"]
    agg["D"] = agg["E"] - agg["EL"]
    return agg


def panel_stats(panel, s=0, off=(0, 0), check=True):
    out = []
    for d, k in panel:
        fl = [flags(c, s, off, check, track=(off == (0, 0))) for c in k]
        if any(f is None for f in fl):
            return None
        out.append((d, len(k), cluster_stats(k, fl)))
    return out


def item3(cues, supported):
    print("\n== Item 3: same-event vs different-event pairing within clusters ==")
    no91 = [c for c in cues if c.day != APRIL1]
    for label, kw in (("first tag, gap > 600 s", {}), ("first tag, gap >= 600 s", {"strict": False}),
                      ("second tag, gap > 600 s", {"key": "u"})):
        kb = clusters_by_day(no91, **kw)
        print("  cluster sizes (%s): %s" % (label, {d: [len(k) for k in kk] for d, kk in kb.items()}))
    panel = panel_from(cues)
    print("  panel: %d cues in %d clusters %s" % (sum(len(k) for d, k in panel), len(panel),
                                                 [(d, len(k)) for d, k in panel]))
    st = panel_stats(panel)
    claimed = {APRIL29: (8, 37.50, 16.07, 21.43, 12.50, 8.93, 3.57, 17.86),
               MARCH19: (2, 0, 0, 0, 0, 50.00, -50.00, 50.00),
               MARCH31: (39, 30.77, 22.85, 7.92, 20.51, 14.91, 5.60, 2.32)}
    names = ("later same", "later different", "E", "earlier same", "earlier different",
             "earlier excess", "D")
    for d in (APRIL29, MARCH19, MARCH31):
        a = aggregate(st, only=(d,))
        vals = (a["sameR"], a["diffR"], a["E"], a["sameL"], a["diffL"], a["EL"], a["D"])
        print("  date %s (n=%d)" % (d, sum(n for dd, n, x in st if dd == d)))
        for nm, cv, ov in zip(names, claimed[d][1:], vals):
            show("    " + nm, cv, round(100 * float(ov), 2))
    for mode, cl in (("eqdate", (22.76, 12.97, 9.78, 11.00, 24.61, -13.61, 23.39)),
                     ("pooled", (30.61, 20.81, 9.80, 18.37, 15.36, 3.00, 6.80))):
        a = aggregate(st, mode)
        vals = (a["sameR"], a["diffR"], a["E"], a["sameL"], a["diffL"], a["EL"], a["D"])
        print("  %s (49 cues)" % mode)
        for nm, cv, ov in zip(names, cl, vals):
            show("    " + nm, cv, round(100 * float(ov), 2))
    print("  per cluster (claimed E, D in table order):")
    cl = [(21.43, 17.86), (0, 50.00), (19.05, 7.14), (3.85, 7.69), (6.82, -2.27), (6.67, -6.67)]
    for (d, n, x), (ce, cd) in zip(st, cl):
        e = x["sameR"] - x["diffR"]
        dd = e - (x["sameL"] - x["diffL"])
        show("    %s n=%d E" % (d, n), ce, round(100 * float(e), 2))
        show("    %s n=%d D" % (d, n), cd, round(100 * float(dd), 2))
    # leave one cluster out
    Es, Ds = [], []
    for m in range(len(st)):
        a = aggregate([x for j, x in enumerate(st) if j != m])
        Es.append(100 * float(a["E"]))
        Ds.append(100 * float(a["D"]))
    show("leave one cluster out, E min", 3.96, round(min(Es), 2))
    show("leave one cluster out, E max", 14.68, round(max(Es), 2))
    show("leave one cluster out, D min", 10.09, round(min(Ds), 2))
    show("leave one cluster out, D max", 26.16, round(max(Ds), 2))
    Es, Ds = [], []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            a = aggregate(panel_stats(panel, off=(x, y)))
            Es.append(100 * float(a["E"]))
            Ds.append(100 * float(a["D"]))
    show("nine offsets, E min", 4.82, round(min(Es), 2))
    show("nine offsets, E max", 10.13, round(max(Es), 2))
    show("nine offsets, D min", 19.32, round(min(Ds), 2))
    show("nine offsets, D max", 23.86, round(max(Ds), 2))
    a = aggregate(st, eqcluster=True)
    show("equal clusters within date, E", 10.17, round(100 * float(a["E"]), 2))
    show("equal clusters within date, D", 23.11, round(100 * float(a["D"]), 2))
    whole = [(d, [c for c in no91 if c.day == d]) for d in sorted({c.day for c in no91})]
    a = aggregate(panel_stats(whole))
    show("whole-date pairing (50 cues), E", 10.13, round(100 * float(a["E"]), 2))
    show("whole-date pairing, D", 23.56, round(100 * float(a["D"]), 2))
    sp = panel_from(supported)
    a = aggregate(panel_stats(sp))
    show("matched subset re-clustered: cues", "33", str(sum(len(k) for d, k in sp)))
    show("matched subset, E", 22.08, round(100 * float(a["E"]), 2))
    show("matched subset, D", 12.14, round(100 * float(a["D"]), 2))
    # #1112 four-date later product (whole date incl. April 1, product of marginal rates)
    w4 = [(d, [c for c in cues if c.day == d]) for d in sorted({c.day for c in cues})]
    prods = []
    for d, k in w4:
        fl = [flags(c, track=False) for c in k]
        prods.append(F(sum(f[0] for f in fl), len(k)) * F(sum(f[1] for f in fl), len(k)))
    show("#1112 four-date later product %", 35.625, round(100 * float(sum(prods, F(0)) / 4), 3), tol=0.0005)
    for mode, cl in (("eqdate", (11.75, -2.51, 14.26)), ("pooled", (12.24, 6.95, 5.30))):
        a = aggregate(st, mode)
        raw = a["sameR"] - a["sameL"]
        prod = a["prodR"] - a["prodL"]
        show("%s raw directional same-event gap" % mode, cl[0], round(100 * float(raw), 2))
        show("%s   from products" % mode, cl[1], round(100 * float(prod), 2))
        show("%s   from covariance" % mode, cl[2], round(100 * float(raw - prod), 2))
    return panel, st


# ---------------------------------------------------------------- item 4
def item4(cues, panel, st0):
    print("\n== Item 4: synchronized shift of both tags and all cues ==")
    obs = {"eq": aggregate(st0), "pool": aggregate(st0, "pooled"),
           "no19": aggregate(st0, skip=(MARCH19,)), "m31": aggregate(st0, only=(MARCH31,)),
           "a29": aggregate(st0, only=(APRIL29,)), "m19": aggregate(st0, only=(MARCH19,))}
    allcues = list(cues)
    res = []
    n51 = 0
    for s in SHIFTS:
        st = panel_stats(panel, s)
        if all(TR[c.ta].valid(c.ia + 10 * s) and TR[c.tb].valid(c.ib + 10 * s) for c in allcues):
            n51 += 1
        if st is None:
            continue
        res.append((s, {"eq": aggregate(st), "pool": aggregate(st, "pooled"),
                        "no19": aggregate(st, skip=(MARCH19,)), "m31": aggregate(st, only=(MARCH31,)),
                        "a29": aggregate(st, only=(APRIL29,)), "m19": aggregate(st, only=(MARCH19,))}))
    neg = sum(1 for s, r in res if s < 0)
    show("valid shifts (all 49 panel cues valid)", "436", str(len(res)))
    show("  of them negative (earlier) / positive (later)", "291/145", "%d/%d" % (neg, len(res) - neg))
    print("  variant: shifts valid on all 51 cues: %d" % n51)

    def count(subset, w, key):
        return sum(1 for s, r in subset if r[w][key] >= obs[w][key])

    show("joint later rate >= observed (eq dates)", "84/436", "%d/%d" % (count(res, "eq", "sameR"), len(res)))
    show("E >= observed (eq dates)", "55/436", "%d/%d" % (count(res, "eq", "E"), len(res)))
    show("D >= observed (eq dates)", "8/436", "%d/%d" % (count(res, "eq", "D"), len(res)))
    for key, cm, lo, hi in (("sameR", 14.38, 2.56, 32.69), ("E", 2.06, -14.90, 17.86), ("D", -0.64, -21.42, 19.18)):
        v = np.array([100 * float(r["eq"][key]) for s, r in res])
        srt = np.sort(v)
        n = len(v)
        os_lo, os_hi = srt[int(math.ceil(0.05 * n)) - 1], srt[int(math.floor(0.95 * n)) - 1]
        kk = int(math.ceil(0.05 * n))      # symmetric: k-th smallest and k-th largest
        mean_exact = sum((r["eq"][key] for s, r in res), F(0)) / n * 100
        show("shift mean %s (eq dates)" % key, cm, round(float(mean_exact), 2))
        print("    exact mean %.5f" % float(mean_exact))
        print("    middle 90%%: claimed %.2f to %.2f; ours linear %.2f to %.2f; order stats %.2f to %.2f;"
              " symmetric k=%d from each end %.2f to %.2f"
              % (lo, hi, np.quantile(v, .05), np.quantile(v, .95), os_lo, os_hi, kk, srt[kk - 1], srt[n - kk]))
    print("  observed (eq dates): joint %.2f, E %.2f, D %.2f"
          % tuple(100 * float(obs["eq"][k]) for k in ("sameR", "E", "D")))
    subsets = (("Earlier (s<0)", [x for x in res if x[0] < 0], "eq", (291, 56, 37, 4)),
               ("Later (s>0)", [x for x in res if x[0] > 0], "eq", (145, 28, 18, 4)),
               ("Within 60 s", [x for x in res if abs(x[0]) <= 60], "eq", (102, 22, 9, 1)),
               ("Ten-second grid", [x for x in res if x[0] % 10 == 0], "eq", (45, 15, 7, 1)),
               ("Omit March 19", res, "no19", (436, 2, 1, 20)),
               ("Pooled", res, "pool", (436, 2, 14, 33)),
               ("March 31 only", res, "m31", (436, 6, 46, 123)))
    for label, sub, w, cl in subsets:
        ours = (len(sub), count(sub, w, "sameR"), count(sub, w, "E"), count(sub, w, "D"))
        show("%s: shifts/joint/E/D" % label, "/".join(map(str, cl)), "/".join(map(str, ours)))
    es = [(100 * float(r["eq"]["E"]), s) for s, r in res]
    mx, mn = max(es), min(es)
    show("max shifted E (pp) at shift", "+25.94 @ +79", "%+.2f @ %+d" % mx)
    show("min shifted E (pp) at shift", "-21.26 @ +135", "%+.2f @ %+d" % mn)
    print("  tail fractions: E eq %.1f%%, D pooled %.1f%%"
          % (100 * count(res, "eq", "E") / len(res), 100 * count(res, "pool", "D") / len(res)))
    # sensitivity of tail counts to ties
    for w, key in (("eq", "E"), ("pool", "D"), ("eq", "D"), ("eq", "sameR")):
        ties = sum(1 for s, r in res if r[w][key] == obs[w][key])
        print("  ties at observed %s %s: %d" % (w, key, ties))
    return res, obs


def diagnostics(res, obs):
    """Own additions (not claimed by the third party): what drives the tail counts."""
    print("\n== Diagnostics (own additions, not in the third-party write-up) ==")
    n = len(res)
    print("  tail counts (>= observed) by weighting; observed value in brackets (pp):")
    for w, label in (("eq", "equal dates (3)"), ("no19", "omit March 19"), ("pool", "pooled 49"),
                     ("a29", "April 29 only (8)"), ("m19", "March 19 only (2)"), ("m31", "March 31 only (39)")):
        cells = []
        for key in ("sameR", "E", "D"):
            k = sum(1 for s, r in res if r[w][key] >= obs[w][key])
            cells.append("%s %3d/%d=%5.1f%% [%+.2f]" % (key, k, n, 100 * k / n, 100 * float(obs[w][key])))
        print("    %-20s %s" % (label, "  ".join(cells)))
    for key in ("E", "D"):
        v = np.array([100 * float(r["eq"][key]) for s, r in res])
        o = 100 * float(obs["eq"][key])
        print("  eq-date shifted %s: mean %.2f, SD %.2f; observed %.2f = mean + %.2f SD"
              % (key, v.mean(), v.std(ddof=1), o, (o - v.mean()) / v.std(ddof=1)))
    for key in ("sameR", "E", "D"):
        vals = defaultdict(int)
        for s, r in res:
            vals[round(100 * float(r["m19"][key]), 2)] += 1
        print("  March 19 (2 cues) %s across shifts: %s; observed %.2f; its eq-date weight 1/3"
              % (key, dict(sorted(vals.items())), 100 * float(obs["m19"][key])))
    print("  observed eq-date E split: April 29 %+.2f, March 19 %+.2f, March 31 %+.2f -> mean %+.2f"
          % tuple(100 * float(x) for x in (obs["a29"]["E"], obs["m19"]["E"], obs["m31"]["E"], obs["eq"]["E"])))
    print("  observed eq-date D split: April 29 %+.2f, March 19 %+.2f, March 31 %+.2f -> mean %+.2f"
          % tuple(100 * float(x) for x in (obs["a29"]["D"], obs["m19"]["D"], obs["m31"]["D"], obs["eq"]["D"])))
    # shifts in which March 19 alone would push E (eq dates) past observed
    m19_pos = sum(1 for s, r in res if r["m19"]["E"] > 0)
    tail_e = [r for s, r in res if r["eq"]["E"] >= obs["eq"]["E"]]
    print("  shifts with March 19 E > 0: %d/%d; among the %d E-tail shifts: %d"
          % (m19_pos, n, len(tail_e), sum(1 for r in tail_e if r["m19"]["E"] > 0)))


def read_starts(csv_path):
    import csv
    starts = defaultdict(list)
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            tag = r["Tag"][2:]
            if tag in TR:
                starts[tag].append(Decimal(r["TsTo"]))
    return {t: sorted(v) for t, v in starts.items()}


def unmarked(panel, starts, lo=-6, hi=4, need_valid=True, closed=False, rounded=False):
    """Per cluster: shifts with no annotated start on a tag inside any shifted [lo,hi) window.

    rounded=False anchors the window at the exact annotated cue onset; rounded=True at the
    rounded-up onset sample (ceil(10 t)/10), the anchor used for the pitch blocks."""
    import bisect
    out = []
    for d, k in panel:
        keep = []
        for s in SHIFTS:
            if need_valid and not all(TR[c.ta].valid(c.ia + 10 * s) and TR[c.tb].valid(c.ib + 10 * s)
                                      for c in k):
                continue
            hit = False
            for c in k:
                for tag, t0, i0 in ((c.ta, c.t, c.ia), (c.tb, c.u, c.ib)):
                    if rounded:
                        t0 = Decimal(i0) / 10
                    a, b = t0 + s + lo, t0 + s + hi
                    arr = starts[tag]
                    j = bisect.bisect_left(arr, a)
                    if j < len(arr) and (arr[j] < b or (closed and arr[j] == b)):
                        hit = True
                        break
                if hit:
                    break
            if not hit:
                keep.append(s)
        out.append((d, k, keep))
    return out


def extra_unmarked(csv_path, panel):
    print("\n== Extra: cluster-unit shifts with no annotated S19A start in any shifted [-6,+4) s window ==")
    starts = read_starts(csv_path)
    claimed = [287, 376, 293, 327, 57, 225]
    for label, kw in (("primary: valid + [-6,4) at exact onset, own tag", {}),
                      ("no validity requirement", {"need_valid": False}),
                      ("closed [-6,4]", {"closed": True}),
                      ("window at rounded-up onset sample", {"rounded": True})):
        um = unmarked(panel, starts, **kw)
        show(label, "/".join(map(str, claimed)), "/".join(str(len(x[2])) for x in um))
        if kw and not kw.get("rounded"):
            continue
        stats = []
        for d, k, keep in um:
            acc = defaultdict(lambda: F(0))
            for s in keep:
                cs = cluster_stats(k, [flags(c, s, track=False) for c in k])
                for key, v in cs.items():
                    acc[key] += v
            stats.append((d, len(k), {key: v / len(keep) for key, v in acc.items()}))
        a = aggregate(stats)
        show("  weighted control mean joint later %", 12.91, round(100 * float(a["sameR"]), 2))
        show("  weighted control mean E", 1.35, round(100 * float(a["E"]), 2))
        show("  weighted control mean D", -0.60, round(100 * float(a["D"]), 2))


def shift_coverage(csv_path, panel, res):
    """Post hoc, after review: how many synchronized-shift cue windows hold an annotated start."""
    import bisect
    print("\n== Coverage of synchronized-shift windows (post hoc, after review) ==")
    starts = read_starts(csv_path)
    for label, rounded in (("exact onset", False), ("rounded-up onset sample", True)):
        tot = hit = 0
        for s, r in res:
            for d, k in panel:
                for c in k:
                    tot += 1
                    for tag, t0, i0 in ((c.ta, c.t, c.ia), (c.tb, c.u, c.ib)):
                        if rounded:
                            t0 = Decimal(i0) / 10
                        arr = starts[tag]
                        j = bisect.bisect_left(arr, t0 + s - 6)
                        if j < len(arr) and arr[j] < t0 + s + 4:
                            hit += 1
                            break
        print("  shifted cue windows [-6,+4) s (%s) holding an annotated start on either tag:"
              " %d/%d = %.1f%%" % (label, hit, tot, 100 * hit / tot))


def main(csv_path, folder):
    sel = rq.select(Path(csv_path))
    cues = [Cue(day, l, r, t, u, i, j) for day, l, r, t, u, i, j in sel]
    rounding = [(c.ra, c.rb) for c in cues
                if c.ia != jq.onset(float(c.t)) or c.ib != jq.onset(float(c.u))]
    print("onset: Decimal ceil vs float ceil (jq.onset) differ on %d cues %s" % (len(rounding), rounding))
    for t in rq.HASHES:
        TR[t] = jq.Trace(folder, t)
    assert all(TR[c.ta].valid(c.ia) and TR[c.tb].valid(c.ib) for c in cues)
    per_day = defaultdict(int)
    for c in cues:
        per_day[c.day] += 1
    print("cues %d, per date %s" % (len(cues), dict(sorted(per_day.items()))))
    item1(cues)
    supported = item2(cues)
    panel, st0 = item3(cues, supported)
    nm = len(MARGINS)
    m0 = min(MARGINS)
    res, obs = item4(cues, panel, st0)
    diagnostics(res, obs)
    extra_unmarked(csv_path, panel)
    shift_coverage(csv_path, panel, res)
    print("\nnumerical safety: smallest relative distance |x-0.8C|/C over %d unshifted comparisons %.2e,"
          " over all %d comparisons incl. synchronized shifts %.2e" % (nm, m0, len(MARGINS), min(MARGINS)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
