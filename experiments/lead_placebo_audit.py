# T-865 audit addendum (PR #865), post hoc and exploratory, as frozen in
# experiments/lead-placebo-plan.md ("Audit addendum"). On S19A it runs three checks:
# A1 groups the lag-minus-lead estimate by wearer identity instead of date (some whales
# carried tags on several dates); A2 splits heard and unheard onsets by whether their
# pulse interval looks like the wearer's (possible second annotations of the wearer's own
# codas); A3 shifts every other-voice onset by +-2, 10 and 50 ms and counts changed
# decisions. Uses the gate-checked readers of lead_placebo.py. Standard library only.
"""Usage: python3 -I experiments/lead_placebo_audit.py DIR"""

__version__ = "1.0"

import csv
import math
import os
import statistics
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
import lead_placebo as L  # noqa: E402


def log(fn, msg):
    print(f"[{fn}] {msg}")


class Cues:
    """Minimal stand-in for lead_placebo.Tag when only onset times are needed."""

    def __init__(self, on):
        self.on = sorted(on)


def row_ipi(r):
    vals = []
    for k in range(1, 41):
        s = r[f"IPI{k}"].strip()
        if s:
            v = Fraction(s)
            if 0 < v < 20:
                vals.append(v)
    return statistics.median(vals) if vals else None


def jk(sets, group, k, stat):
    lo_hi = []
    b = stat(L.fit(sets, k))
    se = L.jackknife(sets, group, k, stat)
    lo_hi.append((b - 1.96 * se, b + 1.96 * se))
    return b, se, lo_hi[0]


def run(d):
    fn = "run"
    rows, date = L.load(d)
    L.flag_duplicates(rows, date)
    ivs, _ = L.build_intervals(rows, date)
    tags = {}
    for w in rows:
        tags.setdefault(w.tag, []).append(w)
    base = {t: L.Tag(rs) for t, rs in tags.items()}
    s = L.risk_sets(ivs, base, [(-1, 0)])
    O, E = L.o_e(s, 0)
    if not (len(ivs) == 1002 and len(s) == 959 and O == 262 and abs(E - 135.90) <= 0.01):
        sys.exit(f"[{fn}] S19A gate FAILED")
    log(fn, "gate: PASSED (1002 intervals, 959 events, O 262, E_own 135.90)")

    with open(os.path.join(d, "S19A/dswp-2014-2016-retagged-maor-2025.csv"),
              newline="", encoding="utf-8-sig") as fh:
        raw = list(csv.DictReader(fh))
    by_line = {i + 2: r for i, r in enumerate(raw)}
    wearer = {}
    for w in rows:
        if w.focal == 1:
            wearer.setdefault(w.tag, by_line[w.line]["IDN"].strip())

    # A1: leave-one-wearer-out jackknife of delta in the primary model
    sets = L.risk_sets(ivs, base, [(-1, 0), (0, 1)])
    stat = lambda b: b[0] - b[1]  # noqa: E731
    b, se_d, (lo_d, hi_d) = jk(sets, date, 6, stat)
    _, se_w, (lo_w, hi_w) = jk(sets, wearer, 6, stat)
    log(fn, f"A1 delta: HR_lag/HR_lead {math.exp(b):.2f}; date jackknife [{math.exp(lo_d):.2f}, "
        f"{math.exp(hi_d):.2f}] ({len({date[x[0]] for x in sets})} groups); wearer jackknife "
        f"[{math.exp(lo_w):.2f}, {math.exp(hi_w):.2f}] ({len({wearer[x[0]] for x in sets})} groups)")
    names = {}
    for w in rows:
        if w.focal == 1:
            names.setdefault(wearer[w.tag], by_line[w.line]["Name"].strip())
    for idn in sorted({wearer[x[0]] for x in sets}):
        sub = [x for x in sets if wearer[x[0]] != idn]
        tg = sorted({x[0] for x in sets if wearer[x[0]] == idn})
        log(fn, f"  without {names[idn]:8s} ({','.join(tg)}; {len(sets) - len(sub)} starts): "
            f"{math.exp(stat(L.fit(sub, 6))):.2f}")

    # A2: wearer-like vs unlike pulse interval for heard and unheard onsets
    ref = {}
    for t, rs in tags.items():
        meds = [row_ipi(by_line[w.line]) for w in rs if w.focal == 1 and w.complete and not w.flag]
        meds = [m for m in meds if m is not None]
        ref[t] = statistics.median(meds) if meds else None
    like, unlike = {}, {}
    for t, rs in tags.items():
        lk, ul = [], []
        for w in rs:
            if w.focal != 0:
                continue
            m = row_ipi(by_line[w.line])
            (lk if m is not None and ref[t] is not None and abs(m - ref[t]) <= Fraction(1, 10)
             else ul).append(w.start)
        like[t], unlike[t] = Cues(lk), Cues(ul)
    log(fn, f"A2 other-voice rows wearer-like {sum(len(c.on) for c in like.values())}, "
        f"unlike or unknown {sum(len(c.on) for c in unlike.values())}")
    wins = [(-1, -0.5), (-0.5, -0.2), (-0.2, 0), (0, 0.2), (0.2, 0.5), (0.5, 1)]
    for label, cue in (("wearer-like", like), ("unlike/unknown", unlike)):
        prof = L.risk_sets(ivs, base, wins, cue)
        cells = []
        for c in range(len(wins)):
            Oc, Ec = L.o_e(prof, c)
            cells.append(f"{Oc:.0f}/{Ec:.2f}={Oc / Ec if Ec else float('nan'):.2f}")
        log(fn, f"A2 {label:14s} profile -1..+1 s: " + " | ".join(cells))
        pm = L.risk_sets(ivs, base, [(-1, 0), (0, 1)], cue)
        (o1, e1), (o2, e2) = L.o_e(pm, 0), L.o_e(pm, 1)
        log(fn, f"A2 {label:14s} heard {o1:.0f}/{e1:.2f}={o1 / e1:.2f}, "
            f"unheard {o2:.0f}/{e2:.2f}={o2 / e2:.2f}")

    # A3: clock extremes
    ref_sets = L.risk_sets(ivs, base, [(-1, 0), (0, 1)])
    for ms in (2, 10, 50):
        for sign in (-1, 1):
            sh = sign * ms * L.SEC // 1000
            cue = {t: Cues([x + sh for x in c.on]) for t, c in base.items()}
            ss = L.risk_sets(ivs, base, [(-1, 0), (0, 1)], cue)
            flips = sum(a[1][0][:2] != b2[1][0][:2] for a, b2 in zip(ref_sets, ss))
            (o1, e1), (o2, e2) = L.o_e(ss, 0), L.o_e(ss, 1)
            log(fn, f"A3 shift {sign * ms:+4d} ms: {flips} of {len(ss)} events change a cue; heard "
                f"{o1:.0f}/{e1:.2f}={o1 / e1:.2f}, unheard {o2:.0f}/{e2:.2f}={o2 / e2:.2f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    run(sys.argv[1])
