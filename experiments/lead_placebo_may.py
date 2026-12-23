# May 2018 transfer of the T-865 lead-placebo comparison (PR #865). Reads the 27 S04
# worksheets (Gubnitsky et al. 2025) with the #737 May rules, checks a reproduction gate
# against the published #737 holdout, then scores once: heard onset (t-1, t] vs lead placebo
# (t, t+1] in one stratified Cox model, with a cluster bootstrap, the two advance
# predictions P1 (symmetric within 0.5 s) and P2 (shortage 0.5-1 s after the start), and
# descriptive tables. Needs xlrd==2.0.2. Plan: experiments/lead-placebo-may-plan.md.
"""Usage: python3 -I experiments/lead_placebo_may.py DIR [--views]   (DIR holds S04/*.xls)
--views: also read sw140b clips 19, 21, 26 for the duplicate screen only (T-516 rule)."""

__version__ = "1.1"

import bisect
import collections
import hashlib
import math
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
import lead_placebo as L  # noqa: E402

DATES = {"sw140a": "20-05-2018", "sw140b": "20-05-2018", "sw143a": "23-05-2018"}
B = 999
SEED = 20261221


def log(fn, msg):
    print(f"[{fn}] {msg}")


# Overlapping sw140b views left out of scoring. T-516 (#516, after review) reads them for the
# cross-view duplicate screen only; hashes as in experiments/sensor-shape.sha256.
VIEWS = ("sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26")


def load(d, views=False):
    """Rows of the 27 pinned first-sheet worksheets; exact binary times in 2^-64 s units.
    With views, also the three overlapping views, as units 'screen:<stem>' that supply
    duplicate flags only (the caller keeps them out of intervals and covariates)."""
    import xlrd
    fn = "load"
    L.U = L.SEC = 2 ** 64
    here = os.path.dirname(os.path.abspath(__file__))
    pins = [ln.split() for ln in open(os.path.join(here, "inputs.sha256")) if "  S04/" in ln]
    if views:
        extra = {ln.split()[1][:-4]: ln.split()[0]
                 for ln in open(os.path.join(here, "sensor-shape.sha256"))}
        pins += [(extra[s], f"S04/{s}.xls") for s in VIEWS]
    rows = []
    for sha, rel in pins:
        path = os.path.join(d, rel)
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != sha:
            sys.exit(f"[{fn}] hash mismatch for {rel}")
        stem = os.path.basename(rel)[:-4]
        unit = "screen:" + stem if stem in VIEWS else stem
        sh = xlrd.open_workbook(path).sheet_by_index(0)
        sheet = []
        for r in range(1, sh.nrows):
            vals = sh.row_values(r)
            times = [v for v in vals[4:] if isinstance(v, float)]
            if not times or vals[0] == "":
                continue
            w = L.Row()
            w.line, w.unit, w.tag = r + 1, unit, stem[:6]
            w.n, w.focal = int(vals[0]), vals[1]
            clicks = []
            for v in times:
                f = Fraction(v) * L.U
                assert f.denominator == 1, (rel, r, v)
                clicks.append(int(f))
            w.clicks, w.start, w.reach = clicks, clicks[0], clicks[-1]
            w.gaps = [b - a for a, b in zip(clicks, clicks[1:])]
            w.complete = w.n == len(clicks) and len(clicks) >= 2
            w.end = clicks[-1] if w.complete else None
            w.block = w.start if not w.complete else None  # any role: first to last + 7 s
            w.flag = False
            sheet.append(w)
        if any(w.focal not in (0, 1, 0.0, 1.0) for w in sheet):
            for w in sheet:
                w.focal = None
        else:
            for w in sheet:
                w.focal = int(w.focal)
        rows += sheet
    log(fn, f"{len(pins)} worksheets, {len(rows)} rows")
    return rows


def may_screen(rows):
    """#737 May shared-click screen, applied to non-wearer rows of each worksheet."""
    tol = L.U // 1000
    by_unit = collections.defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    out = {}
    for unit, rs in by_unit.items():
        wear = [w for w in rs if w.focal == 1]
        allc = sorted(c for w in wear for c in w.clicks)

        def near(c, lst):
            i = bisect.bisect_left(lst, c - tol)
            return i < len(lst) and lst[i] <= c + tol

        keep = []
        for w in rs:
            if w.focal == 0 and (near(w.start, allc) or any(
                    sum(near(c, sorted(x.clicks)) for c in w.clicks) >= 2 for x in wear)):
                continue
            keep.append(w)
        out[unit] = L.Tag(keep)
    return out


def boot(sets, ivs, stat, fit_k=None):
    """Percentile 95% interval: clusters resampled with replacement within each tag."""
    clusters = collections.defaultdict(set)
    for iv in ivs:
        clusters[iv[5]].add(iv[6])
    clusters = {s: sorted(c) for s, c in clusters.items()}
    by_cl = collections.defaultdict(list)
    for s in sets:
        by_cl[s[2]].append(s)
    rng = random.Random(SEED)
    vals = []
    for _ in range(B):
        draw = []
        for s in sorted(clusters):
            cl = clusters[s]
            for _ in range(len(cl)):
                draw += by_cl.get(cl[rng.randrange(len(cl))], [])
        vals.append(stat(L.fit(draw, fit_k) if fit_k else draw))
    vals.sort()
    return vals[24], vals[974]


def delta_of(b):
    return b[0] - b[1]


def ratio_of(col):
    def f(draw):
        O, E = L.o_e(draw, col)
        return O / E if E else float("nan")
    return f


def run(d, views=False):
    fn = "run"
    allrows = load(d, views)
    L.flag_duplicates(allrows, DATES)
    rows = [w for w in allrows if not w.unit.startswith("screen:")]
    ivs, _ = L.build_intervals(rows, DATES)
    by_unit = collections.defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    units = {u: L.Tag(rs) for u, rs in by_unit.items()}

    s737 = L.risk_sets(ivs, units, [(-1, 0)])
    O, E = L.o_e(s737, 0)
    b737 = L.fit(s737, 5)
    log(fn, f"gate: intervals {len(ivs)}, events {len(s737)}, O {O:.0f}, E_own {E:.4f}, "
        f"HR {math.exp(b737[0]):.2f}")
    if views:
        # Post-review sensitivity: the T-516 interval set (244 intervals, 234 starts).
        if not (len(ivs) == 244 and len(s737) == 234):
            sys.exit(f"[{fn}] T-516 view-screen counts not reproduced")
        log(fn, "gate: PASSED (matches the T-516 interval set with the three views)")
    elif not (len(ivs) == 258 and len(s737) == 248 and O == 53 and abs(E - 28.14) <= 0.01):
        sys.exit(f"[{fn}] reproduction gate FAILED; lead numbers withheld")
    else:
        log(fn, "gate: PASSED (matches #737 May holdout)")

    def model(cues, label, cue_units=None, with_boot=True):
        sets = L.risk_sets(ivs, units, cues, cue_units)
        b = L.fit(sets, 6)
        dl = delta_of(b)
        O1, E1 = L.o_e(sets, 0)
        O2, E2 = L.o_e(sets, 1)
        lo, hi = boot(sets, ivs, delta_of, 6) if with_boot else (float("nan"),) * 2
        log(fn, f"{label}: events {len(sets)}; lag O {O1:.0f} E_own {E1:.2f} HR "
            f"{math.exp(b[0]):.2f}; lead O {O2:.0f} E_own {E2:.2f} HR {math.exp(b[1]):.2f}; "
            f"HR_lag/HR_lead {math.exp(dl):.2f} [{math.exp(lo):.2f}, {math.exp(hi):.2f}]")
        return sets, dl, lo, hi, E1, E2

    sets, dl, lo, hi, E1, E2 = model([(-1, 0), (0, 1)], "primary")
    per_date = {}
    for dt in sorted(set(DATES.values())):
        ss = [s for s in sets if DATES[s[0]] == dt]
        per_date[dt] = delta_of(L.fit(ss, 6))
        a1, e1 = L.o_e(ss, 0)
        a2, e2 = L.o_e(ss, 1)
        log(fn, f"  date {dt}: events {len(ss)}, lag {a1:.0f}/{e1:.2f}, lead {a2:.0f}/{e2:.2f}, "
            f"HR_lag/HR_lead fitted alone {math.exp(per_date[dt]):.2f}")
    for tag in sorted(DATES):
        ss = [s for s in sets if s[0] == tag]
        a1, e1 = L.o_e(ss, 0)
        a2, e2 = L.o_e(ss, 1)
        log(fn, f"  tag {tag}: events {len(ss)}, lag {a1:.0f}/{e1:.2f}, lead {a2:.0f}/{e2:.2f}")
    if len(sets) < 100 or E1 < 15 or E2 < 15:
        v = "evidence gap"
    elif dl > 0 and lo > 0 and all(x > 0 for x in per_date.values()):
        v = "directional transfers"
    elif (lo <= 0 <= hi or dl <= 0) and math.exp(hi) < 1.5:
        v = "symmetric"
    else:
        v = "inconclusive"
    log(fn, f"VERDICT (frozen lag/lead): {v}")

    _, _, lo1, hi1, _, _ = model([(-0.5, 0), (0, 0.5)], "P1 windows +-0.5 s")
    p1 = "holds" if lo1 <= 0 <= hi1 else "fails"
    log(fn, f"P1 (interval contains 1): {p1}")

    s2 = L.risk_sets(ivs, units, [(0.5, 1)])
    O2, E2 = L.o_e(s2, 0)
    blo, bhi = boot(s2, ivs, ratio_of(0))
    r2 = O2 / E2
    p2 = ("underpowered" if E2 < 10 else "fails" if r2 >= 1 else
          "holds" if bhi < 1 else "weak")
    log(fn, f"P2 onset in (t+0.5, t+1]: O {O2:.0f} / E_own {E2:.2f} = {r2:.2f} "
        f"[{blo:.2f}, {bhi:.2f}]: {p2}")

    wins = [(-1, -0.5), (-0.5, -0.2), (-0.2, 0), (0, 0.2), (0.2, 0.5), (0.5, 1)]
    prof = L.risk_sets(ivs, units, wins)
    log(fn, "lag profile, onset window relative to the wearer's start t: O / E_own")
    for c, (a, b) in enumerate(wins):
        Oc, Ec = L.o_e(prof, c)
        log(fn, f"  (t{a:+.1f}, t{b:+.1f}]  {Oc:4.0f} / {Ec:7.2f} = "
            f"{Oc / Ec if Ec else float('nan'):.2f}")
    half, one = L.SEC // 2, L.SEC
    for label, keep in (("short (ends by t+0.5 s)", lambda x: x is not None and x <= half),
                        ("long (runs past t+1 s)", lambda x: x is None or x > one)):
        ss = L.risk_sets(ivs, units, [(0.5, 1)], events_if=keep)
        Oc, Ec = L.o_e(ss, 0)
        log(fn, f"D2 {label}: events {len(ss)}, O {Oc:.0f} / E_own {Ec:.2f} = "
            f"{Oc / Ec if Ec else float('nan'):.2f}")
    model([(-1, 0), (0, 1)], "shared-click screen", may_screen(rows), with_boot=False)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--views"]
    if len(args) != 1:
        sys.exit(__doc__)
    run(args[0], views="--views" in sys.argv)
