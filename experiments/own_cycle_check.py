#!/usr/bin/env python3
"""Independent calculation check of experiments/own-cycle-plan.md.

Written from the plan text only (not from own_cycle.py). Standard library only.

    python3 -I experiments/own_cycle_check.py "$D" [--rotations N] [--cases FILE]
    python3 -I experiments/own_cycle_check.py --test
"""
import argparse
import bisect
import collections
import csv
import hashlib
import math
import os
import random
import sys
from fractions import Fraction

S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
MANIFEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "own-cycle.sha256")
SEED = 20261221
LAMBDA = 1.0

NOTES = [
    "Clicks: only ICI1..ICI(min(nClicks,41)-1) are read; walking stops at the first "
    "non-positive (or blank) ICI; complete iff nClicks<=40 and all nClicks-1 ICIs positive. "
    "Reach = last known click (TsTo if ICI1 non-positive).",
    "Duplicate flag: compares all 40 stored ICI columns (ICI1..ICI40, blanks treated as 0) "
    "with |diff|<=0.002 s exactly, plus equal nClicks; the partner may be any row "
    "(wearer, other or blank Focal) on a different tag with the same S01-derived date.",
    "S01 Date: the 2014-2016 rows are stored dd-mm-yyyy (with '-'), others dd/mm/yyyy; both "
    "are parsed as day, month, year.",
    "Tag date: most common S01 date among the tag's codaNUM2018 values (ties -> earliest date).",
    "Clusters use all rows on the tag (any Focal, flagged or not); start <= running max reach + 30 s joins.",
    "'focal unknown' counts every row with blank Focal (all rows of such tags) as a candidate.",
    "W' = next wearer row (Focal=1) after W in (start, line) order, regardless of flags/completeness.",
    "Blocked span = closed [last known click, last known click + 7 s] of every other-voice "
    "unknown-end row on the tag (flagged or not). Origin blocked iff some span has b <= E <= b+7. "
    "Entry = smallest b > E.",
    "Follow-up end = min over: S' (if same cluster as W and S'-E<=60), E+60, cluster end of W, "
    "first blocked-span entry. Ties resolved in the plan's listing order (event wins).",
    "For the duplicate-window check the end of follow-up is clamped to >= E (when S'<=E the "
    "window is [E-60, E]); duplicate check is a closed-interval intersection with [start, reach].",
    "Other-voice covariates (z, a) use all complete Focal=0 rows of the tag, flagged or not "
    "(any flagged row in the history window already excludes the interval); w uses complete "
    "unflagged Focal=1 rows.",
    "Held-out gain: every date with >=1 event is a fold (dates without events add no held-out "
    "events); training = all other dates. Per-date gain = mean over that date's events. Scored dates: >=10 events.",
    "Jackknife over dates with >=1 event; mean is the mean of the leave-one-out betas.",
    "Dominant date ties -> earliest date. Verdict premise uses O/E_rot; with 0 rotations "
    "E_rot is unknown and the premise check is skipped (cannot be supported anyway).",
    "Rotation draw order: all tags in the S19A file (including blank-Focal tag sw133b) in "
    "sorted order, clusters by start, one draw per cluster with L>0. Shift applies to "
    "unflagged Focal=0 rows only (duplicate-flagged rows keep their observed ends; "
    "correction after review of #465); the wrap test is shifted start >= cluster end.",
    "Sensitivity 1 changes only z to end in (t-2, t-0.25]; a stays (t-60, t-2]. "
    "Sensitivity 3 uses full (z, a) vs base (a).",
    "Newton: the step is applied, then convergence is checked on max|step|.",
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(indir):
    want = {}
    with open(MANIFEST, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if ln:
                hx, name = ln.split(None, 1)
                want[name.strip().lstrip("*")] = hx
    for rel in (S19A, S01):
        got = sha256(os.path.join(indir, rel))
        if want.get(rel) != got:
            sys.exit("hash mismatch for %s: %s" % (rel, got))


def frac(s):
    s = s.strip()
    if s == "":
        return None
    return Fraction(s)


# ---------------------------------------------------------------- loading
class Row:
    __slots__ = ("tag", "line", "focal", "start", "nclicks", "icis", "complete", "end",
                 "reach", "num", "flag", "cluster", "s", "e", "r")


def load(indir):
    rows = []
    with open(os.path.join(indir, S19A), encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        for idx, d in enumerate(rd):
            r = Row()
            r.tag = d["Tag"].strip()
            r.line = idx + 2
            fv = d["Focal"].strip()
            if fv == "":
                r.focal = None
            elif Fraction(fv) == 1:
                r.focal = 1
            elif Fraction(fv) == 0:
                r.focal = 0
            else:
                raise ValueError("bad Focal %r line %d" % (fv, r.line))
            r.start = Fraction(d["TsTo"].strip())
            r.nclicks = int(d["nClicks"].strip())
            r.icis = [frac(d["ICI%d" % i]) for i in range(1, 41)]
            nread = min(r.nclicks, 41) - 1
            t = r.start
            known = 1
            for i in range(nread):
                v = r.icis[i]
                if v is None or v <= 0:
                    break
                t += v
                known += 1
            r.reach = t
            r.complete = r.nclicks <= 40 and known == r.nclicks
            r.end = t if r.complete else None
            r.num = d["codaNUM2018"].strip()
            r.flag = False
            rows.append(r)
    dates = {}
    with open(os.path.join(indir, S01), encoding="utf-8-sig", newline="") as f:
        for d in csv.DictReader(f):
            ds = d["Date"].strip().replace("-", "/")
            dd, mm, yy = ds.split("/")
            dates[d["codaNUM2018"].strip()] = "%04d-%02d-%02d" % (int(yy), int(mm), int(dd))
    cnt = collections.defaultdict(collections.Counter)
    for r in rows:
        if r.num in dates:
            cnt[r.tag][dates[r.num]] += 1
    tagdate = {}
    for tag in sorted({r.tag for r in rows}):
        c = cnt[tag]
        if not c:
            sys.exit("no S01 date for tag %s" % tag)
        best = max(c.values())
        tagdate[tag] = min(k for k, v in c.items() if v == best)
    for t in ("sw115b", "sw133b", "sw134a"):
        assert tagdate[t].startswith("2016"), (t, tagdate[t])
    return rows, tagdate


def flag_duplicates(rows, tagdate):
    TOL = Fraction(2, 1000)
    by_key = collections.defaultdict(list)
    for r in rows:
        by_key[(tagdate[r.tag], r.nclicks)].append(r)
    z = Fraction(0)
    for r in rows:
        if r.focal != 1:
            continue
        a = [v if v is not None else z for v in r.icis]
        for o in by_key[(tagdate[r.tag], r.nclicks)]:
            if o.tag == r.tag:
                continue
            b = [v if v is not None else z for v in o.icis]
            if all(abs(x - y) <= TOL for x, y in zip(a, b)):
                r.flag = True
                o.flag = True


# ---------------------------------------------------------------- ticks
def to_ticks(rows):
    den = 100
    for r in rows:
        for v in (r.start, r.reach):
            den = den * v.denominator // math.gcd(den, v.denominator)
    den *= 1000000
    for r in rows:
        r.s = int(r.start * den)
        r.r = int(r.reach * den)
        r.e = r.r if r.complete else None
    return den


# ---------------------------------------------------------------- intervals
class Tagdata:
    pass


def build(rows, tagdate, D):
    S2, S60, S30, S7 = 2 * D, 60 * D, 30 * D, 7 * D
    bytag = collections.defaultdict(list)
    for r in rows:
        bytag[r.tag].append(r)
    reasons = collections.Counter()
    intervals = []
    tags = {}
    for tag in sorted(bytag):
        rs = sorted(bytag[tag], key=lambda r: (r.s, r.line))
        clusters = []  # [start, end, rows]
        for r in rs:
            if clusters and r.s <= clusters[-1][1] + S30:
                c = clusters[-1]
                c[1] = max(c[1], r.r)
                c[2].append(r)
            else:
                clusters.append([r.s, r.r, [r]])
        for ci, c in enumerate(clusters):
            for r in c[2]:
                r.cluster = ci
        td = Tagdata()
        td.tag = tag
        td.date = tagdate[tag]
        td.clusters = clusters
        td.others = [r for r in rs if r.focal == 0]
        td.other_complete = [r for r in td.others if r.complete]
        td.wear_ends = sorted(r.e for r in rs if r.focal == 1 and r.complete and not r.flag)
        td.blocks = sorted(r.r for r in td.others if not r.complete)
        flagged = [r for r in rs if r.flag]
        tags[tag] = td
        wear = [r for r in rs if r.focal == 1]
        for r in rs:
            if r.focal is None:
                reasons["focal unknown"] += 1
        for k, W in enumerate(wear):
            Wn = wear[k + 1] if k + 1 < len(wear) else None
            if not W.complete:
                reasons["unknown end"] += 1
                continue
            E = W.e
            cend = clusters[W.cluster][1]
            cands = []  # (time, priority, kind)
            if Wn is not None and Wn.cluster == W.cluster and Wn.s - E <= S60:
                cands.append((Wn.s, 1, "event"))
            cands.append((E + S60, 2, "60s"))
            cands.append((cend, 3, "cluster end"))
            i = bisect.bisect_right(td.blocks, E)
            if i < len(td.blocks):
                cands.append((td.blocks[i], 4, "blocked"))
            fend, _, kind = min(cands)
            fend_c = max(fend, E)
            lo = E - S60
            if W.flag or (Wn is not None and Wn.flag) or any(
                    f.s <= fend_c and f.r >= lo for f in flagged):
                reasons["duplicate flag"] += 1
                continue
            if Wn is not None and Wn.s <= E:
                reasons["own overlap"] += 1
                continue
            if any(b <= E <= b + S7 for b in td.blocks):
                reasons["origin blocked"] += 1
                continue
            if fend - E <= 0:
                reasons["no follow-up"] += 1
                continue
            reasons["retained"] += 1
            intervals.append(dict(tag=tag, date=td.date, line=W.line, E=E, fu=fend - E,
                                  event=(kind == "event"), cl=W.cluster, tline=(Wn.line if Wn else None),
                                  tstart=(Wn.s if Wn else None)))
    return intervals, reasons, tags


# ---------------------------------------------------------------- covariates
def other_ends_obs(td):
    return sorted(r.e for r in td.other_complete)


def other_ends_rot(td, offsets):
    ends = []
    for r in td.other_complete:
        if r.flag:
            # correction after review of #465: a duplicate-flagged row never
            # acts as a cue or activity in the observed sample, so it is held
            # at its observed end in every rotation (draw order unchanged)
            ends.append(r.e)
            continue
        c = td.clusters[r.cluster]
        u = offsets.get((td.tag, r.cluster), 0)
        s = r.s + u
        e = r.e + u
        if s >= c[1]:
            L = c[1] - c[0]
            s -= L
            e -= L
        ends.append(e)
    ends.sort()
    return ends


def self_test():
    """Synthetic regression (after review of #465): a flagged other row keeps its
    observed end under rotation; an unflagged row in the same cluster moves."""
    td = Tagdata()
    td.tag = "A"
    td.clusters = [[0, 100, []]]
    rows = []
    for line, (s, e, flag) in enumerate(((10, 12, False), (40, 42, True)), 2):
        r = Row()
        r.line, r.s, r.e, r.flag, r.cluster = line, s, e, flag, 0
        rows.append(r)
    td.other_complete = rows
    assert other_ends_rot(td, {("A", 0): 0}) == [12, 42]
    assert other_ends_rot(td, {("A", 0): 70}) == [42, 82]       # flagged 42 held, 12 -> 82
    assert other_ends_rot(td, {("A", 0): 95}) == [7, 42]        # wrap: 10+95 >= 100
    print("checker self-tests passed")


def make_data(intervals, tags, oends, D, cue_lo=0, keep=None, local=False):
    """Per event: (stratum, date, x_event, [(x, count)], z_event_risk_mean).

    keep: tuple of covariate names out of ('z','a','w').  Returns list of events, each with
    full raw (z, n, m) vectors; model matrices are formed later.
    cue window (t-2, t-cue_lo].
    local (post hoc, after review): risk sets keep only intervals of the same
    tag and the same activity cluster; covariates and strata are unchanged."""
    S2, S60 = 2 * D, 60 * D
    lo_cue = cue_lo
    bystr = collections.defaultdict(list)
    for iv in intervals:
        bystr[iv["tag"]].append(iv)
    events = []
    for tag in sorted(bystr):
        ivs = bystr[tag]
        td = tags[tag]
        oe = oends[tag]
        we = td.wear_ends
        br = bisect.bisect_right
        for iv in ivs:
            if not iv["event"]:
                continue
            ei = iv["fu"]
            cnt = collections.Counter()
            xi = None
            for j in ivs:
                if j["fu"] < ei or (local and j["cl"] != iv["cl"]):
                    continue
                t = j["E"] + ei
                z = 1 if br(oe, t - lo_cue) - br(oe, t - S2) > 0 else 0
                n = br(oe, t - S2) - br(oe, t - S60)
                m = br(we, t) - br(we, t - S60)
                key = (z, n, m)
                cnt[key] += 1
                if j is iv:
                    xi = key
            events.append((tag, iv["date"], xi, list(cnt.items())))
    return events


def design(events, cols):
    LOG = [math.log(1 + k) for k in range(0, 2000)]

    def f(key):
        z, n, m = key
        out = []
        for c in cols:
            if c == "z":
                out.append(float(z))
            elif c == "a":
                out.append(LOG[n])
            else:
                out.append(LOG[m])
        return tuple(out)
    res = []
    for tag, date, xi, risk in events:
        res.append((tag, date, f(xi), [(f(k), c) for k, c in risk]))
    return res


# ---------------------------------------------------------------- Cox
def solve(A, b):
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(X, p):
    beta = [0.0] * p
    for it in range(100):
        g = [-LAMBDA * b for b in beta]
        H = [[(LAMBDA if i == j else 0.0) for j in range(p)] for i in range(p)]  # negative Hessian
        for _, _, xi, risk in X:
            s0 = 0.0
            s1 = [0.0] * p
            s2 = [[0.0] * p for _ in range(p)]
            for x, c in risk:
                w = c * math.exp(sum(a * b for a, b in zip(x, beta)))
                s0 += w
                for a in range(p):
                    wa = w * x[a]
                    s1[a] += wa
                    for b in range(a, p):
                        s2[a][b] += wa * x[b]
            for a in range(p):
                g[a] += xi[a] - s1[a] / s0
                for b in range(a, p):
                    v = s2[a][b] / s0 - s1[a] * s1[b] / (s0 * s0)
                    H[a][b] += v
                    if b != a:
                        H[b][a] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            return beta
    return beta


def logp(X, beta):
    out = []
    for _, _, xi, risk in X:
        lse = math.log(sum(c * math.exp(sum(a * b for a, b in zip(x, beta))) for x, c in risk))
        out.append(sum(a * b for a, b in zip(xi, beta)) - lse)
    return out


def heldout(events, full_cols, base_cols):
    XF = design(events, full_cols)
    XB = design(events, base_cols)
    dates = sorted({e[1] for e in events})
    per = {}
    allg = []
    for d in dates:
        trF = [e for e in XF if e[1] != d]
        trB = [e for e in XB if e[1] != d]
        teF = [e for e in XF if e[1] == d]
        teB = [e for e in XB if e[1] == d]
        bF = fit(trF, len(full_cols))
        bB = fit(trB, len(base_cols))
        g = [a - b for a, b in zip(logp(teF, bF), logp(teB, bB))]
        per[d] = (len(g), sum(g) / len(g))
        allg.extend(g)
    return sum(allg) / len(allg), per


def analyse(events, full_cols=("z", "a", "w"), base_cols=("a", "w")):
    XF = design(events, full_cols)
    beta = fit(XF, len(full_cols))
    gain, per = heldout(events, full_cols, base_cols)
    dates = sorted({e[1] for e in events})
    jk = []
    for d in dates:
        jk.append(fit([e for e in XF if e[1] != d], len(full_cols))[0])
    D = len(jk)
    mean = sum(jk) / D
    se = math.sqrt((D - 1) / D * sum((b - mean) ** 2 for b in jk)) if D > 1 else float("nan")
    ne = collections.Counter(e[1] for e in events)
    best = max(ne.values())
    dom = min(d for d in ne if ne[d] == best)
    bdom = fit([e for e in XF if e[1] != dom], len(full_cols))
    return dict(beta=beta, gain=gain, per=per, jk_se=se, dom=dom, bdom=bdom[0], nev=ne)


def O_Eown(events):
    O = sum(1 for e in events if e[2][0] == 1)
    Eo = sum(sum(c for k, c in risk if k[0] == 1) / sum(c for k, c in risk)
             for _, _, _, risk in events)
    return O, Eo


def verdict(nev, O, Erot, beta, prot_lo, prot_hi, gain, per, bdom, ci_lo_hr, nrot):
    if nev < 100 or O < 30 or (Erot is not None and Erot > 0 and O / Erot >= 1) or \
            (Erot is not None and Erot == 0):
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    pos = sum(1 for g in scored if g > 0)
    if (beta < 0 and nrot >= 1 and prot_lo is not None and prot_lo <= 0.05 and gain > 0
            and scored and pos * 2 >= len(scored) and bdom < 0):
        return "supported (H_turn)"
    if (beta >= 0 and ci_lo_hr > 0.70) or (beta > 0 and prot_hi is not None and prot_hi <= 0.05):
        return "refuted (H_turn)"
    return "inconclusive"


def fmt(v):
    return "%.6f" % v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("indir", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--rotations", type=int, default=499)
    ap.add_argument("--cases")
    ap.add_argument("--rot-tags", choices=("all", "cases"), default="all",
                    help="tags whose clusters consume rotation draws")
    a = ap.parse_args()
    if a.test:
        self_test()
        return
    if not a.indir:
        sys.exit("give the input directory D")
    verify(a.indir)
    rows, tagdate = load(a.indir)
    flag_duplicates(rows, tagdate)
    D = to_ticks(rows)
    intervals, reasons, tags = build(rows, tagdate, D)

    print("== tag dates (most common S01 date)")
    for t in sorted(tagdate):
        print("  %s %s" % (t, tagdate[t]))
    print("duplicate-flagged rows: %d (wearer %d, other %d, unknown focal %d)" % (
        sum(r.flag for r in rows), sum(r.flag and r.focal == 1 for r in rows),
        sum(r.flag and r.focal == 0 for r in rows), sum(r.flag and r.focal is None for r in rows)))
    print("== exclusions (first reason)")
    order = ["focal unknown", "unknown end", "duplicate flag", "own overlap", "origin blocked",
             "no follow-up", "retained"]
    for k in order:
        print("  %-15s %d" % (k, reasons[k]))
    tot = sum(reasons.values())
    ncand = sum(1 for r in rows if r.focal == 1) + sum(1 for r in rows if r.focal is None)
    print("  total %d = candidate rows %d (%s)" % (tot, ncand, "OK" if tot == ncand else "MISMATCH"))
    nev = sum(iv["event"] for iv in intervals)
    print("retained intervals %d, events %d" % (len(intervals), nev))

    oobs = {t: other_ends_obs(tags[t]) for t in tags}
    events = make_data(intervals, tags, oobs, D)
    O, Eown = O_Eown(events)

    def table(keyf, name):
        print("== by %s: intervals events O E_own" % name)
        keys = sorted({keyf(iv) for iv in intervals})
        for k in keys:
            ni = sum(1 for iv in intervals if keyf(iv) == k)
            ev = [e for e in events if (e[1] if name == "date" else e[0]) == k]
            o, eo = O_Eown(ev) if ev else (0, 0.0)
            print("  %s %d %d %d %s" % (k, ni, len(ev), o, fmt(eo)))
    table(lambda iv: iv["date"], "date")
    table(lambda iv: iv["tag"], "tag")
    ev61 = [e for e in events if e[0] == "sw061b"]
    print("dominant tag sw061b: events %d, cue events %d" % (len(ev61), sum(e[2][0] for e in ev61)))

    res = analyse(events)
    b = res["beta"]
    print("== full model (z, a, w), all dates")
    print("  beta_cue %s beta_a %s beta_w %s HR %s" % (fmt(b[0]), fmt(b[1]), fmt(b[2]),
                                                       fmt(math.exp(b[0]))))
    bb = fit(design(events, ("a", "w")), 2)
    print("  base (a, w): beta_a %s beta_w %s" % (fmt(bb[0]), fmt(bb[1])))
    print("held-out gain (nats/event) %s" % fmt(res["gain"]))
    for d, (n, g) in sorted(res["per"].items()):
        print("  date %s events %d gain %s%s" % (d, n, fmt(g), "  (scored)" if n >= 10 else ""))
    se = res["jk_se"]
    lo, hi = math.exp(b[0] - 1.96 * se), math.exp(b[0] + 1.96 * se)
    print("jackknife SE %s, HR 95%% CI [%s, %s]" % (fmt(se), fmt(lo), fmt(hi)))
    print("dominant date %s (%d events): beta_cue without it %s" % (
        res["dom"], res["nev"][res["dom"]], fmt(res["bdom"])))

    # rotations
    rng = random.Random(SEED)
    rot_tags = sorted({r.tag for r in rows}) if a.rot_tags == "all" else sorted(tags)
    if a.rot_tags == "cases":
        rot_tags = sorted({iv["tag"] for iv in intervals})
    case_tags = sorted({iv["tag"] for iv in intervals})
    betas, counts = [], []
    for rr in range(a.rotations):
        offsets = {}
        for t in rot_tags:
            for ci, c in enumerate(tags[t].clusters):
                L = c[1] - c[0]
                if L == 0:
                    continue
                k = rng.randrange(1000000)
                offsets[(t, ci)] = k * L // 1000000
                assert (k * L) % 1000000 == 0
        oe = {t: other_ends_rot(tags[t], offsets) for t in case_tags}
        ev = make_data(intervals, tags, oe, D)
        betas.append(fit(design(ev, ("z", "a", "w")), 3)[0])
        counts.append(sum(e[2][0] for e in ev))
    print("== rotation null (%d rotations, seed %d, draw tags: %s)" % (a.rotations, SEED, a.rot_tags))
    if a.rotations:
        plo = (1 + sum(1 for x in betas if x <= b[0])) / (a.rotations + 1)
        phi = (1 + sum(1 for x in betas if x >= b[0])) / (a.rotations + 1)
        Erot = sum(counts) / len(counts)
        mb = sum(betas) / len(betas)
        print("  mean beta_cue,r %s, p_lower %s, p_upper %s, E_rot %s" % (
            fmt(mb), fmt(plo), fmt(phi), fmt(Erot)))
    else:
        plo = phi = Erot = None
        print("  p unknown (0 rotations)")
    print("O %d, E_own %s, O/E_own %s, O/E_rot %s" % (
        O, fmt(Eown), fmt(O / Eown), fmt(O / Erot) if Erot else "NA"))
    v = verdict(nev, O, Erot, b[0], plo, phi, res["gain"], res["per"], res["bdom"], lo, a.rotations)
    print("VERDICT: %s" % v)

    print("== sensitivity (not used for verdict)")
    ev1 = make_data(intervals, tags, oobs, D, cue_lo=D // 4)
    r1 = analyse(ev1)
    o1, e1 = O_Eown(ev1)
    print("  cue (0.25,2]: beta_cue %s HR %s gain %s O %d E_own %s" % (
        fmt(r1["beta"][0]), fmt(math.exp(r1["beta"][0])), fmt(r1["gain"]), o1, fmt(e1)))
    iv2 = [iv for iv in intervals if iv["tag"] != "sw061b"]
    ev2 = make_data(iv2, tags, oobs, D)
    r2 = analyse(ev2)
    o2, e2 = O_Eown(ev2)
    print("  without sw061b: intervals %d events %d beta_cue %s HR %s gain %s O %d E_own %s" % (
        len(iv2), len(ev2), fmt(r2["beta"][0]), fmt(math.exp(r2["beta"][0])), fmt(r2["gain"]),
        o2, fmt(e2)))
    r3 = analyse(events, ("z", "a"), ("a",))
    print("  (z, a) without w: beta_cue %s HR %s beta_a %s gain vs (a) %s" % (
        fmt(r3["beta"][0]), fmt(math.exp(r3["beta"][0])), fmt(r3["beta"][1]), fmt(r3["gain"])))

    evl = make_data(intervals, tags, oobs, D, local=True)
    rl = analyse(evl)
    ol, el = O_Eown(evl)
    scl = [g for n, g in rl["per"].values() if n >= 10]
    print("  POST HOC same-cluster risk sets: events %d competitor %d cue-contrast %d "
          "O %d E_own %s beta_cue %s HR %s gain %.8f positive %d/%d scored dates" % (
              len(evl), sum(1 for e in evl if sum(c for _, c in e[3]) > 1),
              sum(1 for e in evl if len({k[0] for k, _ in e[3]}) > 1), ol, fmt(el),
              fmt(rl["beta"][0]), fmt(math.exp(rl["beta"][0])), rl["gain"],
              sum(1 for g in scl if g > 0), len(scl)))
    for d, (n, g) in sorted(rl["per"].items()):
        print("    date %s events %d gain %s" % (d, n, fmt(g)))

    print("== interpretation notes")
    for i, n in enumerate(NOTES, 1):
        print("  %d. %s" % (i, n))

    if a.cases:
        zev = {}
        for iv in intervals:
            if iv["event"]:
                t = iv["tstart"]
                oe = oobs[iv["tag"]]
                zev[(iv["tag"], iv["line"])] = 1 if bisect.bisect_right(oe, t) - bisect.bisect_right(oe, t - 2 * D) > 0 else 0
        with open(a.cases, "w", encoding="utf-8") as f:
            f.write("tag\tdate\tline\tE_s\tfollowup_s\tevent\ttarget_line\tcue_at_event\n")
            for iv in intervals:
                f.write("%s\t%s\t%d\t%s\t%s\t%d\t%s\t%s\n" % (
                    iv["tag"], iv["date"], iv["line"], repr(iv["E"] / D), repr(iv["fu"] / D),
                    int(iv["event"]), iv["tline"] if iv["tline"] else "",
                    zev.get((iv["tag"], iv["line"]), "")))


if __name__ == "__main__":
    main()
