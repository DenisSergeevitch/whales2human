"""Does an overlap between two other whales draw the tag wearer in?

Implements experiments/chorus-join-plan.md. Needs NumPy.
    python -I experiments/chorus_join.py "$D" [--shuffles 1000] [--details] [--cases F]
        [--diagnostics]   (post hoc review diagnostics, reported only, not scored)
        [--coverage-any]  (sensitivity: earlier coverage rule, any later coda proves y = 0)
        [--zero-gaps-real] (sensitivity: earlier rule, a stored 0 ICI is a real 0 s gap)
        [--unbounded-end] (sensitivity: earlier rule, an unknown non-wearer coda end is unbounded)
        [--duration-end]  (sensitivity: a zero-gap coda ends at TsTo + S19A Duration)
        [--positive-gaps] (post hoc sensitivity: restore a zero-gap coda from the first
                           nClicks - 1 positive ICIs when they sum to S19A Duration)
    python -I experiments/chorus_join.py --self-test
"""
import argparse
import csv
import hashlib
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
SHA = {S19A: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       S01: "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
DEV = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
       "2015-03-26", "2015-03-31"]
H, LOOK, ACTIVE, SHORT, CLOSE = 3.0, 30.0, 30.0, 10.0, 2.0
NEAR_VOICE, DUP = 0.10, 0.002
# Post hoc (review fix 3): the close-voice band is compared in exact arithmetic on the
# stored decimal strings. Earlier version: floats with EPS (kept as a sensitivity).
NEAR_EXACT = Fraction(1, 10)
# IPIs are stored on a 1/125 ms grid on these tags and on a 1/120 ms grid elsewhere.
GRID125 = {"sw115b", "sw133b", "sw134a"}
EPS, LAM, SEED = 1e-9, 1.0, 20261220
MAXICI = 40  # S19A stores ICI1..ICI40 only
# Post hoc (review fix 4): a non-reply (y = 0) needs another annotated coda on the same
# tag and REC starting in (t0 + H, t0 + H + COVER]. Earlier version (the frozen plan's
# wording): any coda starting after t0 + H, however late (kept as --coverage-any).
COVER = 30.0
# Post hoc (review fix 6, the bounded rule of the sibling #403): an incomplete coda ends
# at most REACH s after it starts. The longest S19A Duration is 3.453 s (sw061b row 293),
# so 10 s is a wide margin. Such a coda can then only matter if it started within
# LOOK + REACH s before t0. Earlier version (fixes 1-5): a non-wearer bound was +inf
# (kept as --unbounded-end).
REACH = 10.0
UNBOUNDED = False  # sensitivity switch (--unbounded-end)
DURATION_END = False  # sensitivity switch (--duration-end)
REASONS = ["no focal label", "coda end unknown", "no recent wearer coda", "cue overlaps wearer coda",
           "other voice still calling at t0", "overlap may be echo",
           "overlap with close voice", "partner overlaps wearer coda",
           "wearer already calling", "duplicate in history", "duplicate in target"]


class Coda:
    def __init__(self, row, tag, rec, focal, start, gaps, ipi, n=None, ipi_x=None, dur=None):
        # gaps: the recoverable inter-click gaps. If fewer than n - 1 are known
        # (S19A keeps at most 40 ICIs) the coda is incomplete: self.end is only
        # the end of the recoverable prefix (a lower bound) and end_hi an upper
        # bound (post hoc, see bound_ends).
        self.row, self.tag, self.rec, self.focal = row, tag, rec, focal
        self.start, self.gaps, self.ipi = start, gaps, ipi
        # exact median IPI (Fraction of the stored decimal strings); ipi is its float
        # counterpart, used only by the labelled float sensitivity
        self.ipi_x = (Fraction(ipi) if ipi is not None else None) if ipi_x is None else ipi_x
        self.n = len(gaps) + 1 if n is None else n
        self.complete = len(gaps) == self.n - 1
        self.rhythm = self.complete  # all gaps known: may be compared as an echo/duplicate
        self.end = start + sum(gaps)
        if dur is not None and not self.complete:
            # --duration-end sensitivity: end known from S19A Duration, gaps still not
            self.end, self.complete = start + dur, True
        self.next_w = math.inf  # next wearer start on the tag and REC (wearer codas only)
        self.flag = False

    @property
    def end_hi(self):
        """Upper bound on the end. Incomplete: start + REACH (post hoc fix 6), or +inf
        under --unbounded-end; a wearer coda also ends before the next wearer start."""
        if self.complete:
            return self.end
        hi = math.inf if UNBOUNDED else max(self.end, self.start + REACH)
        return min(hi, self.next_w)


def checked(root, rel):
    p = Path(root) / rel
    if hashlib.sha256(p.read_bytes()).hexdigest() != SHA[rel]:
        sys.exit(f"checksum mismatch: {rel}")
    return p


def voice(vals):
    v = [x for x in vals if math.isfinite(x) and x > 0 and x != 65535]
    return statistics.median(v) if len(v) >= 3 else None


def voice_exact(strs):
    """Exact median of the stored IPI decimal strings (finite, > 0, not 65535)."""
    v = []
    for t in strs:
        try:
            x = Fraction((t or "").strip())
        except (ValueError, ZeroDivisionError):
            continue  # blank, nan, inf
        if x > 0 and x != 65535:
            v.append(x)
    return statistics.median(v) if len(v) >= 3 else None


def close_voice(a, b, exact=True):
    if exact:
        return a.ipi_x is not None and b.ipi_x is not None and abs(a.ipi_x - b.ipi_x) <= NEAR_EXACT
    return a.ipi is not None and b.ipi is not None and abs(a.ipi - b.ipi) <= NEAR_VOICE + EPS


def num(s):
    try:
        return float(s)
    except ValueError:
        return float("nan")


def iso(d):
    d = d.replace("/", "-")
    dd, mm, yy = d.split("-")
    return f"{yy}-{int(mm):02d}-{int(dd):02d}"


ZERO_REAL = False  # sensitivity switch (--zero-gaps-real): earlier rule for stored 0 ICIs
# Post hoc sensitivity (--positive-gaps, after a review comment by @vezmenov on #416): a row
# whose needed gaps contain a stored 0 is restored from the FIRST nClicks - 1 positive values
# of ICI1..ICI40 in column order, if there are that many and they sum to S19A Duration within
# DUR_TOL. On the pinned S19A this restores 11 of the 14 incomplete rows; sw061b 396 and
# sw085a 1637 and 1802 have too few positive values and keep the abstention.
POSITIVE_GAPS = False
DUR_TOL = 1e-7


def positive_gaps(r, n, dur):
    """First n - 1 positive stored ICIs (column order), or None if fewer exist or their
    sum differs from Duration by more than DUR_TOL (post hoc sensitivity)."""
    pos = []
    for k in range(1, MAXICI + 1):
        g = num(r.get(f"ICI{k}") or "nan")
        if math.isfinite(g) and g > 0:
            pos.append(g)
            if len(pos) == n - 1:
                break
    if len(pos) != n - 1 or not abs(sum(pos) - dur) <= DUR_TOL + EPS:
        return None
    return pos


def read_gaps(r, n, zero_real=None):
    """Recoverable gaps ICI1..ICI(n-1); stops at the first gap that is not stored
    (beyond ICI40, blank or NaN). Earlier version: missing gaps became 0.
    Post hoc (review fix 5): a stored 0 among ICI1..ICI(n-1) is a missing gap (a real
    inter-click gap cannot be 0), so the coda's end is unknown. Earlier version: 0 s."""
    zero_real = ZERO_REAL if zero_real is None else zero_real
    gaps = []
    for k in range(1, n):
        g = num(r.get(f"ICI{k}") or "nan") if k <= MAXICI else float("nan")
        if math.isnan(g) or (g == 0 and not zero_real):
            break
        gaps.append(g)
    return gaps


def load(root):
    dates = {}
    with checked(root, S01).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    codas, joined = [], defaultdict(Counter)
    with checked(root, S19A).open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = read_gaps(r, n)
            if POSITIVE_GAPS and len(gaps) < n - 1:
                pg = positive_gaps(r, n, num(r.get("Duration") or "nan"))
                if pg is not None:
                    gaps = pg
            # --duration-end: only a zero-gap row (all needed gaps within ICI1..ICI40)
            dur = (float(r["Duration"]) if DURATION_END and len(gaps) < n - 1 and n - 1 <= MAXICI
                   else None)
            ipi = voice([num(r.get(f"IPI{k}") or "nan") for k in range(1, 41)])
            ipi_x = voice_exact([r.get(f"IPI{k}") for k in range(1, 41)])
            assert (ipi is None) == (ipi_x is None)
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"])
            codas.append(Coda(row, r["Tag"], r["REC"], focal, float(r["TsTo"]), gaps, ipi, n,
                              ipi_x=ipi_x, dur=dur))
            codas[-1].who = r.get("Whale", "")  # used only by the post hoc diagnostics
            if r["codaNUM2018"] in dates:
                joined[r["Tag"]][dates[r["codaNUM2018"]]] += 1
    tagdate = {t: c.most_common(1)[0][0] for t, c in joined.items()}
    bound_ends(codas)
    return codas, tagdate


def bound_ends(codas):
    """Post hoc upper bound for incomplete wearer codas: one whale cannot produce two
    overlapping click trains, so a wearer coda ends before the next wearer coda on the
    same tag and REC starts. All incomplete codas are also bounded by start + REACH
    (fix 6, see Coda.end_hi)."""
    streams = defaultdict(list)
    for c in codas:
        if c.focal == 1:
            streams[c.tag, c.rec].append(c)
    for s in streams.values():
        s.sort(key=lambda c: (c.start, c.row))
        for a, b in zip(s, s[1:] + [None]):
            a.next_w = b.start if b is not None else math.inf


def flag_duplicates(codas, tagdate):
    by_date = defaultdict(lambda: defaultdict(list))
    for c in codas:
        by_date[tagdate[c.tag]][c.tag].append(c)
    for tags in by_date.values():
        for x in tags:
            for y in tags:
                if x == y:
                    continue
                for a in tags[x]:
                    if a.focal != 1:
                        continue
                    for b in tags[y]:
                        if same_rhythm(a, b):
                            a.flag = b.flag = True
    return sum(c.flag for c in codas)


def build(stream, exact=True, cover_any=False):
    """Classify every non-wearer coda of one (tag, REC) stream. Returns list of dicts."""
    stream = sorted(stream, key=lambda c: (c.start, c.row))
    out = []
    for c in stream:
        if c.focal is None:
            out.append(dict(c=c, reason="no focal label"))
            continue
        if c.focal != 0:
            continue
        out.append(case(c, stream, exact, cover_any))
    return out


def same_rhythm(a, b):
    # Incomplete codas cannot be shown to share every gap (post hoc).
    return a.rhythm and b.rhythm and a.n == b.n and all(abs(p - q) <= DUP + EPS for p, q in zip(a.gaps, b.gaps))


def case(c, stream, exact=True, cover_any=False):
    t0 = c.end
    res = dict(c=c, t0=t0)
    # Post hoc (review fix 1): a coda whose full end is unknown cannot be the cue, and
    # any other one that had started by t0 and might end inside the 30 s history (or
    # later) could change W, the partner set, the still-calling checks or the counts.
    if not c.complete or any(x is not c and not x.complete and x.start <= t0
                             and x.end_hi >= t0 - LOOK for x in stream):
        return dict(res, reason="coda end unknown")
    done = [x for x in stream if x is not c and x.end <= t0]
    wear = [x for x in done if x.focal == 1]
    if not wear:
        return dict(res, reason="no recent wearer coda")
    w = max(wear, key=lambda x: (x.end, x.row))
    if t0 - w.end > ACTIVE:
        return dict(res, reason="no recent wearer coda")
    if c.start < w.end:
        return dict(res, reason="cue overlaps wearer coda")
    if any(x is not c and x.focal == 0 and x.start < t0 < x.end for x in stream):
        return dict(res, reason="other voice still calling at t0")
    part = [x for x in done if x.focal == 0 and x.end > c.start]
    real = [x for x in part if not same_rhythm(x, c)]
    if part and not real:
        return dict(res, reason="overlap may be echo")
    if any(close_voice(x, c, exact) for x in real):
        return dict(res, reason="overlap with close voice")
    cue = 1 if real else 0
    s0 = min([c.start] + [x.start for x in real])
    if s0 < w.end:
        return dict(res, reason="partner overlaps wearer coda")
    # Post hoc (review fix 2): also a wearer coda that started before the episode and
    # is still running at its start (and so at the cue start, or at t0). Earlier
    # version: only wearer starts in [s0, t0].
    if any(x.focal == 1 and (s0 <= x.start <= t0 or (x.start < s0 and x.end > s0))
           for x in stream):
        return dict(res, reason="wearer already calling")
    if any(x.flag and x.start <= t0 and x.end >= t0 - LOOK for x in stream):
        return dict(res, reason="duplicate in history")
    if any(x.flag and t0 < x.start <= t0 + H for x in stream):
        return dict(res, reason="duplicate in target")
    others = [x for x in done if x.focal == 0]
    feats = [math.log10(t0 - w.end), math.log10(max(s0 - w.end, 0.001)),
             sum(1 for x in wear if x.end >= t0 - LOOK),
             sum(1 for x in others if x.end >= t0 - LOOK) + 1,
             sum(1 for x in others if x.end >= t0 - SHORT),
             math.log10(c.n)]
    prev = [x for x in others if x.end <= c.start]
    close = int(not cue and bool(prev) and c.start - max(x.end for x in prev) <= CLOSE + EPS)
    unk_ipi = int(cue and (c.ipi is None or any(x.ipi is None for x in real)))
    later = [x for x in stream if x.start > t0]
    if any(x.focal == 1 and x.start <= t0 + H for x in later):
        y = 1
    elif any(x.start <= t0 + H + COVER + EPS for x in later if x.start > t0 + H):
        y = 0  # annotation continued within COVER s after the horizon (post hoc fix 4)
    elif cover_any and any(x.start > t0 + H for x in later):
        y = 0  # earlier rule, labelled sensitivity only
    else:
        y = None
    run = sum(1 for x in done if x.focal == 0 and x.start >= w.end) + 1  # incl. C
    return dict(res, reason=None, cue=cue, x=feats, y=y, w=w, close=close, run=run,
                unk_ipi=unk_ipi, partners=[x.row for x in real], pobj=real)


def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    b = np.zeros(Z.shape[1])
    pen = np.full(Z.shape[1], LAM)
    pen[0] = 0
    for _ in range(200):
        p = 1 / (1 + np.exp(-Z @ b))
        g = Z.T @ (p - y) + pen * b
        Hm = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen)
        step = np.linalg.solve(Hm, g)
        b -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return mu, sd, b


def predict(m, X):
    mu, sd, b = m
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    return 1 / (1 + np.exp(-Z @ b))


def mats(cases, lab=None):
    X0 = np.array([c["x"] for c in cases], float)
    s = np.array([c["cue"] if lab is None else lab[id(c)] for c in cases], float)
    return X0, np.column_stack([X0, s]), np.array([c["y"] for c in cases], float)


def lodo(by_date, dates, lab=None):
    res = {}
    for d in dates:
        tr = [c for e in dates if e != d for c in by_date[e]]
        te = by_date[d]
        X0, X1, y = mats(tr, lab)
        T0, T1, yt = mats(te, lab)
        m0, m1 = fit(X0, y), fit(X1, y)
        b0 = float(np.mean((predict(m0, T0) - yt) ** 2))
        b1 = float(np.mean((predict(m1, T1) - yt) ** 2))
        res[d] = dict(n=len(te), b0=b0, b1=b1, gain=b0 - b1, coef=float(m1[2][-1]))
    return res


def mean_gain(res):
    return statistics.mean(r["gain"] for r in res.values())


def mh_groups(groups):
    """Mantel-Haenszel risk difference overlapped - single over an iterable of case lists."""
    num_, den = 0.0, 0.0
    for cs in groups:
        s = [c["y"] for c in cs if c["cue"] == 1]
        o = [c["y"] for c in cs if c["cue"] == 0]
        if s and o:
            w = len(s) * len(o) / (len(s) + len(o))
            num_ += w * (sum(s) / len(s) - sum(o) / len(o))
            den += w
    return num_ / den if den else float("nan")


def by_tag(cases):
    g = defaultdict(list)
    for c in cases:
        g[c["date"], c["c"].tag].append(c)
    return g


def mh_tag(by_date, dates):
    """Stratified by tag view (one wearer on one date)."""
    return mh_groups(by_tag([c for d in dates for c in by_date[d]]).values())


def mh_date(by_date, dates):
    return mh_groups(by_date[d] for d in dates)


def verdict(by_date, dates, res, p, dom):
    # p is None when the shuffle null was not run: the plan requires shuffle p <= 0.05
    # for "supported", so an unknown p can never satisfy that gate (post hoc fix, review
    # of #416).
    ok = [d for d in dates if sum(c["cue"] for c in by_date[d]) >= 5
          and sum(1 - c["cue"] for c in by_date[d]) >= 5]
    if len(ok) < 2 or sum(c["cue"] for d in dates for c in by_date[d]) < 20:
        return "evidence gap"
    g, rd = mean_gain(res), mh_tag(by_date, dates)
    if g <= 0 or not rd > 0:
        return "fails"
    pos = sum(r["gain"] > 0 for r in res.values())
    if (pos * 2 > len(res) and all(r["coef"] > 0 for r in res.values())
            and p is not None and p <= 0.05
            and dom is not None and mean_gain(dom) > 0
            and all(r["coef"] > 0 for r in dom.values())):
        return "supported"
    return "inconclusive"


def shuffle_null(by_date, dates, n, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        lab = {}
        for d in dates:
            g = defaultdict(list)
            for c in by_date[d]:
                g[c["c"].tag, c["c"].rec].append(c)
            for cs in g.values():
                v = [c["cue"] for c in cs]
                rng.shuffle(v)
                for c, x in zip(cs, v):
                    lab[id(c)] = x
        out.append(mean_gain(lodo(by_date, dates, lab)))
    return out


def bootstrap_mh(by_date, dates, n, seed):
    """Date-cluster bootstrap of the tag-stratified MH difference."""
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [rng.choice(dates) for _ in dates]
        groups = []
        for d in pick:
            groups.extend(by_tag(by_date[d]).values())
        v = mh_groups(groups)
        if not math.isnan(v):
            vals.append(v)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def known(cases, bound=None):
    out = defaultdict(list)
    for c in cases:
        if c["y"] is None:
            if bound is None:
                continue
            c = dict(c, y=bound)
        out[c["date"]].append(c)
    return out


def frac(cs):
    return f"{sum(c['y'] for c in cs)}/{len(cs)}"


def lab_of(e):
    return e["reason"] or ("overlapped" if e["cue"] else "single")


def y_of(e):
    return "" if e["reason"] else ("unknown" if e["y"] is None else e["y"])


def table(cs):
    o = [c for c in cs if c["cue"]]
    s = [c for c in cs if not c["cue"]]
    return o, s


def diagnostics(streams, allk, dates):
    """Post hoc review diagnostics (#386 review): reported, not scored, no verdict."""
    print("\nPost hoc diagnostics (not scored; added after review)")
    # (a) IPI scatter within one caller: consecutive non-overlapping non-wearer codas
    #     starting < 3 s after the previous one ended, both IPIs known.
    n, big = Counter(), Counter()
    for k in sorted(streams):
        nw = sorted((c for c in streams[k] if c.focal == 0), key=lambda c: (c.start, c.row))
        for a, b in zip(nw, nw[1:]):
            if a.complete and a.end <= b.start < a.end + H and a.ipi_x is not None \
                    and b.ipi_x is not None:
                for g in ("all", "same S19A Whale label" if getattr(a, "who", "") == getattr(b, "who", "")
                          else "different Whale label"):
                    n[g] += 1
                    big[g] += abs(a.ipi_x - b.ipi_x) > NEAR_EXACT
    for g in ("all", "same S19A Whale label", "different Whale label"):
        print(f"  (a) consecutive non-wearer codas < {H:g} s apart with both IPIs, {g}: {n[g]}; "
              f"IPI difference > 0.10 ms in {big[g]} ({big[g] / n[g]:.3f})" if n[g] else "")
    o = [c for c in allk if c["cue"]]
    print("      overlapped known cases, |IPI(C) - IPI(partner)| in ms: "
          + " ".join(f"{float(min(abs(c['c'].ipi_x - x.ipi_x) for x in c['pobj'])):.3f}"
                     for c in o))
    same = sum(any(getattr(x, "who", "") == getattr(c["c"], "who", "") for x in c["pobj"]) for c in o)
    print(f"      overlapped known cases whose partner has the same S19A Whale label: {same}/{len(o)}")
    # (b) effective sample size: distinct answered wearer codas (anchors); first cue each
    anchors = defaultdict(list)
    for c in allk:
        anchors[c["w"].tag, c["w"].row].append(c)
    oa = {k for k, cs in anchors.items() if any(c["cue"] for c in cs)}
    print(f"  (b) known cases {len(allk)} on {len(anchors)} distinct anchors (answered wearer "
          f"codas); overlapped cases {len(o)} on {len(oa)} anchors")
    first = [min(cs, key=lambda c: (c["t0"], c["c"].row)) for cs in anchors.values()]
    fo, fs = table(first)
    bd = defaultdict(list)
    for c in first:
        bd[c["date"]].append(c)
    ok = [d for d in dates if sum(c["cue"] for c in bd[d]) >= 5 and
          sum(1 - c["cue"] for c in bd[d]) >= 5]
    print(f"      first cue per anchor: overlapped {frac(fo) if fo else '0/0'}, single {frac(fs)}; "
          f"tag-stratified MH {mh_groups(by_tag(first).values()):+.9f}; dates with >= 5/5: {len(ok)}")
    # (c) position in the non-wearer run since the anchor (an overlap is always >= 2nd)
    print("      run position (non-wearer codas finished since the anchor, incl. C):")
    for lo, hi in ((1, 1), (2, 2), (3, 3), (4, 10 ** 9)):
        cs = [c for c in allk if lo <= c["run"] <= hi]
        co, cs_ = table(cs)
        lab = f"{lo}" if lo == hi else f"{lo}+"
        print(f"  (c) position {lab}: overlapped {frac(co) if co else '0/0'}, single "
              f"{frac(cs_) if cs_ else '0/0'}")
    late = [c for c in allk if c["run"] >= 2]
    strata = defaultdict(list)
    for c in late:
        strata[c["date"], c["c"].tag, min(c["run"], 4)].append(c)
    lo_, ls_ = table(late)
    print(f"      position >= 2 only: overlapped {frac(lo_)}, single {frac(ls_)}; MH stratified "
          f"by tag {mh_groups(by_tag(late).values()):+.9f}, by tag x position (2, 3, 4+) "
          f"{mh_groups(strata.values()):+.9f}")


def analyse(root, nshuf, details, cases_path=None, diag=False, cover_any=False):
    global UNBOUNDED
    codas, tagdate = load(root)
    print("Tag dates from S01 DominicaCodas.csv Date (via codaNUM2018):")
    for t in sorted(tagdate):
        print(f"  {t} {tagdate[t]}")
    nflag = flag_duplicates(codas, tagdate)
    nflag_w = sum(c.flag and c.focal == 1 for c in codas)
    inc = [c for c in codas if not c.complete]
    print(f"Gap rule: {'EARLIER (a stored 0 ICI is a 0 s gap; sensitivity)' if ZERO_REAL else 'post hoc, a stored 0 ICI is missing'}")
    print(f"Incomplete gap vectors (a needed ICI beyond ICI40, blank, NaN or stored as 0; end "
          f"unknown): {len(inc)} rows ({sum(c.focal == 1 for c in inc)} wearer)"
          + "".join(f"\n  {c.tag} row {c.row} REC {c.rec} focal {c.focal} nClicks {c.n}, "
                    f"{len(c.gaps)} stored gaps, end in [{c.end:.4f}, {c.end_hi:.4f}]" for c in inc))
    print(f"End bound for an incomplete coda: "
          + ("EARLIER (non-wearer unbounded; sensitivity)" if UNBOUNDED
             else f"post hoc, at most {REACH:g} s after its start (wearer: also the next wearer start)")
          + ("; --duration-end: zero-gap rows end at TsTo + Duration (sensitivity)" if DURATION_END else ""))
    if POSITIVE_GAPS:
        print("Gap restoration: POST HOC SENSITIVITY --positive-gaps (first nClicks - 1 positive "
              "ICIs, sum = Duration within 1e-7 s); rows short of that count keep the abstention")
    print(f"Cross-view duplicate flags: {nflag} rows ({nflag_w} wearer rows, "
          f"{nflag - nflag_w} matched rows on the other side)")
    streams = defaultdict(list)
    for c in codas:
        streams[c.tag, c.rec].append(c)
    cases = []
    for k in sorted(streams):
        for e in build(streams[k], cover_any=cover_any):
            e["date"] = tagdate[e["c"].tag]
            cases.append(e)
    # End bound (fix 6): compare with the other bound on every disposition.
    UNBOUNDED = not UNBOUNDED
    alt6 = [e for k in sorted(streams) for e in build(streams[k], cover_any=cover_any)]
    UNBOUNDED = not UNBOUNDED
    d6 = Counter((tagdate[a["c"].tag] in DEV, lab_of(a), lab_of(b)) for a, b in zip(cases, alt6)
                 if lab_of(a) != lab_of(b) or y_of(a) != y_of(b))
    print(f"End bound vs the {'bounded' if UNBOUNDED else 'earlier unbounded'} rule: "
          f"{sum(d6.values())} of {len(cases)} dispositions differ"
          + "".join(f"\n  {'development' if k[0] else 'later'}: {k[2]} -> {k[1]}: {v}"
                    for k, v in sorted(d6.items(), key=lambda kv: (not kv[0][0], kv[0][2], kv[0][1]))))
    # Coverage rule (fix 4): compare with the other rule on every disposition.
    alt = [e for k in sorted(streams) for e in build(streams[k], cover_any=not cover_any)]
    new, old = (alt, cases) if cover_any else (cases, alt)
    moved = Counter((tagdate[a["c"].tag] in DEV, a.get("cue")) for a, b in zip(new, old)
                    if not a["reason"] and b["y"] == 0 and a["y"] is None)
    assert all(lab_of(a) == lab_of(b) for a, b in zip(new, old))
    print(f"Coverage rule: {'EARLIER (any later coda; sensitivity)' if cover_any else f'post hoc, a coda within {COVER:g} s after the horizon'}. "
          f"Known non-replies under the earlier rule that are unknown under the {COVER:g} s rule: "
          f"development {moved[True, 0] + moved[True, 1]} ({moved[True, 1]} overlapped), "
          f"later {moved[False, 0] + moved[False, 1]}")
    # Labelled sensitivity (fix 3): the earlier float rule with EPS.
    fl = [dict(e, date=tagdate[e["c"].tag]) for k in sorted(streams)
          for e in build(streams[k], exact=False, cover_any=cover_any)]
    ndiff = sum(lab_of(a) != lab_of(b) or y_of(a) != y_of(b) for a, b in zip(cases, fl))
    edge = Counter()
    for k in sorted(streams):
        for c in streams[k]:
            if c.focal == 0 and c.ipi_x is not None:
                for x in streams[k]:
                    if (x.focal == 0 and x is not c and x.ipi_x is not None
                            and x.start < c.end and c.start < x.end and x.row < c.row):
                        d = abs(x.ipi_x - c.ipi_x)
                        edge["exactly 0.10 ms"] += d == NEAR_EXACT
                        edge["within 0.001 ms of 0.10 ms"] += abs(d - NEAR_EXACT) <= Fraction(1, 1000)
                        edge["pairs"] += 1
    print(f"IPI band (exact Fraction, <= 0.10 ms) vs earlier float rule (+ EPS): "
          f"{ndiff} of {len(cases)} dispositions differ")
    print(f"  overlapping non-wearer pairs with both IPIs: {edge['pairs']}; difference exactly "
          f"0.10 ms: {edge['exactly 0.10 ms']}; within 0.001 ms of 0.10 ms: "
          f"{edge['within 0.001 ms of 0.10 ms']}")
    if cases_path:
        with open(cases_path, "w") as f:
            for e in cases:
                f.write(f"{e['c'].tag}\t{e['c'].row}\t{e['date']}\t{lab_of(e)}\t{y_of(e)}\n")
    for label, sel in (("Development", lambda d: d in DEV), ("Later (spent)", lambda d: d not in DEV)):
        cs = [c for c in cases if sel(c["date"])]
        why = Counter(c["reason"] for c in cs if c["reason"])
        kept = [c for c in cs if not c["reason"]]
        kn = sum(c["y"] is not None for c in kept)
        o, s = table(kept)
        print(f"\n{label}: {len(cs)} candidate non-wearer codas (incl. unlabelled tags)")
        for r in REASONS:
            print(f"  excluded {r}: {why[r]}")
        # Attribution (post hoc, reported only): exclusions that rest solely on a non-wearer
        # incomplete coda that started more than LOOK s before t0 (it can still matter only
        # under the earlier unbounded rule or within LOOK + REACH s).
        far = sum(1 for c in cs if c["reason"] == "coda end unknown" and c["c"].complete
                  and all(x.focal == 0 and c["t0"] - x.start > LOOK
                          for x in streams[c["c"].tag, c["c"].rec]
                          if x is not c["c"] and not x.complete and x.start <= c["t0"]
                          and x.end_hi >= c["t0"] - LOOK))
        print(f"    of which blocked only by a non-wearer incomplete coda that started more than "
              f"{LOOK:g} s before t0: {far}")
        print(f"  retained {len(kept)} ({len(o)} overlapped, {len(s)} single) = "
              f"{kn} known outcome + {len(kept) - kn} unknown outcome")
        print(f"  reconciled: {sum(why.values())} + {len(kept)} = {sum(why.values()) + len(kept)}")
    dev = [c for c in cases if not c["reason"] and c["date"] in DEV]
    later = [c for c in cases if not c["reason"] and c["date"] not in DEV]
    bd = known(dev)
    dates = [d for d in DEV if bd.get(d)]
    print("\nDevelopment cases with known outcome, by date (reply = wearer start within 3 s)")
    print("date tags recs n overlapped single reply_overlapped reply_single "
          "unknown_overlapped unknown_single")
    for d in DEV:
        cs = bd.get(d, [])
        unk = [c for c in dev if c["date"] == d and c["y"] is None]
        o, s = table(cs)
        print(d, len({c["c"].tag for c in cs}), len({(c["c"].tag, c["c"].rec) for c in cs}),
              len(cs), len(o), len(s), sum(c["y"] for c in o), sum(c["y"] for c in s),
              sum(c["cue"] for c in unk), sum(1 - c["cue"] for c in unk))
    print("\nBy tag view (stratum of the MH contrast)")
    print("date tag overlapped single reply_overlapped reply_single")
    for (d, t), cs in sorted(by_tag([c for d in dates for c in bd[d]]).items()):
        o, s = table(cs)
        print(d, t, len(o), len(s), frac(o) if o else "-", frac(s) if s else "-")
    res = lodo(bd, dates)
    print("\nLeave-one-date-out Brier (development)")
    print("date n brier_base brier_cue gain coef_overlapped")
    for d in dates:
        r = res[d]
        print(d, r["n"], f"{r['b0']:.9f} {r['b1']:.9f} {r['gain']:+.9f} {r['coef']:+.9f}")
    g = mean_gain(res)
    rd = mh_tag(bd, dates)
    lo, hi = bootstrap_mh(bd, dates, 2000, SEED)
    print(f"date-mean gain {g:+.9f}; positive on {sum(r['gain'] > 0 for r in res.values())}/{len(res)}; "
          f"coef > 0 in {sum(r['coef'] > 0 for r in res.values())}/{len(res)} folds")
    print(f"MH risk difference overlapped - single, tag-stratified {rd:+.9f} "
          f"(date bootstrap 95% {lo:+.4f} to {hi:+.4f}); date-stratified {mh_date(bd, dates):+.9f}")
    allk = [c for d in dates for c in bd[d]]
    o, s = table(allk)
    print(f"pooled: overlapped {frac(o)}, single {frac(s)}")
    p = None
    if nshuf:
        null = shuffle_null(bd, dates, nshuf, SEED)
        p = sum(v >= g for v in null) / nshuf
        print(f"within tag-and-REC shuffle: null mean {statistics.mean(null):+.6f}, "
              f"95th pct {sorted(null)[int(0.95 * nshuf) - 1]:+.6f}, p = {p:.4f}")
    dom = max(dates, key=lambda d: len(bd[d]))
    rest = [d for d in dates if d != dom]
    dres = lodo(bd, rest)
    print(f"\nDominant date {dom} ({len(bd[dom])} cases) dropped from training and testing, refit:")
    for d in rest:
        print(" ", d, f"{dres[d]['gain']:+.9f} coef {dres[d]['coef']:+.9f}")
    rk = [c for d in rest for c in bd[d]]
    ro, rs = table(rk)
    print(f"  date-mean gain {mean_gain(dres):+.9f}; tag-stratified MH {mh_tag(bd, rest):+.9f}; "
          f"overlapped {frac(ro) if ro else '0/0'}, single {frac(rs)}")
    for b in (1, 0):
        bb = known(dev, b)
        rb = lodo(bb, [d for d in DEV if bb.get(d)])
        print(f"Bound, unknown outcomes coded {b}: n={sum(len(v) for v in bb.values())}, "
              f"date-mean gain {mean_gain(rb):+.9f}, tag-stratified MH {mh_tag(bb, list(bb)):+.9f}")
    print("\nDescriptive (not scored)")
    cl = [c for c in allk if c["cue"] or c["close"]]
    co = [c for c in cl if not c["cue"]]
    print(f"  rival class, single cue within {CLOSE:g} s of the previous non-wearer coda end: "
          f"{frac(co)}; overlapped {frac(o)}; tag-stratified MH overlapped - close "
          f"{mh_groups(by_tag(cl).values()):+.9f}")
    print(f"  overlapped cases with an unknown IPI (cue or partner): {sum(c['unk_ipi'] for c in o)}/{len(o)}")
    v = verdict(bd, dates, res, p, dres)
    print(f"\nVERDICT (development): {v}"
          + ("" if nshuf else " [shuffle skipped: p unknown, so supported is not possible]"))
    lk = known(later)
    if lk:
        X0, X1, y = mats(allk)
        m0, m1 = fit(X0, y), fit(X1, y)
        print(f"\nSecondary (spent dates), model trained on all development cases, coef {m1[2][-1]:+.9f}")
        print("date n overlapped single reply_overlapped reply_single gain")
        gl = []
        for d in sorted(lk):
            cs = lk[d]
            T0, T1, yt = mats(cs)
            gain = float(np.mean((predict(m0, T0) - yt) ** 2) - np.mean((predict(m1, T1) - yt) ** 2))
            gl.append(gain)
            lo_, ls_ = table(cs)
            print(d, len(cs), len(lo_), len(ls_), sum(c["y"] for c in lo_), sum(c["y"] for c in ls_),
                  f"{gain:+.9f}")
        print(f"  date-mean gain {statistics.mean(gl):+.9f}")
    if diag:
        diagnostics(streams, allk, dates)
    if details:
        print("\nOverlapped cases: tag row date y partner_rows")
        for c in dev + later:
            if c["cue"]:
                print(c["c"].tag, c["c"].row, c["date"], c["y"], ",".join(map(str, c["partners"])))


# ---------------------------------------------------------------- self-tests

def _mk(row, focal, start, n=5, gap=0.2, ipi=3.0, tag="t", rec="r"):
    return Coda(row, tag, rec, focal, start, [gap] * (n - 1), ipi)


def self_test():
    # Base scene: wearer W ends at 2.3; D (non-wearer) 3.0-3.76; C 3.5-4.3 overlaps D.
    W = _mk(1, 1, 1.5)
    D = _mk(2, 0, 3.0, gap=0.19, ipi=4.0)
    C = _mk(3, 0, 3.5, ipi=5.0)
    R = _mk(4, 1, C.end + 1.0)
    Z = _mk(5, 0, C.end + 10.0, ipi=6.0)
    base = [W, D, C, R, Z]
    # 1. Selection path: overlapped case with a reply; D itself abstains (C in progress).
    e = case(C, base)
    assert e["reason"] is None and e["cue"] == 1 and e["y"] == 1 and len(e["x"]) == 6, e
    assert case(D, base)["reason"] == "other voice still calling at t0"
    assert case(C, [W, C, R, Z])["cue"] == 0
    # 2. Later marks (also flagged ones beyond the target, and non-wearer codas starting
    #    after t0) cannot change features, cue or eligibility.
    later = [_mk(10 + k, k % 2, C.end + H + 0.5 + 0.4 * k, ipi=9.0) for k in range(8)]
    for x in later:
        x.flag = True
    e2 = case(C, [W, D, C, Z] + later)
    assert e2["x"] == e["x"] and e2["cue"] == 1 and e2["reason"] is None
    late0 = _mk(21, 0, C.end + 0.001, ipi=9.0)
    late1 = _mk(22, 1, C.end + 0.001)
    for extra in (late0, late1):
        e3 = case(C, base + [extra])
        assert e3["x"] == e["x"] and e3["cue"] == 1 and e3["reason"] is None, "post-t0 coda leaked"
    # 3. A partner that has not finished by t0 is never a partner: the case abstains.
    Dlong = _mk(2, 0, 3.0, n=9, gap=0.2, ipi=4.0)  # ends 4.6 > t0 = 4.3
    assert case(C, [W, Dlong, C, R, Z])["reason"] == "other voice still calling at t0"
    # 4. Echo and close-voice screens.
    echo = _mk(2, 0, 3.2, gap=0.2005, ipi=5.0)
    assert case(C, [W, echo, C, R, Z])["reason"] == "overlap may be echo"
    assert case(C, [W, _mk(2, 0, 3.0, gap=0.19, ipi=5.05), C, R, Z])["reason"] == "overlap with close voice"
    ue = case(C, [W, _mk(2, 0, 3.0, gap=0.19, ipi=None), C, R, Z])
    assert ue["cue"] == 1 and ue["unk_ipi"] == 1
    # 5. Wearer timing rules.
    assert case(_mk(3, 0, 2.0, ipi=5.0), [W, Z])["reason"] == "cue overlaps wearer coda"
    Dw = _mk(2, 0, 2.0, n=10, gap=0.2, ipi=4.0)  # starts before W ends (2.3), ends 3.8
    assert case(C, [W, Dw, C, R, Z])["reason"] == "partner overlaps wearer coda"
    Wd = _mk(6, 1, 3.1, n=2, gap=0.1)  # wearer starts during the episode, ends 3.2
    assert case(C, [W, D, Wd, C, R, Z])["reason"] in ("partner overlaps wearer coda",
                                                      "wearer already calling")
    Wd2 = _mk(6, 1, 4.2, n=3, gap=0.4)  # wearer starts during C, still calling at t0
    assert case(C, [W, D, C, Wd2, R, Z])["reason"] == "wearer already calling"
    assert case(_mk(3, 0, 40.0, ipi=5.0), [W, Z])["reason"] == "no recent wearer coda"
    # Post hoc fix 2: cue [3.0, 3.8] with a wearer coda [2.9, 4.9] that started before
    # the cue and is still running at the cue start and at t0.
    C2 = _mk(3, 0, 3.0, ipi=5.0)
    Wrun = _mk(6, 1, 2.9, n=11)
    assert (C2.start, C2.end, Wrun.start, Wrun.end) == (3.0, 3.8, 2.9, 4.9)
    assert case(C2, [W, C2, Z])["reason"] is None
    assert case(C2, [W, Wrun, C2, Z])["reason"] == "wearer already calling"
    # ... also when it started before an overlap partner and runs into the episode
    Wrun2 = _mk(6, 1, 2.9, n=3)  # 2.9-3.3, running at D's start 3.0, finished by t0
    assert case(C, [W, Wrun2, D, C, R, Z])["reason"] in ("partner overlaps wearer coda",
                                                         "wearer already calling")
    Wrun3 = _mk(6, 1, 2.95, n=10)  # 2.95-4.75: still running at t0 = 4.3
    assert case(C, [W, Wrun3, D, C, R, Z])["reason"] == "wearer already calling"
    # 6. Flagged rows block the case wherever they sit (history or target), and the
    #    flag is never overridden by window boundaries.
    for who in ("W", "D", "C"):
        sc = {"W": _mk(1, 1, 1.5), "D": _mk(2, 0, 3.0, gap=0.19, ipi=4.0), "C": _mk(3, 0, 3.5, ipi=5.0)}
        sc[who].flag = True
        assert case(sc["C"], [sc["W"], sc["D"], sc["C"], R, Z])["reason"] == "duplicate in history", who
    R2 = _mk(4, 1, C.end + 1.0)
    R2.flag = True
    assert case(C, [W, D, C, R2, Z])["reason"] == "duplicate in target"
    # 7. Coverage: no annotation after the horizon -> unknown, never a non-reply.
    assert case(C, [W, D, C])["y"] is None
    assert case(C, [W, D, C, Z])["y"] == 0
    # Post hoc fix 4: the next annotated coda must start within 30 s after the horizon.
    # Z starts 10 s after t0 (7 s after the horizon); move it to 33.0 (edge) and 33.5 s.
    for dz, want in ((H + COVER, 0), (H + COVER + 0.5, None), (H + 1000.0, None)):
        Zx = _mk(5, 0, C.end + dz, ipi=6.0)
        assert case(C, [W, D, C, Zx])["y"] == want, dz
        assert case(C, [W, D, C, Zx], cover_any=True)["y"] == 0, dz  # earlier rule
    assert case(C, [W, D, C, _mk(5, 1, C.end + H + 0.5)])["y"] == 0  # any role counts
    # 8. Features use only finished codas: counts of others in 30 s and 10 s windows.
    old = _mk(7, 0, -20.0, ipi=7.0)  # ends -19.2: inside 30 s, outside 10 s
    e8 = case(C, [old, W, D, C, R, Z])
    assert e8["x"][3] == e["x"][3] + 1 and e8["x"][4] == e["x"][4]
    assert e["x"][4] == 1 and e["x"][3] == 2
    # 9. Duplicate flagging marks both sides.
    a = _mk(1, 1, 0.0, tag="x")
    b = _mk(1, 0, 50.0, gap=0.2015, tag="y")
    c = _mk(2, 0, 60.0, gap=0.205, tag="y")
    flag_duplicates([a, b, c], {"x": "d", "y": "d"})
    assert a.flag and b.flag and not c.flag
    # 11. Post hoc fix 1: incomplete gap vectors (S19A stores at most 40 ICIs).
    r54 = {f"ICI{k}": "0.1" for k in range(1, 41)}
    assert len(read_gaps(r54, 54)) == 40 and len(read_gaps(r54, 41)) == 40
    assert len(read_gaps(dict(r54, ICI7=""), 41)) == 6
    # Post hoc fix 5: a stored 0 within ICI1..ICI(n-1) is missing; beyond n-1 it is padding.
    assert len(read_gaps(dict(r54, ICI3="0.0"), 10)) == 2
    assert len(read_gaps(dict(r54, ICI3="0.0"), 10, zero_real=True)) == 9  # earlier rule
    assert len(read_gaps(dict(r54, ICI10="0"), 10)) == 9  # ICI10 not needed by 10 clicks
    assert len(read_gaps(dict(r54, ICI40="0.0"), 54)) == 39  # like sw061b row 396
    zr = dict({f"ICI{k}": "0.2" for k in range(1, 5)}, ICI3="0.0")
    Cz = Coda(3, "t", "r", 0, 3.5, read_gaps(zr, 5), 5.0, n=5)
    assert not Cz.complete and case(Cz, [W, D, Cz, R, Z])["reason"] == "coda end unknown"
    Dz = Coda(2, "t", "r", 0, 3.0, read_gaps(zr, 5), 4.0, n=5)  # zero-gap partner
    assert case(C, [W, Dz, C, R, Z])["reason"] == "coda end unknown"
    Cr = Coda(3, "t", "r", 0, 3.5, read_gaps(zr, 5, zero_real=True), 5.0, n=5)
    assert Cr.complete and case(Cr, [W, D, Cr, R, Z])["reason"] is None
    Cinc = Coda(3, "t", "r", 0, 3.5, [0.2] * 4, 5.0, n=9)  # 9 clicks, 4 gaps known
    assert not Cinc.complete and Cinc.end == C.end
    assert case(Cinc, [W, D, Cinc, R, Z])["reason"] == "coda end unknown"
    Winc = Coda(1, "t", "r", 1, 1.5, [0.2] * 4, 3.0, n=50)  # wearer, end unknown
    assert case(C, [Winc, D, C, R, Z])["reason"] == "coda end unknown"
    Dinc = Coda(2, "t", "r", 0, 3.0, [0.19] * 4, 4.0, n=45)
    assert case(C, [W, Dinc, C, R, Z])["reason"] == "coda end unknown"
    # bounded by the next wearer start more than 30 s before t0: no longer relevant
    global UNBOUNDED
    Wold = Coda(8, "t", "r", 1, -60.0, [0.2] * 4, 3.0, n=50)
    Wnext = _mk(9, 1, -40.0)
    bound_ends([Wold, Wnext, W])
    assert Wold.end_hi == -50.0  # post hoc fix 6: start + REACH comes first
    assert case(C, [Wold, Wnext, W, D, C, R, Z])["reason"] is None
    bound_ends([Wold, W])  # next wearer start 1.5
    assert Wold.end_hi == -50.0 and case(C, [Wold, W, D, C, R, Z])["reason"] is None
    UNBOUNDED = True  # earlier rule: only the next wearer start bounds it
    assert Wold.end_hi == 1.5 and case(C, [Wold, W, D, C, R, Z])["reason"] == "coda end unknown"
    UNBOUNDED = False
    # Post hoc fix 6: an incomplete non-wearer coda ends by start + REACH (10 s). With
    # t0 = 4.3 it matters only if it started at or after t0 - LOOK - REACH = -35.7
    # (test points kept off that float edge).
    for st, want in ((-35.6, "coda end unknown"), (-20.0, "coda end unknown"),
                     (-35.8, None), (-1000.0, None)):
        Xf = Coda(6, "t", "r", 0, st, [0.2] * 4, 7.0, n=20)
        assert Xf.end_hi == st + REACH
        assert case(C, [Xf, W, D, C, R, Z])["reason"] == want, st
        UNBOUNDED = True  # earlier rule: any earlier start blocks
        assert Xf.end_hi == math.inf and case(C, [Xf, W, D, C, R, Z])["reason"] == "coda end unknown"
        UNBOUNDED = False
    # the cue itself, a wearer anchor and a partner still abstain whatever the bound
    for UNBOUNDED in (False, True):
        assert case(Cinc, [W, D, Cinc, R, Z])["reason"] == "coda end unknown"
        assert case(C, [Winc, D, C, R, Z])["reason"] == "coda end unknown"
        assert case(C, [W, Dinc, C, R, Z])["reason"] == "coda end unknown"
    UNBOUNDED = False
    # Post hoc sensitivity --positive-gaps: first n - 1 positive ICIs in column order
    rz = dict({f"ICI{k}": "0" for k in range(1, 41)}, ICI1="0.1", ICI2="0.2", ICI4="0.3",
              ICI9="0.4", ICI40="6.95")
    assert read_gaps(rz, 5) == [0.1, 0.2]                       # primary: stops at the 0
    assert positive_gaps(rz, 5, 1.0) == [0.1, 0.2, 0.3, 0.4]    # skips the 0, not the 6.95
    assert positive_gaps(rz, 5, 1.0 + 2e-7) is None             # Duration must agree
    assert positive_gaps(rz, 7, 7.95) is None                   # too few positives (like 396)
    assert positive_gaps(dict(rz, ICI3="nan"), 5, 1.0) == [0.1, 0.2, 0.3, 0.4]
    Cp = Coda(3, "t", "r", 0, 3.5, positive_gaps(dict(rz, ICI1="0.2", ICI2="0.2", ICI4="0.2",
                                                  ICI9="0.2"), 5, 0.8), 5.0, n=5)
    assert Cp.complete and Cp.rhythm and abs(Cp.end - 4.3) < 1e-12
    assert case(Cp, [W, D, Cp, R, Z])["reason"] is None
    # --duration-end: a zero-gap coda with a Duration has a known end but no rhythm match
    Cd = Coda(3, "t", "r", 0, 3.5, read_gaps(zr, 5), 5.0, n=5, dur=0.8)
    assert Cd.complete and not Cd.rhythm and abs(Cd.end - 4.3) < 1e-12
    assert case(Cd, [W, D, Cd, R, Z])["reason"] is None
    assert not same_rhythm(Cd, C)
    assert not same_rhythm(Cinc, Coda(4, "t", "r", 0, 9.0, [0.2] * 4, 5.0, n=9))
    # 12. Post hoc fix 3: exact IPI band edges. A pair exactly 0.10 ms apart is a close
    #     voice (inclusive edge); one 1/120 ms grid step further is not.
    assert voice_exact(["3.0083333", "3.1083333", "3.2", "nan", "", "65535"]) == Fraction("3.1083333")
    assert voice_exact(["3.2", "3.1", "3.0", "3.3"]) == Fraction(63, 20)
    assert voice_exact(["3.0", "65535", "nan"]) is None
    def ipi_pair(a, b):
        return (Coda(2, "t", "r", 0, 3.0, [0.19] * 4, float(a), ipi_x=Fraction(a)),
                Coda(3, "t", "r", 0, 3.5, [0.2] * 4, float(b), ipi_x=Fraction(b)))
    for a, b, want in (("3.0083333", "3.1083333", True), ("3.2", "3.1", True),
                       ("3.144", "3.244", True), ("3.0", "3.1000001", False),
                       ("3.0", "3.1083333", False), ("3.0", "3.108", False)):
        Dx, Cx = ipi_pair(a, b)
        assert close_voice(Dx, Cx) is want, (a, b)
        assert (case(Cx, [W, Dx, Cx, R, Z])["reason"] == "overlap with close voice") is want, (a, b)
    # float rule kept only as a labelled sensitivity: it agrees on this edge
    Dx, Cx = ipi_pair("3.0083333", "3.1083333")
    assert close_voice(Dx, Cx, exact=False)
    # 10. Verdict direction: synthetic forward is supported, reverse is not; and a cue
    #     present on one date only is an evidence gap.
    for sign, want in ((+1, "supported"), (-1, "fails")):
        rng = random.Random(1)
        bd = {}
        for d in range(5):
            cs = []
            for _ in range(200):
                s = rng.random() < 0.5
                x = [rng.gauss(0, 1) for _ in range(6)]
                pr = 1 / (1 + math.exp(-(0.3 * x[0] + sign * 1.5 * (1 if s else -1))))
                cs.append(dict(x=x, cue=int(s), y=int(rng.random() < pr), date=d,
                               c=_mk(0, 0, 0, tag=str(rng.randrange(3)), rec=str(rng.randrange(10)))))
            bd[d] = cs
        ds = list(bd)
        res = lodo(bd, ds)
        null = shuffle_null(bd, ds, 20, 2)
        p = sum(v >= mean_gain(res) for v in null) / 20
        dom = lodo(bd, ds[1:])
        got = verdict(bd, ds, res, p, dom)
        assert got == want, (sign, got)
        # 11. A skipped shuffle (p unknown) can never give "supported".
        assert verdict(bd, ds, res, None, dom) == ("inconclusive" if sign == 1 else "fails")
        if sign == 1:
            for d in ds[1:]:
                for c_ in bd[d]:
                    c_["cue"] = 0
            assert verdict(bd, ds, res, p, dom) == "evidence gap"
    print("self-test passed: selection path, look-ahead, partner screens, wearer rules, "
          "duplicates, coverage, features, incomplete gap vectors, wearer running into the cue, "
          "exact IPI band edges, 30 s coverage rule, stored 0 gaps, 10 s end bound (and the earlier "
          "unbounded rule), Duration-end sensitivity, first-positive-gap sensitivity, verdict direction, skipped shuffle never supported")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--cases", help="write every candidate's disposition to this TSV")
    ap.add_argument("--diagnostics", action="store_true",
                    help="post hoc review diagnostics (reported only, not scored)")
    ap.add_argument("--coverage-any", action="store_true",
                    help="sensitivity: earlier coverage rule (any later coda in the REC)")
    ap.add_argument("--zero-gaps-real", action="store_true",
                    help="sensitivity: earlier rule, a stored 0 ICI is a real 0 s gap")
    ap.add_argument("--unbounded-end", action="store_true",
                    help="sensitivity: earlier rule, an incomplete non-wearer coda's end is unbounded")
    ap.add_argument("--duration-end", action="store_true",
                    help="sensitivity: a zero-gap coda ends at TsTo + S19A Duration")
    ap.add_argument("--positive-gaps", action="store_true",
                    help="post hoc sensitivity: restore a zero-gap coda from the first "
                         "nClicks - 1 positive ICIs when they sum to Duration (1e-7 s)")
    a = ap.parse_args()
    global ZERO_REAL, UNBOUNDED, DURATION_END, POSITIVE_GAPS
    ZERO_REAL, UNBOUNDED, DURATION_END = a.zero_gaps_real, a.unbounded_end, a.duration_end
    POSITIVE_GAPS = a.positive_gaps
    if a.self_test:
        self_test()
        return
    analyse(a.root, a.shuffles, a.details, a.cases, a.diagnostics, a.coverage_any)


if __name__ == "__main__":
    main()
