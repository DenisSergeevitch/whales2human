# Lead-placebo check of T-737 (PR #865). Rebuilds the #737 wearer silence intervals from
# S19A (dates from S01), refits its stratified Cox model independently, and compares the
# heard-onset cue (another voice's first click in (t-1, t]) with a lead placebo (first click
# in (t, t+1]) that the tag wearer cannot have heard at t. Prints a reproduction gate against
# the published #737 numbers, the frozen verdict, a lag profile and sensitivity runs.
# Standard library only. Plan: experiments/lead-placebo-plan.md.
"""Usage: python3 -I experiments/lead_placebo.py DIR | --test"""

__version__ = "1.1"

import bisect
import collections
import csv
import hashlib
import math
import os
import sys
from fractions import Fraction

U = 10 ** 22  # exact time unit: 1e-22 s
SEC = U
HASHES = {
    "S19A/dswp-2014-2016-retagged-maor-2025.csv":
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01/DominicaCodas.csv":
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
LAM = 1.0


def log(fn, msg):
    print(f"[{fn}] {msg}")


def t_of(s):
    """Exact decimal string -> integer 1e-22 s units."""
    f = Fraction(s.strip()) * U
    assert f.denominator == 1, s
    return int(f)


class Row:
    # unit: where clusters, cases and covariates live (S19A tag, S04 worksheet);
    # tag: the stratum and the duplicate key; block: start of a blocked span, or None.
    __slots__ = ("line", "tag", "unit", "focal", "n", "gaps", "clicks", "complete", "start",
                 "end", "reach", "flag", "block")


def parse_row(line, r):
    w = Row()
    w.line, w.tag = line, r["Tag"]
    w.unit = w.tag
    f = r["Focal"].strip()
    w.focal = None if f == "" else int(float(f))
    w.n = int(float(r["nClicks"]))
    gaps = []
    for k in range(1, min(w.n - 1, 40) + 1):
        v = r[f"ICI{k}"].strip()
        g = t_of(v) if v else 0
        if g <= 0:
            break
        gaps.append(g)
    w.gaps = gaps
    w.start = t_of(r["TsTo"])
    clicks = [w.start]
    for g in gaps:
        clicks.append(clicks[-1] + g)
    w.clicks = clicks
    w.complete = w.n <= 40 and len(clicks) == w.n
    w.end = clicks[-1] if w.complete else None
    w.reach = clicks[-1]
    w.flag = False
    # #737: an other-voice row with unknown end blocks its last known click + 7 s.
    w.block = w.reach if w.focal == 0 and not w.complete else None
    return w


def load(d):
    fn = "load"
    for rel, h in HASHES.items():
        got = hashlib.sha256(open(os.path.join(d, rel), "rb").read()).hexdigest()
        if got != h:
            sys.exit(f"[{fn}] hash mismatch for {rel}: {got}")
    with open(os.path.join(d, "S19A/dswp-2014-2016-retagged-maor-2025.csv"),
              newline="", encoding="utf-8-sig") as fh:
        raw = list(csv.DictReader(fh))
    rows = [parse_row(i + 2, r) for i, r in enumerate(raw)]  # line numbers include header
    with open(os.path.join(d, "S01/DominicaCodas.csv"), newline="", encoding="utf-8-sig") as fh:
        # S01 writes the same day as 19/03/2015 and 19-03-2015; unify the separator.
        s01 = {r["codaNUM2018"].strip(): r["Date"].strip().replace("/", "-")
               for r in csv.DictReader(fh)}
    votes = collections.defaultdict(collections.Counter)
    for w, r in zip(rows, raw):
        k = r["codaNUM2018"].strip()
        if k.endswith(".0"):
            k = k[:-2]
        if k in s01:
            votes[w.tag][s01[k]] += 1
    date = {tag: c.most_common(1)[0][0] for tag, c in votes.items()}
    for tag in ("sw115b", "sw133b", "sw134a"):
        assert date[tag].endswith("2016"), (tag, date[tag])
    missing = sorted({w.tag for w in rows} - set(date))
    assert not missing, missing
    log(fn, f"{len(rows)} rows, {len(date)} tags, {len(set(date.values()))} dates")
    return rows, date


def flag_duplicates(rows, date):
    tol = 2 * U // 1000
    by_key = collections.defaultdict(list)
    for w in rows:
        by_key[(date[w.tag], w.n, len(w.gaps))].append(w)
    for group in by_key.values():
        for a in group:
            if a.focal != 1:
                continue
            for b in group:
                if b.tag != a.tag and all(abs(x - y) <= tol for x, y in zip(a.gaps, b.gaps)):
                    a.flag = b.flag = True
    log("flag_duplicates", f"{sum(w.flag for w in rows)} rows flagged, "
        f"{sum(w.flag and w.focal == 1 for w in rows)} wearer rows")


class Tag:
    """Per-tag sorted event lists used for covariates."""

    def __init__(self, rows):
        others = [w for w in rows if w.focal == 0]
        self.on = sorted(w.start for w in others)
        self.ends = sorted(w.end for w in others if w.complete)
        self.wends = sorted(w.end for w in rows if w.focal == 1 and w.complete and not w.flag)


def count(lst, lo, hi):
    """Number of values in (lo, hi]."""
    return bisect.bisect_right(lst, hi) - bisect.bisect_right(lst, lo)


def build_intervals(rows, date):
    fn = "build_intervals"
    by_unit = collections.defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    reasons = collections.Counter()
    out = []  # (unit, E, length, event, dur, stratum, cluster)
    for unit, rs in sorted(by_unit.items()):
        rs.sort(key=lambda w: (w.start, w.line))
        if all(w.focal is None for w in rs):
            reasons["focal unknown"] += len(rs)
            continue
        cl_of, cl_end, cur = {}, [], None
        for w in rs:
            if cur is None or w.start > cur + 30 * SEC:
                cl_end.append(w.reach)
            cl_end[-1] = max(cl_end[-1], w.reach)
            cur = cl_end[-1]
            cl_of[w.line] = len(cl_end) - 1
        blocked = [(w.block, w.reach + 7 * SEC) for w in rs if w.block is not None]
        flagged = [w for w in rs if w.flag]
        wearer = [w for w in rs if w.focal == 1]
        for i, w in enumerate(wearer):
            nxt = wearer[i + 1] if i + 1 < len(wearer) else None
            if not w.complete:
                reasons["unknown end"] += 1
                continue
            E = w.end
            if w.flag or any(f.start <= E and f.reach >= E - 60 * SEC for f in flagged):
                reasons["duplicate flag"] += 1
                continue
            if nxt is not None and nxt.start <= E:
                reasons["own overlap"] += 1
                continue
            if any(a <= E <= b for a, b in blocked):
                reasons["origin blocked"] += 1
                continue
            limit = min(E + 60 * SEC, cl_end[cl_of[w.line]])
            for a, _ in blocked:
                if a > E:
                    limit = min(limit, a)
            for f in flagged:
                if f.start > E:
                    limit = min(limit, f.start)
            event = False
            if nxt is not None and cl_of[nxt.line] == cl_of[w.line] and nxt.start - E <= 60 * SEC:
                if nxt.flag:
                    limit = min(limit, nxt.start)
                elif nxt.start <= limit:
                    limit, event = nxt.start, True
            if limit - E <= 0:
                reasons["no follow-up"] += 1
                continue
            reasons["retained"] += 1
            # Length of the coda the wearer starts (None = unknown end), for diagnostic D2.
            dur = (nxt.end - nxt.start) if event and nxt.complete else None
            out.append((unit, E, limit - E, event, dur, w.tag, (unit, cl_of[w.line])))
    total = sum(reasons.values())
    log(fn, f"{total} candidate wearer rows: " + ", ".join(f"{k} {v}" for k, v in reasons.items()))
    log(fn, f"{len(out)} intervals, {sum(iv[3] for iv in out)} events")
    return out, reasons


# Covariate windows, in seconds relative to t: (t+lo, t+hi]
def ind(lst, t, lo, hi):
    return 1.0 if count(lst, t + int(lo * SEC), t + int(hi * SEC)) else 0.0


def base_x(tg, t):
    return [ind(tg.ends, t, -2, 0),
            math.log1p(count(tg.ends, t - 60 * SEC, t - 2 * SEC)),
            math.log1p(count(tg.on, t - 60 * SEC, t - SEC)),
            math.log1p(count(tg.wends, t - 60 * SEC, t))]


def risk_sets(intervals, tags, cues, cue_tags=None, events_if=None):
    """One entry per event: (stratum, rows, cluster); rows[0] is the event's own covariates.
    Risk sets are all intervals of the stratum (tag) still followed at the event's elapsed
    time, each evaluated in its own unit. cues: list of (lo, hi) windows on other-voice
    first clicks; cue_tags overrides onset lists; events_if(dur) keeps only some events."""
    cue_tags = cue_tags or tags
    by_stratum = collections.defaultdict(list)
    for iv in intervals:
        by_stratum[iv[5]].append(iv)
    sets = []
    for stratum, ivs in by_stratum.items():
        for i, (_, _, L_i, ev, dur, _, cl) in enumerate(ivs):
            if not ev or (events_if and not events_if(dur)):
                continue
            rs = []
            for k in [i] + [k for k in range(len(ivs)) if k != i]:
                unit, E, L = ivs[k][:3]
                if L < L_i:
                    continue
                t = E + L_i
                rs.append([ind(cue_tags[unit].on, t, lo, hi) for lo, hi in cues]
                          + base_x(tags[unit], t))
            sets.append((stratum, rs, cl))
    return sets


def solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(sets, k):
    """Ridge-penalized Breslow Cox partial likelihood, Newton from zero."""
    beta = [0.0] * k
    for _ in range(100):
        g = [-LAM * b for b in beta]
        H = [[(LAM if i == j else 0.0) for j in range(k)] for i in range(k)]
        for s in sets:
            rs = s[1]
            ws =[math.exp(sum(b * x for b, x in zip(beta, r))) for r in rs]
            S = sum(ws)
            m = [sum(w * r[i] for w, r in zip(ws, rs)) / S for i in range(k)]
            for i in range(k):
                g[i] += rs[0][i] - m[i]
                for j in range(i, k):
                    v = sum(w * r[i] * r[j] for w, r in zip(ws, rs)) / S - m[i] * m[j]
                    H[i][j] += v
                    if i != j:
                        H[j][i] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            break
    return beta


def o_e(sets, col):
    O = sum(s[1][0][col] for s in sets)
    E = sum(sum(r[col] for r in s[1]) / len(s[1]) for s in sets)
    return O, E


def jackknife(sets, date, k, stat):
    dates = sorted({date[s[0]] for s in sets})
    vals = [stat(fit([s for s in sets if date[s[0]] != d], k)) for d in dates]
    m = sum(vals) / len(vals)
    D = len(vals)
    return math.sqrt((D - 1) / D * sum((v - m) ** 2 for v in vals))


def decide(n_events, e_on, e_lead, delta, se, dates_for, scored):
    """Frozen verdict from the plan, checked in order."""
    if n_events < 100 or e_on < 15 or e_lead < 15:
        return "evidence gap"
    lo, hi = delta - 1.96 * se, delta + 1.96 * se
    if delta > 0 and lo > 0 and 2 * dates_for >= scored:
        return "directional (supports H_cue)"
    if (lo <= 0 <= hi and math.exp(hi) < 1.5) or (delta <= 0 and math.exp(hi) < 1.5):
        return "symmetric (refutes H_cue on these tags)"
    return "inconclusive"


def screened(rows, by_tag_rows):
    """Shared-click screen: drop other rows with any click within 1 ms of a wearer click."""
    tol = U // 1000
    out = {}
    for tag, rs in by_tag_rows.items():
        wc = sorted(c for w in rs if w.focal == 1 for c in w.clicks)
        keep = []
        for w in rs:
            if w.focal == 0:
                bad = False
                for c in w.clicks:
                    i = bisect.bisect_left(wc, c - tol)
                    if i < len(wc) and wc[i] <= c + tol:
                        bad = True
                        break
                if bad:
                    continue
            keep.append(w)
        out[tag] = Tag(keep)
    return out


def run(d):
    fn = "run"
    rows, date = load(d)
    flag_duplicates(rows, date)
    ivs, _ = build_intervals(rows, date)
    by_tag_rows = collections.defaultdict(list)
    for w in rows:
        by_tag_rows[w.tag].append(w)
    tags = {t: Tag(rs) for t, rs in by_tag_rows.items()}

    # Reproduction gate: #737 full model x = (z_on, z_end, a, b, w)
    s737 = risk_sets(ivs, tags, [(-1, 0)])
    b737 = fit(s737, 5)
    O, E = o_e(s737, 0)
    log(fn, f"gate: intervals {len(ivs)}, events {len(s737)}, O {O:.0f}, E_own {E:.2f}, "
        f"beta_on {b737[0]:.4f}, HR {math.exp(b737[0]):.2f}")
    ok = (len(ivs) == 1002 and len(s737) == 959 and O == 262 and abs(E - 135.90) <= 0.01
          and abs(b737[0] - 0.9314) <= 0.001)
    if not ok:
        sys.exit(f"[{fn}] reproduction gate FAILED; lead numbers withheld")
    log(fn, "gate: PASSED (matches #737)")

    def primary(sets, label, tagged_date=date):
        b = fit(sets, 6)
        se = jackknife(sets, tagged_date, 6, lambda bb: bb[0] - bb[1])
        delta = b[0] - b[1]
        O1, E1 = o_e(sets, 0)
        O2, E2 = o_e(sets, 1)
        log(fn, f"{label}: events {len(sets)}; lag O {O1:.0f} E_own {E1:.2f} "
            f"({O1 / E1:.2f}x) HR {math.exp(b[0]):.2f}; lead O {O2:.0f} E_own {E2:.2f} "
            f"({O2 / E2:.2f}x) HR {math.exp(b[1]):.2f}; HR_lag/HR_lead {math.exp(delta):.2f} "
            f"[{math.exp(delta - 1.96 * se):.2f}, {math.exp(delta + 1.96 * se):.2f}]")
        return b, delta, se, (O1, E1, O2, E2)

    sets = risk_sets(ivs, tags, [(-1, 0), (0, 1)])
    b, delta, se, (O1, E1, O2, E2) = primary(sets, "primary")
    per = collections.defaultdict(list)
    for s in sets:
        per[date[s[0]]].append(s)
    scored = dates_for = 0
    log(fn, "per date: date events | lag O/E_own | lead O/E_own | favours")
    for dt, ss in sorted(per.items(), key=lambda kv: kv[0][-4:] + kv[0][3:5] + kv[0][:2]):
        a1, e1 = o_e(ss, 0)
        a2, e2 = o_e(ss, 1)
        r1 = a1 / e1 if e1 else float("nan")
        r2 = a2 / e2 if e2 else float("nan")
        fav = ""
        if len(ss) >= 10:
            scored += 1
            if r1 > r2:
                dates_for += 1
                fav = "lag"
            else:
                fav = "lead"
        log(fn, f"  {dt} {len(ss):4d} | {a1:3.0f}/{e1:6.2f} = {r1:.2f} | "
            f"{a2:3.0f}/{e2:6.2f} = {r2:.2f} | {fav}")
    v = decide(len(sets), E1, E2, delta, se, dates_for, scored)
    log(fn, f"dates favouring lag: {dates_for} of {scored} scored")
    log(fn, f"VERDICT: {v}")

    # Lag profile (descriptive)
    wins = [(-1, -0.5), (-0.5, -0.2), (-0.2, 0), (0, 0.2), (0.2, 0.5), (0.5, 1)]
    prof = risk_sets(ivs, tags, wins)
    log(fn, "lag profile, onset window relative to the wearer's start t: O / E_own")
    for c, (lo, hi) in enumerate(wins):
        Oc, Ec = o_e(prof, c)
        log(fn, f"  (t{lo:+.1f}, t{hi:+.1f}]  {Oc:4.0f} / {Ec:7.2f} = {Oc / Ec:.2f}")

    # Sensitivity
    primary(risk_sets(ivs, tags, [(-1, -0.2), (0.2, 1)]), "windows 0.2-1 s")
    primary(risk_sets(ivs, tags, [(-1, 0), (0, 1)], screened(rows, by_tag_rows)),
            "shared-click screen")
    primary(risk_sets([iv for iv in ivs if iv[0] != "sw061b"], tags, [(-1, 0), (0, 1)]),
            "without sw061b")

    # Post hoc diagnostics (plan addendum), exploratory
    primary(risk_sets(ivs, tags, [(-0.5, 0), (0, 0.5)]), "D1 near windows +-0.5 s")
    half, one = SEC // 2, SEC
    for label, keep in (("short (ends by t+0.5 s)", lambda d: d is not None and d <= half),
                        ("long (runs past t+1 s)", lambda d: d is None or d > one)):
        ss = risk_sets(ivs, tags, [(0.5, 1)], events_if=keep)
        Oc, Ec = o_e(ss, 0)
        log(fn, f"D2 {label}: events {len(ss)}, onset in (t+0.5, t+1] O {Oc:.0f} / "
            f"E_own {Ec:.2f} = {Oc / Ec if Ec else float('nan'):.2f}")


def self_test():
    fn = "self_test"
    # Windows are open on the left and closed on the right.
    lst = [10 * SEC]
    assert ind(lst, 10 * SEC, -1, 0) == 1.0 and ind(lst, 9 * SEC, 0, 1) == 1.0
    assert ind(lst, 11 * SEC, -1, 0) == 0.0 and ind(lst, 10 * SEC, 0, 1) == 0.0
    # Planted effect: events with lag cue only. Lag beta must exceed lead beta.
    sets = []
    for i in range(200):
        rs = [[1.0, 0.0, 0, 0, 0, 0]] + [[float(j % 5 == 0), float(j % 4 == 0), 0, 0, 0, 0]
                                          for j in range(i % 7, i % 7 + 20)]
        sets.append(("x", rs))
    b = fit(sets, 6)
    assert b[0] > 1 and b[1] < 0, b
    # Symmetric plant: both cues present at every event -> equal betas.
    sym = [("x", [[1.0, 1.0, 0, 0, 0, 0]] + [[float(j % 5 == 0), float(j % 5 == 0), 0, 0, 0, 0]
                                             for j in range(20)]) for _ in range(50)]
    b = fit(sym, 6)
    assert abs(b[0] - b[1]) < 1e-9, b
    assert decide(959, 136, 130, 0.0, 0.1, 5, 12).startswith("symmetric")
    assert decide(959, 136, 130, 0.8, 0.1, 9, 12).startswith("directional")
    assert decide(50, 136, 130, 0.8, 0.1, 9, 12) == "evidence gap"
    log(fn, "all self-tests passed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--test":
        self_test()
    else:
        run(sys.argv[1])
