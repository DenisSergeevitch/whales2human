# T-889 content check (PR #889; uses the T-865 readers merged with #865). Within the #737 /
# T-865 wearer own-cycle Cox model, splits heard other-voice onsets (first click in (t-1, t]) by whether their first
# gap, known by t, matches the wearer's own last opening within a band (0.15 by default).
# It compares matched with unmatched onsets and guards with the same split for onsets the
# wearer cannot have heard yet, in (t, t+1]. Scores S19A (date jackknife) and, if xlrd is
# installed, the May 2018 S04 worksheets (cluster bootstrap), once each.
# Plan: experiments/content-match-plan.md.
"""Usage: python3 -I experiments/content_match.py DIR | --test"""

__version__ = "1.3"

import bisect
import collections
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
import lead_placebo as L  # noqa: E402

BAND = 0.15


def log(fn, msg):
    print(f"[{fn}] {msg}")


def kind(g, g_w, band):
    """'match' / 'unmatch' for a known first gap g against the wearer's opening g_w."""
    return "match" if abs(g - g_w) <= band * g_w else "unmatch"


class Onsets:
    """Other-voice onsets of one unit: start, second click (or None), first gap (or None)."""

    def __init__(self, rows):
        o = sorted((w.start, w.clicks[1] if len(w.clicks) > 1 else None,
                    w.gaps[0] if w.gaps else None) for w in rows if w.focal == 0)
        self.o = o
        self.starts = [x[0] for x in o]

    def window(self, lo, hi):
        """Onsets with start in (lo, hi]."""
        return self.o[bisect.bisect_right(self.starts, lo):bisect.bisect_right(self.starts, hi)]


def heard(on, t, g_w, band):
    z = {"match": 0.0, "unmatch": 0.0, "unknown": 0.0}
    for _, second, g in on.window(t - L.SEC, t):
        z["unknown" if second is None or second > t else kind(g, g_w, band)] = 1.0
    return [z["match"], z["unmatch"], z["unknown"]]


def unheard(on, t, g_w, band):
    z = {"match": 0.0, "unmatch": 0.0}
    for _, _, g in on.window(t, t + L.SEC):
        if g is not None:
            z[kind(g, g_w, band)] = 1.0
    return [z["match"], z["unmatch"]]


def build_sets(ivs, tags, onsets, gw, cue, band):
    """Like lead_placebo.risk_sets, with a content cue that needs the risk member's own g_w."""
    by_stratum = collections.defaultdict(list)
    for iv in ivs:
        by_stratum[iv[5]].append(iv)
    sets = []
    for stratum, members in by_stratum.items():
        for i, (_, _, L_i, ev, _, _, cl) in enumerate(members):
            if not ev:
                continue
            rs = []
            for k in [i] + [k for k in range(len(members)) if k != i]:
                unit, E, Lk = members[k][:3]
                if Lk < L_i:
                    continue
                t = E + L_i
                rs.append(cue(onsets[unit], t, gw[(unit, E)], band) + L.base_x(tags[unit], t))
            sets.append((stratum, rs, cl))
    return sets


def screen_rows(rows):
    """T-865 shared-click screen: drop other rows with any click within 1 ms of a wearer click."""
    tol = L.U // 1000
    wc = collections.defaultdict(list)
    for w in rows:
        if w.focal == 1:
            wc[w.unit] += w.clicks
    for u in wc:
        wc[u].sort()

    def hit(w):
        lst = wc.get(w.unit, [])
        for c in w.clicks:
            i = bisect.bisect_left(lst, c - tol)
            if i < len(lst) and lst[i] <= c + tol:
                return True
        return False
    return [w for w in rows if not (w.focal == 0 and hit(w))]


def by_unit(rows, cls):
    d = collections.defaultdict(list)
    for w in rows:
        d[w.unit].append(w)
    return {u: cls(rs) for u, rs in d.items()}


def score(label, rows, ivs, date, interval_fn, min_dates_all, wearer=None):
    """Fit content and placebo models; return verdict. interval_fn(sets, k, stat) -> (lo, hi).
    wearer (tag -> IDN), if given, adds a leave-one-wearer-out jackknife (audit addendum)."""
    fn = "score"
    tags = by_unit(rows, L.Tag)
    gw = {(w.unit, w.end): w.gaps[0] for w in rows if w.focal == 1 and w.complete}

    def models(onsets, band, ivs_=ivs, with_ci=True):
        sc = build_sets(ivs_, tags, onsets, gw, heard, band)
        sp = build_sets(ivs_, tags, onsets, gw, unheard, band)
        bc, bp = L.fit(sc, 7), L.fit(sp, 6)
        dc, dp = bc[0] - bc[1], bp[0] - bp[1]
        ci = interval_fn(sc, 7, lambda b: b[0] - b[1]) if with_ci else (float("nan"),) * 2
        return sc, sp, bc, bp, dc, dp, ci

    on = by_unit(rows, Onsets)
    sc, sp, bc, bp, dc, dp, (lo, hi) = models(on, BAND)
    oe = {name: L.o_e(sc, c) for c, name in enumerate(("match", "unmatch", "unknown"))}
    oeL = {name: L.o_e(sp, c) for c, name in enumerate(("match", "unmatch"))}
    log(fn, f"{label} heard: " + "; ".join(f"{k} {o:.0f}/{e:.2f} HR {math.exp(b):.2f}"
                                           for (k, (o, e)), b in zip(oe.items(), bc)))
    log(fn, f"{label} unheard placebo: " + "; ".join(
        f"{k} {o:.0f}/{e:.2f} HR {math.exp(b):.2f}" for (k, (o, e)), b in zip(oeL.items(), bp)))
    log(fn, f"{label} HR_match/HR_unmatch heard {math.exp(dc):.2f} [{math.exp(lo):.2f}, "
        f"{math.exp(hi):.2f}]; unheard placebo {math.exp(dp):.2f}")
    per = collections.defaultdict(list)
    for s in sc:
        per[date[s[0]]].append(s)
    scored = fav = 0
    for d, ss in sorted(per.items(), key=lambda kv: kv[0][-4:] + kv[0][3:5] + kv[0][:2]):
        (om, em), (ou, eu) = L.o_e(ss, 0), L.o_e(ss, 1)
        rm, ru = (om / em if em else float("nan")), (ou / eu if eu else float("nan"))
        mark = ""
        # A date is informative only if both categories had expected exposure (review fix:
        # comparing with NaN used to count such dates as "against").
        if len(ss) >= 10 and em > 0 and eu > 0:
            scored += 1
            if rm > ru:
                fav += 1
                mark = "content"
            else:
                mark = "against"
        log(fn, f"  {d} {len(ss):4d} | match {om:3.0f}/{em:6.2f} = {rm:.2f} | "
            f"unmatch {ou:3.0f}/{eu:6.2f} = {ru:.2f} | {mark}")
    dates_ok = fav == scored if min_dates_all else 2 * fav >= scored
    if len(sc) < 100 or oe["match"][1] < 15 or oe["unmatch"][1] < 15:
        v = "evidence gap"
    elif dc > 0 and lo > 0 and dc > dp and dates_ok:
        v = "content supported"
    elif (lo <= 0 <= hi or dc <= 0) and math.exp(hi) < 1.5:
        v = "content refuted"
    else:
        v = "inconclusive"
    log(fn, f"{label} dates favouring content: {fav} of {scored} scored")
    log(fn, f"{label} VERDICT: {v}")
    drops = []
    for d in sorted(per):
        b = L.fit([s for s in sc if date[s[0]] != d], 7)
        drops.append(f"{d} {math.exp(b[0] - b[1]):.2f}")
    log(fn, f"{label} heard ratio leaving out one date: " + ", ".join(drops))
    if wearer:
        se = L.jackknife(sc, wearer, 7, lambda b: b[0] - b[1])
        log(fn, f"{label} wearer jackknife ({len({wearer[s[0]] for s in sc})} wearers): "
            f"{math.exp(dc):.2f} [{math.exp(dc - 1.96 * se):.2f}, {math.exp(dc + 1.96 * se):.2f}]")

    for band in (0.10, 0.25):
        _, _, _, _, d1, d2, _ = models(on, band, with_ci=False)
        log(fn, f"{label} band {band:.2f}: heard {math.exp(d1):.2f}, placebo {math.exp(d2):.2f}")
    _, _, _, _, d1, d2, _ = models(by_unit(screen_rows(rows), Onsets), BAND, with_ci=False)
    log(fn, f"{label} shared-click screen: heard {math.exp(d1):.2f}, placebo {math.exp(d2):.2f}")
    if any(iv[5] == "sw061b" for iv in ivs):
        _, _, _, _, d1, d2, _ = models(on, BAND, [iv for iv in ivs if iv[5] != "sw061b"],
                                       with_ci=False)
        log(fn, f"{label} without sw061b: heard {math.exp(d1):.2f}, placebo {math.exp(d2):.2f}")
    return v


def run(d):
    fn = "run"
    rows, date = L.load(d)
    L.flag_duplicates(rows, date)
    ivs, _ = L.build_intervals(rows, date)
    s = L.risk_sets(ivs, by_unit(rows, L.Tag), [(-1, 0)])
    O, E = L.o_e(s, 0)
    if not (len(ivs) == 1002 and len(s) == 959 and O == 262 and abs(E - 135.90) <= 0.01):
        sys.exit(f"[{fn}] S19A gate FAILED")
    log(fn, "S19A gate: PASSED (1002 intervals, 959 events, O 262, E_own 135.90)")

    def jk(sets, k, stat):
        b = stat(L.fit(sets, k))
        se = L.jackknife(sets, date, k, stat)
        return b - 1.96 * se, b + 1.96 * se
    import csv
    with open(os.path.join(d, "S19A/dswp-2014-2016-retagged-maor-2025.csv"),
              newline="", encoding="utf-8-sig") as fh:
        idn = {i + 2: r["IDN"].strip() for i, r in enumerate(csv.DictReader(fh))}
    wearer = {}
    for w in rows:
        if w.focal == 1:
            wearer.setdefault(w.tag, idn[w.line])
    score("S19A", rows, ivs, date, jk, min_dates_all=False, wearer=wearer)

    try:
        import xlrd  # noqa: F401
    except ImportError:
        log(fn, "xlrd not installed: S04 transfer skipped")
        return
    import lead_placebo_may as M
    mrows = M.load(d)
    L.flag_duplicates(mrows, M.DATES)
    mivs, _ = L.build_intervals(mrows, M.DATES)
    s = L.risk_sets(mivs, by_unit(mrows, L.Tag), [(-1, 0)])
    O, E = L.o_e(s, 0)
    if not (len(mivs) == 258 and len(s) == 248 and O == 53 and abs(E - 28.14) <= 0.01):
        sys.exit(f"[{fn}] S04 gate FAILED")
    log(fn, "S04 gate: PASSED (258 intervals, 248 events, O 53, E_own 28.14)")
    score("S04", mrows, mivs, M.DATES, lambda sets, k, stat: M.boot(sets, mivs, stat, k),
          min_dates_all=True)


def self_test():
    fn = "self_test"
    L.U = L.SEC = 1000
    assert kind(115, 100, 0.15) == "match" and kind(116, 100, 0.15) == "unmatch"
    assert kind(85, 100, 0.15) == "match" and kind(84, 100, 0.15) == "unmatch"

    class W:
        pass
    rows = []
    for start, gap in ((9000, 100), (9500, 300), (9950, 100)):
        w = W()
        w.focal, w.start, w.clicks, w.gaps = 0, start, [start, start + gap], [gap]
        rows.append(w)
    on = Onsets(rows)
    # At t = 10000: onset 9000 is outside (t-1, t]; 9500 known, unmatched; 9950 second click
    # at 10050 > t, so unknown even though its gap would match.
    assert heard(on, 10000, 100, 0.15) == [0.0, 1.0, 1.0]
    # An onset exactly at t is in the window, but its second click (9100) is not yet known.
    assert heard(on, 9000, 100, 0.15) == [0.0, 0.0, 1.0]
    assert heard(on, 9100, 100, 0.15) == [1.0, 0.0, 0.0]
    # The placebo looks only at (t, t+1] and uses the whole first gap.
    assert unheard(on, 9400, 100, 0.15) == [1.0, 1.0] and unheard(on, 9950, 100, 0.15) == [0.0, 0.0]
    log(fn, "all self-tests passed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--test":
        self_test()
    else:
        run(sys.argv[1])
