"""Independent check of experiments/may-own-cycle-plan.md (S04 May 2018 own-cycle test).

Written from the plan text alone (no reading of may_own_cycle.py).
Usage (from the repository root):
  python -I experiments/may_own_cycle_check.py "$D" \
      [--rotations N] [--cases-tsv PATH]

Ambiguity choices (most literal reading taken):
 A1. Times: Fraction(float) of each stored double. Internally every time is held as the
     exact integer T*S with S = (largest power-of-two denominator) * 10**6, so all window
     edges (2, 60, 30, 7, 0.25 s, 1 ms, 2 ms) and rotation offsets k/1e6*L are exact.
 A2. Click list: col 4 onward, stops at the first empty / blank / '' cell.
 A3. Sheet without roles: any Focal cell that is not numeric 0 or 1. All rows of such a
     sheet are counted under `focal unknown` in the exclusion accounting (no row is a
     known wearer there).
 A4. Unknown end: coda size not numeric or != number of listed times, or < 2 times.
     Blocked span = [first, last + 7 s] (closed). "Origin inside" = first <= E <= end.
     "Entering" = span start in (E, stop): censors at the span start. Rows with 0 times
     have no span and no first click (none occur).
 A5. Duplicate rule: "gap" = consecutive inter-click interval; |gap_W - gap_X| <= 2 ms
     (inclusive). Click count = number of listed times. Pairs only across different
     tags on the same date; the other row may be any role, any sheet (roles or not),
     unknown-end rows included.
 A6. Shared clicks: count clicks of the non-wearer row N that lie within 1 ms (<=) of
     some click of one single wearer row W; >= 2 such clicks for some W -> screened. Or
     N's first click within 1 ms of any click of any wearer row in the sheet. Wearer
     rows here include unknown-end wearer rows. Echo: equal click count, every gap within
     2 ms (<=), 0 < S_N - S_W <= 1 s. Screens are evaluated on observed positions only.
 A7. Flagged rows are NOT removed from covariates (the plan only removes screened and
     unknown-end rows); flagged wearer rows count in m.
 A8. Next wearer row W' = next row in the sheet's wearer list sorted by (first, line),
     any wearer row (unknown-end ones included). Event needs W' in W's cluster and
     S' - E <= 60. Ties: event beats 60 s and cluster end (listed earlier / "<= 60");
     a flagged first click or blocked-span start equal to S' censors (the plan says a
     flagged W' censors at its start), so event requires S' < every flag/block time.
 A9. Duplicate-flag exclusion window: flagged row with first <= E and last >= E - 60.
     "Censored by duplicate rule" = retained cases whose stop is a flagged first click
     strictly earlier than E + 60 and cluster end and any blocked start and not an event.
 A10. Clusters: all rows with >= 1 click, sorted by (first, line); cluster start = first
     click of its first row, end = max last click. Clusters are built for every sheet.
 A11. Rotation draw order: all 27 sheets (including sheets without roles), sorted by file
     name as Python strings; clusters in start order; one draw per cluster with L > 0
     even when it holds no retained non-wearer row. (Alternative, role sheets only, is
     also printed as a diagnostic, no gate.) u = k*L/1e6; shifted first >= cluster end
     -> shift u - L for the whole row.
 A12. Breslow: risk set at e_i in tag stratum = intervals with length >= e_i; tied events
     each use the full risk set. Newton step applied, stop after a step with
     max|step| < 1e-10, <= 100 iterations. Penalty lambda=1 in every fit (per-date,
     held-out training, without-tag, profile, rotations).
 A13. Held-out gain: train on one date (full and base), score the other date's events
     with risk sets inside that date (tags never span dates). Per-date gain = mean over
     events of the held-out date. Pooled = mean over all held-out events.
 A14. Profile interval: bracket found by stepping 0.5 outward from beta_hat, then
     bisection until bracket width < 1e-6; the reported bound is the bracket midpoint.
 A15. Sensitivity cue window (0.25, 2] read as lag t - last in (0.25, 2], i.e. last in
     [t - 2, t - 0.25); base a unchanged. "Without w": x = (z, a), base for its gain = (a).
 A16. Date check: S01 Date parsed day-first with '/' or '-' separators before taking the
     most common date per S19A tag (codas without a join ignored); day of year of that
     date must equal the tag's number. Tag with most events: ties broken by name.
 A17. Power uses SE from the full pooled model; E_rot = mean of O_r over rotations.
 A18. Implementation correction after review (finding 1): flagged (rule 7) non-wearer rows
     stay in the covariate stream at their observed positions but are not shifted by the
     rotation ("flags ... stay as observed"); the observed rules never let them act as a
     cue. --rotate-flagged reproduces the earlier version.
 A19. Post hoc sensitivity after review (finding 2), no gate: the plan moves a row back by
     L only when its shifted first click is >= cluster end, so a shifted last click can
     fall beyond the cluster end, where no follow-up exists. The extra lines also wrap a
     shifted last click >= cluster end by L. The primary null follows the plan.
"""
import argparse
import bisect
import collections
import csv
import datetime
import hashlib
import math
import os
import random
import sys
from fractions import Fraction

import xlrd

S01_HASH = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S19A_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
EXCLUDED_CLIPS = {"sw140b_Coda_19.xls", "sw140b_Coda_21.xls", "sw140b_Coda_26.xls"}
# Implementation correction (review finding 1): the excluded clips are read for the
# cross-view duplicate screen only (hashes from experiments/sensor-shape.sha256).
# They give no case, covariate, candidate or rotation draw.


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fmt(x):
    if x is None:
        return "None"
    return "%.10f" % x


# ---------------------------------------------------------------- inputs
def s04_list(repo):
    out = {}
    with open(os.path.join(repo, "experiments", "inputs.sha256")) as f:
        for line in f:
            p = line.split()
            if len(p) == 2 and p[1].startswith("S04/"):
                out[p[1][4:]] = p[0]
    return out


def date_check(root):
    p1 = os.path.join(root, "S01", "DominicaCodas.csv")
    p2 = os.path.join(root, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    assert sha256(p1) == S01_HASH, "S01 hash mismatch"
    assert sha256(p2) == S19A_HASH, "S19A hash mismatch"

    def parse(s):
        s = s.strip().replace("-", "/")
        d, m, y = s.split("/")
        return datetime.date(int(y), int(m), int(d))

    dates = {}
    with open(p1, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"].strip()] = parse(r["Date"])
    cnt = collections.defaultdict(collections.Counter)
    with open(p2, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d = dates.get(r["codaNUM2018"].strip())
            if d is not None:
                cnt[r["Tag"].strip()][d] += 1
    years = {}
    for tag in sorted(cnt):
        d = cnt[tag].most_common(1)[0][0]
        doy = (d - datetime.date(d.year, 1, 1)).days + 1
        if doy != int(tag[2:5]):
            sys.exit("date convention check failed for %s: %s" % (tag, d))
        years[tag] = d.year
    for t in ("sw115b", "sw133b", "sw134a"):
        if years.get(t) != 2016:
            sys.exit("date check: %s not in 2016" % t)
    return len(cnt)


def screen_list(repo):
    out = {}
    with open(os.path.join(repo, "experiments", "sensor-shape.sha256")) as f:
        for line in f:
            p = line.split()
            if len(p) == 2 and p[1] in EXCLUDED_CLIPS:
                out[p[1]] = p[0]
    assert set(out) == EXCLUDED_CLIPS
    return out


def read_sheets(root, repo, screen_views=True):
    listed = s04_list(repo)
    screen = screen_list(repo) if screen_views else {}
    sheets = []
    for name in sorted(set(listed) | set(screen)):
        if name in EXCLUDED_CLIPS and name not in screen:
            continue
        path = os.path.join(root, "S04", name)
        if sha256(path) != (screen.get(name) or listed[name]):
            sys.exit("hash mismatch " + name)
        sh = xlrd.open_workbook(path).sheet_by_index(0)
        rows = []
        roles = True
        for i in range(1, sh.nrows):
            cells = sh.row(i)
            size = cells[0].value if cells[0].ctype == xlrd.XL_CELL_NUMBER else None
            fc = cells[1]
            if fc.ctype == xlrd.XL_CELL_NUMBER and fc.value in (0.0, 1.0):
                focal = int(fc.value)
            else:
                focal = None
                roles = False
            times = []
            for c in cells[4:]:
                if c.ctype in (xlrd.XL_CELL_EMPTY, xlrd.XL_CELL_BLANK) or c.value == "":
                    break
                if c.ctype != xlrd.XL_CELL_NUMBER:
                    sys.exit("non-numeric click cell in %s line %d" % (name, i + 1))
                times.append(Fraction(c.value))
            ic = cells[3]
            ipi = Fraction(round(ic.value * 100), 100) if ic.ctype == xlrd.XL_CELL_NUMBER else None
            rows.append({"line": i + 1, "size": size, "focal": focal, "ftimes": times, "ipi": ipi})
        tag = name.split("_")[0]
        doy = int(tag[2:5])
        date = datetime.date(2018, 1, 1) + datetime.timedelta(days=doy - 1)
        sheets.append({"name": name, "tag": tag, "date": date.isoformat(), "roles": roles, "rows": rows,
                       "screen_only": name in screen})
    return sheets


def scale_times(sheets):
    den = 1
    for s in sheets:
        for r in s["rows"]:
            for t in r["ftimes"]:
                den = max(den, t.denominator)
    assert den & (den - 1) == 0
    S = den * 10 ** 6
    for s in sheets:
        for r in s["rows"]:
            r["t"] = [int(t * S) for t in r["ftimes"]]
            assert all(Fraction(a, S) == b for a, b in zip(r["t"], r["ftimes"]))
            r["n"] = len(r["t"])
            r["first"] = r["t"][0] if r["t"] else None
            r["last"] = r["t"][-1] if r["t"] else None
            r["unk"] = (r["size"] is None or r["size"] != r["n"] or r["n"] < 2)
            r["gaps"] = [b - a for a, b in zip(r["t"], r["t"][1:])]
            r["wearer"] = s["roles"] and r["focal"] == 1
            r["nonw"] = s["roles"] and r["focal"] == 0
    return S


# ---------------------------------------------------------------- screens
def gaps_close(a, b, tol):
    return a["n"] == b["n"] and all(abs(x - y) <= tol for x, y in zip(a["gaps"], b["gaps"]))


def dup_flags(sheets, S, wearer_only):
    tol = 2 * S // 1000
    flags = set()
    for si, s in enumerate(sheets):
        for ri, w in enumerate(s["rows"]):
            if not w["wearer"]:
                continue
            for sj, s2 in enumerate(sheets):
                if s2["date"] != s["date"] or s2["tag"] == s["tag"]:
                    continue
                for rj, x in enumerate(s2["rows"]):
                    if wearer_only and not x["wearer"]:
                        continue
                    if gaps_close(w, x, tol):
                        flags.add((si, ri))
                        flags.add((sj, rj))
    return flags


def screens(sheets, S):
    ms1 = S // 1000
    ms2 = 2 * S // 1000
    sec1 = S
    shared, echo = set(), set()
    for si, s in enumerate(sheets):
        if not s["roles"] or s["screen_only"]:
            continue
        W = [r for r in s["rows"] if r["wearer"]]
        allw = sorted(t for r in W for t in r["t"])
        for ri, r in enumerate(s["rows"]):
            if not r["nonw"] or r["n"] == 0:
                continue
            sh = False
            for w in W:
                k = sum(1 for c in r["t"] if any(abs(c - d) <= ms1 for d in w["t"]))
                if k >= 2:
                    sh = True
                    break
            if not sh and any(abs(r["first"] - d) <= ms1 for d in allw):
                sh = True
            if sh:
                shared.add((si, ri))
            for w in W:
                if w["n"] == 0:
                    continue
                lag = r["first"] - w["first"]
                if 0 < lag <= sec1 and gaps_close(r, w, ms2):
                    echo.add((si, ri))
                    break
    return shared, echo


def clusters(sheets, S):
    gap = 30 * S
    out = []
    for si, s in enumerate(sheets):
        idx = sorted((r["first"], r["line"], ri) for ri, r in enumerate(s["rows"]) if r["n"] > 0)
        cl = []
        for first, _, ri in idx:
            r = s["rows"][ri]
            if cl and first <= cl[-1]["end"] + gap:
                cl[-1]["rows"].append(ri)
                cl[-1]["end"] = max(cl[-1]["end"], r["last"])
            else:
                cl.append({"start": first, "end": r["last"], "rows": [ri]})
        for ci, c in enumerate(cl):
            for ri in c["rows"]:
                s["rows"][ri]["cl"] = ci
        out.append(cl)
    return out


# ---------------------------------------------------------------- cases
REASONS = ["focal unknown", "unknown end", "duplicate flag", "own overlap",
           "origin blocked", "no follow-up", "retained"]


def build_cases(sheets, cls, flags, S):
    acc = collections.Counter()
    cases = []
    dup_cens = 0
    for si, s in enumerate(sheets):
        if s["screen_only"]:
            continue
        if not s["roles"]:
            acc["focal unknown"] += len(s["rows"])
            continue
        rows = s["rows"]
        blocks = [(r["first"], r["last"] + 7 * S) for r in rows if r["unk"] and r["n"] > 0]
        fl = [(rows[ri]["first"], rows[ri]["last"]) for (sj, ri) in flags if sj == si and rows[ri]["n"] > 0]
        wl = sorted((r["first"], r["line"], ri) for ri, r in enumerate(rows) if r["wearer"] and r["n"] > 0)
        pos = {ri: k for k, (_, _, ri) in enumerate(wl)}
        for ri, W in enumerate(rows):
            if not W["wearer"]:
                continue
            if W["unk"]:
                acc["unknown end"] += 1
                continue
            E = W["last"]
            if (si, ri) in flags or any(f <= E and l >= E - 60 * S for f, l in fl):
                acc["duplicate flag"] += 1
                continue
            k = pos[ri]
            nxt = rows[wl[k + 1][2]] if k + 1 < len(wl) else None
            if nxt is not None and nxt["first"] <= E:
                acc["own overlap"] += 1
                continue
            if any(a <= E <= b for a, b in blocks):
                acc["origin blocked"] += 1
                continue
            cend = cls[si][W["cl"]]["end"]
            t60 = E + 60 * S
            fcs = [f for f, _ in fl if f > E]
            bcs = [a for a, _ in blocks if a > E]
            fmin = min(fcs) if fcs else None
            bmin = min(bcs) if bcs else None
            cens = min([t60, cend] + fcs + bcs)
            event = False
            stop = cens
            if nxt is not None and nxt["cl"] == W["cl"] and nxt["first"] - E <= 60 * S:
                Sp = nxt["first"]
                hard = min(fcs + bcs) if (fcs or bcs) else None
                if hard is None or Sp < hard:
                    if Sp <= cens or Sp <= min(t60, cend):
                        event = True
                        stop = Sp
            L = stop - E
            if L <= 0:
                acc["no follow-up"] += 1
                continue
            acc["retained"] += 1
            if not event and fmin is not None and fmin == stop and fmin < min(t60, cend) and (bmin is None or fmin < bmin):
                dup_cens += 1
            cases.append({"si": si, "sheet": s["name"], "tag": s["tag"], "date": s["date"],
                          "line": W["line"], "E": E, "L": L, "event": event})
    return cases, acc, dup_cens


# ---------------------------------------------------------------- covariates
class Cov:
    def __init__(self, sheets, S, shared, echo):
        self.S = S
        self.nw = {}  # si -> list of (ri) retained non-wearer
        self.wl = {}
        for si, s in enumerate(sheets):
            if not s["roles"] or s["screen_only"]:
                continue
            self.nw[si] = [ri for ri, r in enumerate(s["rows"])
                           if r["nonw"] and not r["unk"] and (si, ri) not in shared and (si, ri) not in echo]
            self.wl[si] = sorted(r["last"] for r in s["rows"] if r["wearer"] and not r["unk"])
        self.sheets = sheets

    def nw_lasts(self, shifts=None):
        out = {}
        for si, lst in self.nw.items():
            rows = self.sheets[si]["rows"]
            if shifts is None:
                out[si] = sorted(rows[ri]["last"] for ri in lst)
            else:
                out[si] = sorted(rows[ri]["last"] + shifts.get((si, ri), 0) for ri in lst)
        return out

    def x(self, lasts, si, t, cue="main"):
        S = self.S
        nl = lasts[si]
        br = bisect.bisect_right
        if cue == "main":
            z = 1 if br(nl, t) - br(nl, t - 2 * S) > 0 else 0
        else:
            bl = bisect.bisect_left
            z = 1 if bl(nl, t - S // 4) - bl(nl, t - 2 * S) > 0 else 0
        n = br(nl, t - 2 * S) - br(nl, t - 60 * S)
        wl = self.wl[si]
        m = br(wl, t) - br(wl, t - 60 * S)
        return (z, math.log1p(n), math.log1p(m))


def risk_structure(cases):
    """List of events: (case index i, [case indices j in risk set], e)."""
    by = collections.defaultdict(list)
    for k, c in enumerate(cases):
        by[c["tag"]].append(k)
    evs = []
    for tag in sorted(by):
        idx = by[tag]
        for i in idx:
            if cases[i]["event"]:
                e = cases[i]["L"]
                R = [j for j in idx if cases[j]["L"] >= e]
                evs.append((i, R, e))
    return evs


def design(cases, evs, cov, lasts, cue="main"):
    """Per event: (tag, date, xi, [xj])."""
    out = []
    for i, R, e in evs:
        xs = []
        xi = None
        for j in R:
            c = cases[j]
            v = cov.x(lasts, c["si"], c["E"] + e, cue)
            xs.append(v)
            if j == i:
                xi = v
        out.append((cases[i]["tag"], cases[i]["date"], xi, xs))
    return out


# ---------------------------------------------------------------- Cox
def cols(D, idx):
    return [(t, d, tuple(xi[k] for k in idx), [tuple(x[k] for k in idx) for x in xs]) for t, d, xi, xs in D]


def loglik(D, b, lam=1.0, deriv=True):
    p = len(b)
    ll = 0.0
    g = [0.0] * p
    H = [[0.0] * p for _ in range(p)]
    for _, _, xi, xs in D:
        etas = [sum(bk * xk for bk, xk in zip(b, x)) for x in xs]
        mx = max(etas)
        ws = [math.exp(v - mx) for v in etas]
        sw = sum(ws)
        ll += sum(bk * xk for bk, xk in zip(b, xi)) - (mx + math.log(sw))
        if deriv:
            mean = [sum(w * x[k] for w, x in zip(ws, xs)) / sw for k in range(p)]
            for k in range(p):
                g[k] += xi[k] - mean[k]
                for l in range(k, p):
                    v = sum(w * x[k] * x[l] for w, x in zip(ws, xs)) / sw - mean[k] * mean[l]
                    H[k][l] -= v
                    if l != k:
                        H[l][k] -= v
    ll -= lam / 2 * sum(v * v for v in b)
    for k in range(p):
        g[k] -= lam * b[k]
        H[k][k] -= lam
    return ll, g, H


def solve(A, y):
    n = len(y)
    M = [list(A[i]) + [y[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(D, p, fixed=None):
    """Newton from 0. fixed=(index, value) holds one coefficient."""
    b = [0.0] * p
    if fixed is not None:
        b[fixed[0]] = fixed[1]
    free = [k for k in range(p) if fixed is None or k != fixed[0]]
    for _ in range(100):
        ll, g, H = loglik(D, b)
        if not free:
            break
        Hs = [[-H[k][l] for l in free] for k in free]
        step = solve(Hs, [g[k] for k in free])
        for k, s in zip(free, step):
            b[k] += s
        if max(abs(s) for s in step) < 1e-10:
            break
    ll, g, H = loglik(D, b)
    return b, ll, H


def inv(A):
    n = len(A)
    cols_ = [solve(A, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[cols_[j][i] for j in range(n)] for i in range(n)]


def score(D, b):
    out = []
    for _, _, xi, xs in D:
        etas = [sum(bk * xk for bk, xk in zip(b, x)) for x in xs]
        mx = max(etas)
        out.append(sum(bk * xk for bk, xk in zip(b, xi)) - mx - math.log(sum(math.exp(v - mx) for v in etas)))
    return out


def heldout(D, full_idx, base_idx):
    dates = sorted(set(d for _, d, _, _ in D))
    per = {}
    allg = []
    for d in dates:
        tr = [r for r in D if r[1] != d]
        te = [r for r in D if r[1] == d]
        if not tr or not te:
            per[d] = None
            continue
        bf, _, _ = fit(cols(tr, full_idx), len(full_idx))
        bb, _, _ = fit(cols(tr, base_idx), len(base_idx))
        sf = score(cols(te, full_idx), bf)
        sb = score(cols(te, base_idx), bb)
        gl = [a - b for a, b in zip(sf, sb)]
        per[d] = sum(gl) / len(gl)
        allg += gl
    return (sum(allg) / len(allg) if allg else None), per


def profile(D, bhat, llhat):
    def drop(v):
        _, ll, _ = fit(D, 3, fixed=(0, v))
        return 2 * (llhat - ll)

    bounds = []
    for sgn in (-1, 1):
        inside = bhat
        out = bhat + sgn * 0.5
        while drop(out) <= 3.8415:
            inside = out
            out += sgn * 0.5
            if abs(out - bhat) > 50:
                return None
        while abs(out - inside) >= 1e-6:
            mid = (inside + out) / 2
            if drop(mid) <= 3.8415:
                inside = mid
            else:
                out = mid
        bounds.append((inside + out) / 2)
    return bounds


def Phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ---------------------------------------------------------------- rotations
def rotation_shifts(sheets, cls, cov, rng, sheet_order, flags=frozenset(), wrap_last=False):
    """Implementation correction (review finding 1): rows in flags (cross-view
    duplicate flags) keep shift 0. The observed exclusion and censoring rules never
    let a flagged row act as a cue, and the plan keeps flags as observed, so a
    rotated flagged row would add null exposure the observed data cannot have.
    flags=frozenset() reproduces the earlier version. Draws are unchanged.
    wrap_last (post hoc sensitivity, review finding 2): the plan moves a row back by L
    only when its shifted first click is >= cluster end, so a shifted last click can
    leave the cluster. With wrap_last a shifted last click >= cluster end is also
    moved back by L. Shifts are applied to last clicks only (covariates use only
    last clicks)."""
    shifts = {}
    for si in sheet_order:
        for c in cls[si]:
            L = c["end"] - c["start"]
            if L == 0:
                continue
            k = rng.randrange(1000000)
            assert (k * L) % 1000000 == 0
            u = k * L // 1000000
            if si not in cov.nw:
                continue
            members = set(c["rows"])
            for ri in cov.nw[si]:
                if ri in members and (si, ri) not in flags:
                    r = sheets[si]["rows"][ri]
                    sh = u if r["first"] + u < c["end"] else u - L
                    if wrap_last and r["last"] + sh >= c["end"]:
                        sh = u - L
                    shifts[(si, ri)] = sh
    return shifts


def fast_design(cases, evs, cov):
    """Precompute query points; return function lasts -> design (full model)."""
    q = []
    for i, R, e in evs:
        q.append([(cases[j]["si"], cases[j]["E"] + e, j == i) for j in R])
    wcache = [[math.log1p(bisect.bisect_right(cov.wl[si], t) - bisect.bisect_right(cov.wl[si], t - 60 * cov.S))
               for si, t, _ in qq] for qq in q]
    S2, S60 = 2 * cov.S, 60 * cov.S
    br = bisect.bisect_right

    def build(lasts):
        D = []
        O = 0
        for qq, ww in zip(q, wcache):
            xs = []
            xi = None
            for (si, t, me), w in zip(qq, ww):
                nl = lasts[si]
                a2 = br(nl, t - S2)
                z = 1 if br(nl, t) - a2 > 0 else 0
                v = (z, math.log1p(a2 - br(nl, t - S60)), w)
                xs.append(v)
                if me:
                    xi = v
            O += xi[0]
            D.append((None, None, xi, xs))
        return D, O
    return build


# ---------------------------------------------------------------- reporting
def counts(cases, D):
    out = collections.OrderedDict()
    keys = [("all", lambda c: True)]
    for d in sorted(set(c["date"] for c in cases)):
        keys.append(("date " + d, lambda c, d=d: c["date"] == d))
    for t in sorted(set(c["tag"] for c in cases)):
        keys.append(("tag " + t, lambda c, t=t: c["tag"] == t))
    for name, f in keys:
        sel = [c for c in cases if f(c)]
        ev = [r for r in D if f({"date": r[1], "tag": r[0]})]
        O = sum(r[2][0] for r in ev)
        Eo = sum(sum(x[0] for x in r[3]) / len(r[3]) for r in ev)
        out[name] = (len(sel), len(ev), O, Eo)
    return out


def analyse(label, cases, cov, lasts, cue="main", full_idx=(0, 1, 2), base_idx=(1, 2), short=False):
    evs = risk_structure(cases)
    D = design(cases, evs, cov, lasts, cue)
    p = len(full_idx)
    bf, llf, H = fit(cols(D, full_idx), p)
    bb, _, _ = fit(cols(D, base_idx), len(base_idx))
    gain, per = heldout(D, full_idx, base_idx)
    O = sum(r[2][0] for r in D)
    Eo = sum(sum(x[0] for x in r[3]) / len(r[3]) for r in D)
    print("[%s] intervals %d events %d O %d E_own %s O/E_own %s" % (
        label, len(cases), len(D), O, fmt(Eo), fmt(O / Eo if Eo else None)))
    print("[%s] full beta %s HR %s ; base beta %s ; held-out gain pooled %s per date %s" % (
        label, [fmt(v) for v in bf], fmt(math.exp(bf[0])), [fmt(v) for v in bb], fmt(gain),
        {k: fmt(v) for k, v in per.items()}))
    return D, bf, llf, H, bb, gain, per, O, Eo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=499)
    ap.add_argument("--cases-tsv", default=None)
    ap.add_argument("--no-alt-rotation", action="store_true")
    ap.add_argument("--no-screen-views", action="store_true",
                    help="earlier version: do not read the excluded clips for the duplicate screen")
    ap.add_argument("--rotate-flagged", action="store_true",
                    help="earlier version of the null (before review finding 1): rotate flagged rows")
    ap.add_argument("--self-test", action="store_true", help="synthetic rotation tests only")
    a = ap.parse_args()
    if a.self_test or not a.root:
        sys.exit(0 if self_test() else 1)
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    ntag = date_check(a.root)
    print("date check: %d S19A tags match day-of-year convention; sw115b, sw133b, sw134a in 2016" % ntag)
    sheets = read_sheets(a.root, repo, screen_views=not a.no_screen_views)
    S = scale_times(sheets)
    scored = [s for s in sheets if not s["screen_only"]]
    print("sheets read: %d (with roles %d, without roles %d); screen-only views %d (%d rows)" % (
        len(scored), sum(s["roles"] for s in scored), sum(not s["roles"] for s in scored),
        len(sheets) - len(scored), sum(len(s["rows"]) for s in sheets if s["screen_only"])))
    unk = sum(r["unk"] for s in sheets for r in s["rows"])
    print("unknown-end rows: %d" % unk)

    flags = dup_flags(sheets, S, wearer_only=False)
    flags_ww = dup_flags(sheets, S, wearer_only=True)
    shared, echo = screens(sheets, S)
    cls = clusters(sheets, S)
    def in_scored(fl):
        return [(si, ri) for si, ri in fl if not sheets[si]["screen_only"]]
    print("flagged rows (rule 7, any role) in scored sheets: %d ; wearer rows among them %d ; in screen-only views %d" % (
        len(in_scored(flags)), sum(sheets[si]["rows"][ri]["wearer"] for si, ri in in_scored(flags)),
        len(flags) - len(in_scored(flags))))
    print("flagged rows (wearer-wearer rule) in scored sheets: %d" % len(in_scored(flags_ww)))
    print("screened non-wearer rows: shared %d, echo %d, union %d" % (
        len(shared), len(echo), len(shared | echo)))
    print("clusters: %d total, %d with L>0" % (sum(len(c) for c in cls),
                                              sum(1 for c in cls for x in c if x["end"] > x["start"])))

    cases, acc, dup_cens = build_cases(sheets, cls, flags, S)
    print("exclusion accounting:")
    tot = 0
    for r in REASONS:
        print("  %-15s %d" % (r, acc[r]))
        tot += acc[r]
    ncand = sum(len(s["rows"]) if not s["roles"] else sum(r["wearer"] for r in s["rows"]) for s in scored)
    print("  total %d = candidates %d (%s)" % (tot, ncand, "reconciled" if tot == ncand else "MISMATCH"))
    print("duplicate rule: excluded %d cases, censored %d retained cases" % (acc["duplicate flag"], dup_cens))

    if a.cases_tsv:
        parent = os.path.dirname(a.cases_tsv)
        if parent:  # a bare filename has no parent to create (review finding 3)
            os.makedirs(parent, exist_ok=True)
        with open(a.cases_tsv, "w") as f:
            f.write("sheet\tline\tE\tfollowup\tevent\n")
            for c in cases:
                f.write("%s\t%d\t%.10f\t%.10f\t%d\n" % (c["sheet"], c["line"], c["E"] / S, c["L"] / S, int(c["event"])))
        print("case table written: %s (%d rows)" % (a.cases_tsv, len(cases)))

    cov = Cov(sheets, S, shared, echo)
    lasts = cov.nw_lasts()
    print("retained non-wearer rows in covariates: %d" % sum(len(v) for v in cov.nw.values()))

    print("\n=== main analysis ===")
    D, bf, llf, H, bb, gain, per, O, Eo = analyse("main", cases, cov, lasts)
    print("counts (intervals, events, O, E_own):")
    cnt = counts(cases, D)
    for k, v in cnt.items():
        print("  %-16s intervals %4d events %4d O %4d E_own %s" % (k, v[0], v[1], v[2], fmt(v[3])))
    tag_ev = {k[4:]: v[1] for k, v in cnt.items() if k.startswith("tag ")}
    domtag = sorted(tag_ev, key=lambda t: (-tag_ev[t], t))[0]
    dv = cnt["tag " + domtag]
    print("dominant tag %s: share of events %s, share of cue events %s" % (
        domtag, fmt(dv[1] / len(D)), fmt(dv[2] / O if O else None)))
    print("full model beta: z %s a %s w %s ; HR %s" % (fmt(bf[0]), fmt(bf[1]), fmt(bf[2]), fmt(math.exp(bf[0]))))
    print("base model beta: a %s w %s" % (fmt(bb[0]), fmt(bb[1])))
    print("held-out gain (nats/event): pooled %s" % fmt(gain))
    for d, v in per.items():
        print("  held-out date %s gain %s" % (d, fmt(v)))
    perdate = {}
    for d in sorted(set(c["date"] for c in cases)):
        sub = [r for r in D if r[1] == d]
        b, _, _ = fit(cols(sub, (0, 1, 2)), 3)
        perdate[d] = b[0]
        print("beta_cue fitted on %s alone: %s (HR %s), events %d" % (d, fmt(b[0]), fmt(math.exp(b[0])), len(sub)))
    sub = [r for r in D if r[0] != domtag]
    b_nodom, _, _ = fit(cols(sub, (0, 1, 2)), 3)
    print("beta_cue without tag %s: %s (HR %s), events %d" % (domtag, fmt(b_nodom[0]), fmt(math.exp(b_nodom[0])), len(sub)))
    Dfull = cols(D, (0, 1, 2))
    pr = profile(Dfull, bf[0], llf)
    if pr:
        print("profile 95%% interval beta_cue [%s, %s] ; HR [%s, %s] (model-based)" % (
            fmt(pr[0]), fmt(pr[1]), fmt(math.exp(pr[0])), fmt(math.exp(pr[1]))))
    else:
        print("profile interval: unbounded")
    Iinv = inv([[-v for v in row] for row in H])
    se = math.sqrt(Iinv[0][0])
    power = Phi(abs(math.log(0.78)) / se - 1.6449)
    print("SE beta_cue %s ; approximate power %s" % (fmt(se), fmt(power)))

    # rotations
    evs = risk_structure(cases)
    build = fast_design(cases, evs, cov)
    D0, O0 = build(lasts)
    assert O0 == O

    held = frozenset() if a.rotate_flagged else frozenset(flags)

    def run_rot(order, n, wrap_last=False):
        rng = random.Random(20261221)
        betas, Os = [], []
        for _ in range(n):
            sh = rotation_shifts(sheets, cls, cov, rng, order, held, wrap_last)
            Dr, Or = build(cov.nw_lasts(sh))
            b, _, _ = fit(Dr, 3)
            betas.append(b[0])
            Os.append(Or)
        if n == 0:
            return None, None, None, None
        Er = sum(Os) / n
        pl = (1 + sum(1 for v in betas if v <= bf[0])) / (n + 1)
        pu = (1 + sum(1 for v in betas if v >= bf[0])) / (n + 1)
        return Er, pl, pu, betas

    order_all = sorted((i for i in range(len(sheets)) if not sheets[i]["screen_only"]),
                       key=lambda i: sheets[i]["name"])
    Er, pl, pu, betas = run_rot(order_all, a.rotations)
    print("\n=== rotation null (%d rotations, all sheets in draw order%s) ===" % (
        a.rotations, "; earlier version: flagged rows rotated" if a.rotate_flagged else "; flagged rows held"))
    oer = O / Er if Er else None
    print("E_rot %s O %d O/E_rot %s p_lower %s p_upper %s" % (fmt(Er), O, fmt(oer), fmt(pl), fmt(pu)))
    if betas:
        print("mean beta_cue,r %s" % fmt(sum(betas) / len(betas)))
    if not a.no_alt_rotation and a.rotations > 0:
        order_roles = [i for i in order_all if sheets[i]["roles"]]
        Er2, pl2, pu2, _ = run_rot(order_roles, a.rotations)
        print("[diagnostic, alt draw order: role sheets only] E_rot %s O/E_rot %s p_lower %s p_upper %s" % (
            fmt(Er2), fmt(O / Er2 if Er2 else None), fmt(pl2), fmt(pu2)))

    if a.rotations > 0:
        for nm, od in (("all sheets", order_all), ("role sheets only", [i for i in order_all if sheets[i]["roles"]])):
            Er3, pl3, pu3, b3 = run_rot(od, a.rotations, wrap_last=True)
            print("[post hoc, review finding 2, no gate: last clicks wrapped; draw order %s] E_rot %s O/E_rot %s "
                  "mean beta_cue,r %s p_lower %s p_upper %s" % (nm, fmt(Er3), fmt(O / Er3 if Er3 else None),
                                                                fmt(sum(b3) / len(b3)), fmt(pl3), fmt(pu3)))

    print("\n=== sensitivity (no gate) ===")
    analyse("cue window (0.25,2]", cases, cov, lasts, cue="sens")
    cases_ww, acc_ww, dc_ww = build_cases(sheets, cls, flags_ww, S)
    print("[wearer-wearer dup rule] accounting %s ; dup censored %d" % (dict(acc_ww), dc_ww))
    analyse("wearer-wearer dup rule", cases_ww, cov, lasts)
    analyse("full without w", cases, cov, lasts, full_idx=(0, 1), base_idx=(1,))
    analyse("without tag " + domtag, [c for c in cases if c["tag"] != domtag], cov, lasts)

    print("\n=== post hoc review sensitivities (no gate; point estimates, the scorer adds rotations) ===")
    uncertain = {"sw140b_Coda_27.xls", "sw143a_Coda_8.xls"}
    for si in range(len(sheets)):
        if sheets[si]["name"] in uncertain:
            sheets[si]["screen_only"] = True
    cases_u, acc_u, _ = build_cases(sheets, cls, flags, S)
    cov_u = Cov(sheets, S, shared, echo)
    analyse("without sw140b/27 and sw143a/8", cases_u, cov_u, cov_u.nw_lasts())
    for si in range(len(sheets)):
        if sheets[si]["name"] in uncertain:
            sheets[si]["screen_only"] = False

    # IPI-near (#71 band): |IPI - median IPI of the wearer's latest five finished codas| <= 0.10 ms
    near = set()
    for si, lst in cov.nw.items():
        rows = sheets[si]["rows"]
        wr = sorted((r["last"], r["line"], r["ipi"]) for r in rows
                    if r["wearer"] and not r["unk"] and r["ipi"] is not None)
        for ri in lst:
            r = rows[ri]
            prev = [ip for last, _, ip in wr if last <= r["last"]][-5:]
            if not prev or r["ipi"] is None:
                continue
            prev.sort()
            k = len(prev)
            med = prev[k // 2] if k % 2 else (prev[k // 2 - 1] + prev[k // 2]) / 2
            if abs(r["ipi"] - med) <= Fraction(1, 10):
                near.add((si, ri))
    print("IPI-near retained non-wearer rows: %d of %d" % (len(near), sum(len(v) for v in cov.nw.values())))
    keep_nw = cov.nw
    cov.nw = {si: [ri for ri in lst if (si, ri) not in near] for si, lst in keep_nw.items()}
    analyse("IPI-near removed", cases, cov, cov.nw_lasts())
    cov.nw = {si: [ri for ri in lst if (si, ri) in near] for si, lst in keep_nw.items()}
    analyse("IPI-near alone", cases, cov, cov.nw_lasts())
    cov.nw = keep_nw

    print("\n=== verdict ===")
    if len(D) < 100 or Eo < 20:
        v = "evidence gap"
    elif Er is not None and oer >= 1:
        v = "failed transfer (premise)"
    elif (bf[0] < 0 and pl is not None and pl <= 0.05 and gain is not None and gain > 0
          and all(b < 0 for b in perdate.values())):
        v = "supported (transferred, exploratory)"
    elif (bf[0] >= 0 and pr and math.exp(pr[0]) > 0.78) or (bf[0] > 0 and pu is not None and pu <= 0.05):
        v = "failed transfer"
    else:
        v = "inconclusive"
    print("verdict: %s" % v)
    if v == "inconclusive" and power < 0.5:
        print("note: approximate power %s < 0.5 -> underpowered" % fmt(power))


def self_test():
    """Synthetic checks of the rotation (review corrections)."""
    ok = True

    def check(c, msg):
        nonlocal ok
        print(("PASS " if c else "FAIL ") + msg)
        ok = ok and c

    def mk(name, tag, rows):
        return {"name": name, "tag": tag, "date": "2030-01-01", "roles": True, "screen_only": False,
                "rows": [{"line": i + 2, "size": len(t), "focal": f, "ftimes": [Fraction(x) for x in t],
                          "ipi": None} for i, (f, t) in enumerate(rows)]}

    # finding 1: the sole non-wearer coda is flagged (its gaps match a wearer row on the other tag)
    wr = [(1, [6 * k + 0.2 * j for j in range(5)]) for k in range(30)]
    fl = (0, [100.5 + 0.25 * j for j in range(4)])
    sheets = [mk("sw900a_Coda_1.xls", "sw900a", wr + [fl]),
              mk("sw900b_Coda_1.xls", "sw900b", [(1, [500 + 0.25 * j for j in range(4)])])]
    S = scale_times(sheets)
    flags = dup_flags(sheets, S, wearer_only=False)
    shared, echo = screens(sheets, S)
    cls = clusters(sheets, S)
    cases, _, _ = build_cases(sheets, cls, flags, S)
    cov = Cov(sheets, S, shared, echo)
    build = fast_design(cases, risk_structure(cases), cov)
    _, O = build(cov.nw_lasts())
    rng = random.Random(20261221)
    new = [build(cov.nw_lasts(rotation_shifts(sheets, cls, cov, rng, [0, 1], frozenset(flags))))[1]
           for _ in range(199)]
    rng = random.Random(20261221)
    old = [build(cov.nw_lasts(rotation_shifts(sheets, cls, cov, rng, [0, 1])))[1] for _ in range(199)]
    check((0, len(wr)) in flags and O == 0 and all(o == 0 for o in new),
          "flagged non-wearer row held: O_r = O = 0 in every draw")
    check(any(o > 0 for o in old), "earlier version (flagged row rotated) gives O_r > 0 in %d/199 draws"
          % sum(o > 0 for o in old))
    # finding 2: cluster [0, 10.01], non-wearer coda 1-5 s; some draws push its end past the cluster
    sheets = [mk("sw900a_Coda_1.xls", "sw900a",
                 [(1, [0.2 * j for j in range(5)]), (0, [1, 2, 3, 4, 5]), (1, [10, 10.01])])]
    S = scale_times(sheets)
    cls = clusters(sheets, S)
    cov = Cov(sheets, S, set(), set())
    c = cls[0][0]
    outside = inside = 0
    for wl in (False, True):
        rng = random.Random(7)
        for _ in range(50):
            sh = rotation_shifts(sheets, cls, cov, rng, [0], frozenset(), wl)
            end = sheets[0]["rows"][1]["last"] + sh[(0, 1)]
            if wl:
                inside += c["start"] <= end < c["end"]
            else:
                outside += end >= c["end"]
    check(outside > 0, "plan rule: %d/50 rotated ends fall beyond the cluster end" % outside)
    check(inside == 50, "wrap_last: every rotated end inside the cluster (%d/50)" % inside)
    print("SELF-TEST", "OK" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    main()
