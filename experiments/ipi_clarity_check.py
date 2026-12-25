#!/usr/bin/env python3
"""Independent check of experiments/ipi-clarity-plan.md (standard library only).

Usage: python3 -I experiments/ipi_clarity_check.py D [--permutations N] [--workers K]
       python3 -I experiments/ipi_clarity_check.py --test
"""
import bisect
import hashlib
import math
import os
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F

S19A_REL = os.path.join("S19A", "dswp-2014-2016-retagged-maor-2025.csv")
S01_REL = os.path.join("S01", "DominicaCodas.csv")
SEED = 20261221
EDGE = F(9, 100)          # ms
DUP_TOL = F(2, 1000)      # s
JOIN = F(30)
HIST = F(60)
CUE = F(5)
HORIZON = F(60)
BLOCK = F(10)
LAM = 1.0
MISSING = F(65535)        # S19A missing-value code for IPIs (#71): unrated (post hoc fix)


# ---------------------------------------------------------------- CSV
def parse_csv(text):
    """Quote-aware CSV parser (RFC 4180 style). Returns list of records."""
    if text.startswith("\ufeff"):
        text = text[1:]
    recs, field, rec = [], [], []
    i, n, inq = 0, len(text), False
    while i < n:
        c = text[i]
        if inq:
            if c == '"':
                if i + 1 < n and text[i + 1] == '"':
                    field.append('"')
                    i += 1
                else:
                    inq = False
            else:
                field.append(c)
        else:
            if c == '"':
                inq = True
            elif c == ",":
                rec.append("".join(field))
                field = []
            elif c == "\n" or c == "\r":
                if c == "\r" and i + 1 < n and text[i + 1] == "\n":
                    i += 1
                rec.append("".join(field))
                field = []
                recs.append(rec)
                rec = []
            else:
                field.append(c)
        i += 1
    if field or rec:
        rec.append("".join(field))
        recs.append(rec)
    return [r for r in recs if r != [""]]


def table(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        recs = parse_csv(fh.read())
    head = recs[0]
    out = []
    for r in recs[1:]:
        assert len(r) == len(head), (path, len(r), len(head))
        out.append(dict(zip(head, r)))
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_date(s):
    """S01 date dd/mm/yyyy (some rows use '-' as separator) -> (y, m, d)."""
    s = s.strip()
    sep = "/" if "/" in s else "-"
    d, m, y = s.split(sep)
    return (int(y), int(m), int(d))


def fmt_date(t):
    return "%04d-%02d-%02d" % t


# ---------------------------------------------------------------- rows
class Row:
    __slots__ = ("line", "tag", "start", "n", "icis", "ipis", "focal", "whale",
                 "coda", "complete", "end", "reach", "rated", "iprange",
                 "flag", "cluster", "nknown")


def make_row(line, d):
    r = Row()
    r.line = line
    r.tag = d["Tag"]
    r.start = F(d["TsTo"])
    r.n = int(F(d["nClicks"]))
    r.icis = [F(d["ICI%d" % k]) if d["ICI%d" % k].strip() != "" else F(0)
              for k in range(1, 41)]
    ip = []
    for k in (1, 2, 3):
        v = d["IPI%d" % k].strip()
        ip.append(F(v) if v != "" else F(0))
    r.ipis = ip
    fo = d["Focal"].strip()
    r.focal = None if fo == "" else (1 if F(fo) == 1 else (0 if F(fo) == 0 else None))
    r.whale = d.get("Whale", "")
    r.coda = d["codaNUM2018"].strip()
    times = [r.start]
    for v in r.icis:
        if v <= 0:
            break
        times.append(times[-1] + v)
    r.nknown = len(times)
    r.complete = r.n <= 40 and len(times) >= r.n
    if r.complete:
        r.end = times[r.n - 1]
        r.reach = r.end
    else:
        r.end = None
        r.reach = times[-1]
    r.rated = r.n >= 3 and all(v > 0 and v != MISSING for v in ip)
    r.iprange = (max(ip) - min(ip)) if r.rated else None
    r.flag = False
    r.cluster = None
    return r


def is_steady(r, edge):
    return r.rated and r.iprange <= edge


# ---------------------------------------------------------------- data prep
class Data:
    pass


def prepare(rows, tagdate):
    D = Data()
    D.rows = rows
    D.tagdate = tagdate
    bytag = defaultdict(list)
    for r in rows:
        bytag[r.tag].append(r)
    for t in bytag:
        bytag[t].sort(key=lambda r: (r.start, r.line))
    D.bytag = bytag
    D.tags = sorted(bytag)
    # duplicate flags
    groups = defaultdict(list)
    for r in rows:
        groups[(tagdate[r.tag], r.n)].append(r)
    npairs = 0
    for key, g in groups.items():
        for a in g:
            if a.focal != 1:
                continue
            for b in g:
                if b.tag == a.tag:
                    continue
                # only the coda's own n - 1 gaps (zero-filled slots beyond them ignored)
                k = min(a.n - 1, 40)
                if all(abs(x - y) <= DUP_TOL for x, y in zip(a.icis[:k], b.icis[:k])):
                    a.flag = True
                    b.flag = True
                    npairs += 1
    D.dup_pairs_directed = npairs
    # clusters
    D.clusters = {}
    for t in D.tags:
        cl = []
        cur = None
        for r in bytag[t]:
            if cur is None or r.start > cur["reach"] + JOIN:
                cur = {"rows": [], "reach": r.reach, "id": len(cl)}
                cl.append(cur)
            cur["rows"].append(r)
            if r.reach > cur["reach"]:
                cur["reach"] = r.reach
            r.cluster = cur["id"]
        D.clusters[t] = cl
    return D


def build_cases(D):
    """Selection path. Returns (reason counter, list of retained cases, extras)."""
    reasons = Counter()
    cases = []
    cens = Counter()
    for t in D.tags:
        rl = D.bytag[t]
        cl = D.clusters[t]
        flagged = [r for r in rl if r.flag]
        blocks = [r.reach for r in rl if r.focal == 0 and not r.complete]
        for idx, w in enumerate(rl):
            if w.focal == 0:
                continue
            if w.focal is None:
                reasons["focal unknown"] += 1
                continue
            if not w.complete:
                reasons["unknown end"] += 1
                continue
            E = w.end
            nxt = None
            for r2 in rl[idx + 1:]:
                if r2.focal == 1:
                    nxt = r2
                    break
            if w.flag or any(f.start <= E and f.reach >= E - HIST for f in flagged):
                reasons["duplicate flag"] += 1
                continue
            if nxt is not None and nxt.start <= E:
                reasons["own overlap"] += 1
                continue
            if any(L <= E <= L + BLOCK for L in blocks):
                reasons["origin blocked"] += 1
                continue
            cands = [(E + HORIZON, "60 s"), (cl[w.cluster]["reach"], "cluster end")]
            fs = [f.start for f in flagged if f.start > E]
            if fs:
                cands.append((min(fs), "flagged row"))
            bs = [L for L in blocks if L > E]
            if bs:
                cands.append((min(bs), "blocked span"))
            C = min(c[0] for c in cands)
            if C <= E:
                reasons["no follow-up"] += 1
                continue
            reasons["retained"] += 1
            ev = (nxt is not None and not nxt.flag and nxt.cluster == w.cluster
                  and nxt.start <= C)
            if ev:
                fu = nxt.start - E
                why = "event"
            else:
                fu = C - E
                why = [c[1] for c in cands if c[0] == C][0]
            cens[why] += 1
            cases.append({"tag": t, "date": D.tagdate[t], "E": E, "fu": fu,
                          "event": ev, "row": w, "why": why})
    return reasons, cases, cens


class TagFeat:
    """Sorted feature rows for one tag under a given configuration."""

    def __init__(self, D, tag, edge, mask):
        rl = D.bytag[tag]
        wear = [r for r in rl if r.focal == 1]
        oth = [r for r in rl if r.focal == 0 and r.complete and not r.flag]
        oth.sort(key=lambda r: (r.end, r.line))
        self.oth = oth
        self.ends = [r.end for r in oth]
        rated = []
        for r in oth:
            rt = r.rated
            if mask and rt:
                for wr in wear:
                    if wr.start <= r.reach and r.start <= wr.reach:
                        rt = False
                        break
            rated.append(rt)
        self.rated = rated
        self.steady = [rated[k] and oth[k].iprange <= edge for k in range(len(oth))]
        wc = sorted(r.end for r in wear if r.complete and not r.flag)
        self.wends = wc
        self.pos = {id(r): k for k, r in enumerate(oth)}


def covariate_pair(tf, t, cue, future):
    """Index ranges and fixed covariates at time t. Returns (r1, r2, z, a, w)."""
    br = bisect.bisect_right
    e = tf.ends
    if future:
        lo1, hi1 = br(e, t), br(e, t + CUE)
        lo2, hi2 = br(e, t - HIST), br(e, t - cue)
    else:
        lo1, hi1 = br(e, t - cue), br(e, t)
        lo2, hi2 = br(e, t - HIST), br(e, t - cue)
    z = 1.0 if hi1 > lo1 else 0.0
    a = math.log(1 + (hi2 - lo2))
    wn = br(tf.wends, t) - br(tf.wends, t - HIST)
    w = math.log(1 + wn)
    return (lo1, hi1, lo2, hi2, z, a, w)


def sq(steady, rated, p):
    lo1, hi1, lo2, hi2 = p[0], p[1], p[2], p[3]
    s = 0.0
    for k in range(lo1, hi1):
        if steady[k]:
            s = 1.0
            break
    nr = ns = 0
    for k in range(lo2, hi2):
        if rated[k]:
            nr += 1
            if steady[k]:
                ns += 1
    q = ns / nr if nr else 0.0
    return s, q


def build_design(D, cases, edge=EDGE, cue=CUE, mask=False, future=False):
    """Events with risk sets. Each event: dict(tag, date, pairs=[(case_idx, p)], self)."""
    tfs = {t: TagFeat(D, t, edge, mask) for t in D.tags}
    bystr = defaultdict(list)
    for ci, c in enumerate(cases):
        bystr[c["tag"]].append(ci)
    events = []
    for t in sorted(bystr):
        members = bystr[t]
        tf = tfs[t]
        for ci in members:
            c = cases[ci]
            if not c["event"]:
                continue
            e = c["fu"]
            rs = []
            selfk = None
            for cj in members:
                if cases[cj]["fu"] >= e:
                    p = covariate_pair(tf, cases[cj]["E"] + e, cue, future)
                    if cj == ci:
                        selfk = len(rs)
                    rs.append((cj, p))
            events.append({"tag": t, "date": c["date"], "rs": rs, "self": selfk,
                           "ci": ci})
    return tfs, events


def materialise(tfs, events, labels=None):
    """Return list of (self_index, [x vectors]) with x = (s, z, q, a, w)."""
    out = []
    for ev in events:
        tf = tfs[ev["tag"]]
        st = tf.steady if labels is None else labels[ev["tag"]]
        xs = []
        for cj, p in ev["rs"]:
            s, q = sq(st, tf.rated, p)
            xs.append((s, p[4], q, p[5], p[6]))
        out.append((ev["self"], xs))
    return out


# ---------------------------------------------------------------- Cox
def solve(A, b):
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        for r in range(n):
            if r != c:
                f = M[r][c] / pv
                if f:
                    for k in range(c, n + 1):
                        M[r][k] -= f * M[c][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def subset(mat, cols):
    return [(si, [tuple(x[c] for c in cols) for x in xs]) for si, xs in mat]


def objective(mat, beta):
    tot = 0.0
    for si, xs in mat:
        lp = [sum(b * v for b, v in zip(beta, x)) for x in xs]
        m = max(lp)
        tot += lp[si] - (m + math.log(sum(math.exp(l - m) for l in lp)))
    return tot - 0.5 * LAM * sum(b * b for b in beta)


def fit(mat, dim):
    beta = [0.0] * dim
    it = 0
    conv = False
    while it < 100:
        it += 1
        g = [-LAM * b for b in beta]
        H = [[(LAM if i == j else 0.0) for j in range(dim)] for i in range(dim)]  # -Hessian
        for si, xs in mat:
            lp = [sum(b * v for b, v in zip(beta, x)) for x in xs]
            m = max(lp)
            ws = [math.exp(l - m) for l in lp]
            S0 = sum(ws)
            S1 = [0.0] * dim
            S2 = [[0.0] * dim for _ in range(dim)]
            for wv, x in zip(ws, xs):
                for i in range(dim):
                    wx = wv * x[i]
                    S1[i] += wx
                    row = S2[i]
                    for j in range(i, dim):
                        row[j] += wx * x[j]
            xi = xs[si]
            mu = [S1[i] / S0 for i in range(dim)]
            for i in range(dim):
                g[i] += xi[i] - mu[i]
                for j in range(i, dim):
                    v = S2[i][j] / S0 - mu[i] * mu[j]
                    H[i][j] += v
                    if j != i:
                        H[j][i] += v
        step = solve(H, g)
        beta = [b + s for b, s in zip(beta, step)]
        if max(abs(s) for s in step) < 1e-10:
            conv = True
            break
    return beta, it, conv


def logp(mat, beta):
    out = []
    for si, xs in mat:
        lp = [sum(b * v for b, v in zip(beta, x)) for x in xs]
        m = max(lp)
        out.append(lp[si] - (m + math.log(sum(math.exp(l - m) for l in lp))))
    return out


FULL = (0, 1, 2, 3, 4)
BASE = (1, 2, 3, 4)


def heldout(mat, dates):
    ud = sorted(set(dates))
    per = {}
    allg = []
    for d in ud:
        tr = [m for m, dd in zip(mat, dates) if dd != d]
        te = [m for m, dd in zip(mat, dates) if dd == d]
        bf, _, _ = fit(subset(tr, FULL), 5)
        bb, _, _ = fit(subset(tr, BASE), 4)
        lf = logp(subset(te, FULL), bf)
        lb = logp(subset(te, BASE), bb)
        gs = [a - b for a, b in zip(lf, lb)]
        allg.extend(gs)
        per[d] = (len(te), (sum(gs) / len(gs)) if gs else float("nan"))
    gain = sum(allg) / len(allg) if allg else float("nan")
    return gain, per


def jackknife(mat, dates, beta0):
    ud = sorted(set(dates))
    bs = {}
    for d in ud:
        tr = [m for m, dd in zip(mat, dates) if dd != d]
        bs[d] = fit(subset(tr, FULL), 5)[0][0]
    Dn = len(ud)
    mean = sum(bs.values()) / Dn
    se = math.sqrt((Dn - 1) / Dn * sum((b - mean) ** 2 for b in bs.values()))
    return se, bs, Dn


def Phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def expected(mat, which):
    """O and E for indicator which(x)."""
    O = 0
    E = 0.0
    for si, xs in mat:
        if which(xs[si]):
            O += 1
        E += sum(1.0 for x in xs if which(x)) / len(xs)
    return O, E


# ---------------------------------------------------------------- permutation
def perm_labels(D, tfs, nperm):
    """Generate permuted steady label arrays, rotation-major, one generator."""
    rng = random.Random(SEED)
    out = []
    for r in range(nperm):
        labs = {t: list(tfs[t].steady) for t in D.tags}
        for t in D.tags:
            tf = tfs[t]
            for cl in D.clusters[t]:
                rr = [x for x in cl["rows"] if x.focal == 0 and x.complete and x.rated]
                if len(rr) < 2:
                    continue
                lab = [is_steady(x, EDGE) for x in rr]
                rng.shuffle(lab)
                for x, l in zip(rr, lab):
                    k = tf.pos.get(id(x))
                    if k is not None:
                        labs[t][k] = l
        out.append(labs)
    return out


_G = {}


def _perm_worker(labs):
    mat = materialise(_G["tfs"], _G["events"], labs)
    return fit(subset(mat, FULL), 5)[0][0]


# ---------------------------------------------------------------- analysis
def analyse(D, cases, label, edge=EDGE, cue=CUE, mask=False, future=False,
            drop_tags=(), quiet=False):
    cs = [c for c in cases if c["tag"] not in drop_tags]
    tfs, events = build_design(D, cs, edge, cue, mask, future)
    mat = materialise(tfs, events)
    dates = [e["date"] for e in events]
    bf, it, conv = fit(subset(mat, FULL), 5)
    O_s, E_s = expected(mat, lambda x: x[0] == 1.0)
    O_z0, E_z0 = expected(mat, lambda x: x[1] == 1.0 and x[0] == 0.0)
    gain, per = heldout(mat, dates)
    res = {"cases": cs, "tfs": tfs, "events": events, "mat": mat, "dates": dates,
           "beta": bf, "iter": it, "conv": conv, "O_s": O_s, "E_s": E_s,
           "O_z0": O_z0, "E_z0": E_z0, "gain": gain, "per": per}
    return res


def g8(x):
    if x is None:
        return "None"
    if isinstance(x, float):
        return "%.10g" % x
    return str(x)


def main_run(Ddir, nperm, workers):
    here = os.path.dirname(os.path.abspath(__file__))
    shafile = os.path.join(here, "ipi-clarity.sha256")
    want = {}
    with open(shafile) as fh:
        for ln in fh:
            ln = ln.strip()
            if ln:
                h, p = ln.split(None, 1)
                want[p.strip().lstrip("*")] = h
    for rel in (S19A_REL, S01_REL):
        key = rel.replace(os.sep, "/")
        got = sha256(os.path.join(Ddir, rel))
        assert key in want, key
        assert got == want[key], ("hash mismatch", key, got)
        print("sha256 ok %s %s" % (key, got))

    s01 = table(os.path.join(Ddir, S01_REL))
    s01date = {}
    for d in s01:
        s01date[d["codaNUM2018"].strip()] = parse_date(d["Date"])
    raw = table(os.path.join(Ddir, S19A_REL))
    rows = [make_row(i + 2, d) for i, d in enumerate(raw)]  # file line numbers
    cnt = defaultdict(Counter)
    nojoin = 0
    for r in rows:
        if r.coda in s01date:
            cnt[r.tag][s01date[r.coda]] += 1
        else:
            nojoin += 1
    tagdate = {}
    ties = []
    for t in sorted(set(r.tag for r in rows)):
        mc = cnt[t].most_common()
        assert mc, t
        top = [d for d, k in mc if k == mc[0][1]]
        if len(top) > 1:
            ties.append(t)
        tagdate[t] = min(top)
    for t in ("sw115b", "sw133b", "sw134a"):
        assert tagdate[t][0] == 2016, (t, tagdate[t])
    print("\n== Data")
    print("S19A rows %d; S01 rows %d; S19A rows without S01 join %d; tags with date ties %s"
          % (len(rows), len(s01), nojoin, ties))
    D = prepare(rows, tagdate)
    roles = Counter({1: "wearer", 0: "other", None: "unknown"}[r.focal] for r in rows)
    print("rows by role: wearer %d, other %d, focal unknown %d"
          % (roles["wearer"], roles["other"], roles["unknown"]))
    for role, fv in (("wearer", 1), ("other", 0), ("unknown", None)):
        rr = [r for r in rows if r.focal == fv]
        print("  %s: complete %d, unknown end %d (nClicks>40 %d, missing ICIs %d), "
              "rated %d, steady %d, flagged %d"
              % (role, sum(r.complete for r in rr), sum(not r.complete for r in rr),
                 sum(r.n > 40 for r in rr), sum((not r.complete) and r.n <= 40 for r in rr),
                 sum(r.rated for r in rr), sum(is_steady(r, EDGE) for r in rr),
                 sum(r.flag for r in rr)))
    print("flagged rows total %d (directed wearer-anchored matches %d)"
          % (sum(r.flag for r in rows), D.dup_pairs_directed))
    print("clusters %d" % sum(len(D.clusters[t]) for t in D.tags))
    print("blocked spans (other-voice unknown end) %d"
          % sum(1 for r in rows if r.focal == 0 and not r.complete))
    print("\nTag dates:")
    for t in D.tags:
        print("  %s %s" % (t, fmt_date(tagdate[t])))

    reasons, cases, cens = build_cases(D)
    print("\n== Selection (candidate wearer rows)")
    order = ["focal unknown", "unknown end", "duplicate flag", "own overlap",
             "origin blocked", "no follow-up", "retained"]
    tot = 0
    for k in order:
        print("  %-15s %d" % (k, reasons[k]))
        tot += reasons[k]
    ncand = sum(1 for r in rows if r.focal != 0)
    print("  total %d = candidate rows %d -> %s" % (tot, ncand, "OK" if tot == ncand else "MISMATCH"))
    assert tot == ncand
    print("duplicate rule: cases excluded %d, follow-ups censored at a flagged row %d"
          % (reasons["duplicate flag"], cens["flagged row"]))
    print("follow-up outcomes: " + ", ".join("%s %d" % (k, cens[k]) for k in
          ("event", "60 s", "cluster end", "flagged row", "blocked span")))

    R = analyse(D, cases, "main")
    mat, events, dates = R["mat"], R["events"], R["dates"]
    nev = len(events)
    ncs = len(cases)
    ev_z = sum(1 for si, xs in mat if xs[si][1] == 1.0)
    print("\n== Descriptive")
    print("retained cases %d, events %d, censored %d" % (ncs, nev, ncs - nev))
    print("events with z=1 %d; O_s (events with s=1) %d; E_s %.10f"
          % (ev_z, R["O_s"], R["E_s"]))
    print("events with z=1,s=0: O %d; E %.10f" % (R["O_z0"], R["E_z0"]))
    print("risk-set rows (event x member) %d" % sum(len(xs) for _, xs in mat))

    def strat(keyf, keys, title):
        print("\n%s: cases events O_s E_s rated_other steady_other" % title)
        for k in keys:
            cc = [c for c in cases if keyf(c) == k]
            ii = [i for i, e in enumerate(events) if keyf(e) == k]
            Os = sum(1 for i in ii if mat[i][1][mat[i][0]][0] == 1.0)
            Es = sum(sum(x[0] for x in mat[i][1]) / len(mat[i][1]) for i in ii)
            tags = [t for t in D.tags if keyf({"tag": t, "date": tagdate[t]}) == k]
            ro = sum(sum(R["tfs"][t].rated) for t in tags)
            so = sum(sum(R["tfs"][t].steady) for t in tags)
            print("  %-12s %4d %4d %4d %12.8f %5d %5d"
                  % (k if isinstance(k, str) else fmt_date(k), len(cc), len(ii), Os, Es, ro, so))

    strat(lambda c: c["date"], sorted(set(tagdate.values())), "By date")
    strat(lambda c: c["tag"], D.tags, "By tag")
    evt = Counter(e["tag"] for e in events)
    domtag = max(sorted(evt), key=lambda t: evt[t]) if evt else None
    if domtag:
        s1 = sum(1 for i, e in enumerate(events) if e["tag"] == domtag
                 and mat[i][1][mat[i][0]][0] == 1.0)
        print("dominant tag %s: events %d of %d, s=1 events %d of %d"
              % (domtag, evt[domtag], nev, s1, R["O_s"]))
    print("\nSteady share of rated other rows (complete, unflagged) by tag:")
    for t in D.tags:
        tf = R["tfs"][t]
        nr, ns = sum(tf.rated), sum(tf.steady)
        print("  %s %d/%d %s" % (t, ns, nr, ("%.8f" % (ns / nr)) if nr else "-"))
    wh = defaultdict(lambda: [0, 0])
    for t in D.tags:
        tf = R["tfs"][t]
        for r, rt, st in zip(tf.oth, tf.rated, tf.steady):
            if rt:
                wh[(t, r.whale)][0] += 1  # a Whale number is local to its deployment
                wh[(t, r.whale)][1] += st
    print("by local voice (tag, Whale):")
    for k in sorted(wh):
        print("  %s/%s %d/%d %.8f" % (k[0], k[1], wh[k][1], wh[k][0], wh[k][1] / wh[k][0]))

    print("\n== Model (full x = s,z,q,a,w; lambda=1)")
    bf = R["beta"]
    print("beta full: " + ", ".join("%s=%.10f" % (n, b) for n, b in zip("szqaw", bf))
          + "  (iterations %d, converged %s)" % (R["iter"], R["conv"]))
    bb, itb, cb = fit(subset(mat, BASE), 4)
    print("beta base: " + ", ".join("%s=%.10f" % (n, b) for n, b in zip("zqaw", bb))
          + "  (iterations %d, converged %s)" % (itb, cb))
    print("objective full %.10f base %.10f" % (objective(subset(mat, FULL), bf),
                                              objective(subset(mat, BASE), bb)))
    beta = bf[0]
    HR = math.exp(beta)
    print("beta_steady %.10f  HR %.10f" % (beta, HR))
    print("held-out gain %.10f nats/event" % R["gain"])
    scored = []
    for d in sorted(R["per"]):
        n_, g_ = R["per"][d]
        sc = n_ >= 10
        if sc:
            scored.append(g_)
        print("  %s events %3d gain %.10f %s" % (fmt_date(d), n_, g_, "scored" if sc else ""))
    npos = sum(1 for g_ in scored if g_ > 0)
    print("scored dates %d, positive %d" % (len(scored), npos))
    se, bjk, Dn = jackknife(mat, dates, beta)
    lo, hi = beta - 1.96 * se, beta + 1.96 * se
    print("jackknife D=%d SE %.10f; 95%% CI beta [%.10f, %.10f]; HR [%.10f, %.10f]"
          % (Dn, se, lo, hi, math.exp(lo), math.exp(hi)))
    for d in sorted(bjk):
        print("  without %s beta_steady %.10f" % (fmt_date(d), bjk[d]))
    power = Phi(math.log(1.5) / se - 1.645) if se > 0 else float("nan")
    print("approx power for HR 1.5: %.10f" % power)
    evd = Counter(dates)
    domd = max(sorted(evd), key=lambda d: evd[d])
    trd = [m for m, d in zip(mat, dates) if d != domd]
    bdom = fit(subset(trd, FULL), 5)[0]
    print("dominant date %s (%d events) removed: beta_steady %.10f (HR %.10f)"
          % (fmt_date(domd), evd[domd], bdom[0], math.exp(bdom[0])))
    print("O_s %d  E_s %.10f  O_s/E_s %.10f" % (R["O_s"], R["E_s"],
                                               R["O_s"] / R["E_s"] if R["E_s"] else float("nan")))

    print("\n== Shuffle null (%d permutations, seed %d)" % (nperm, SEED))
    pu = pl = None
    if nperm > 0:
        labs = perm_labels(D, R["tfs"], nperm)
        _G["tfs"], _G["events"] = R["tfs"], events
        if workers > 1:
            import multiprocessing as mp
            with mp.get_context("fork").Pool(workers) as pool:
                br = pool.map(_perm_worker, labs, chunksize=4)
        else:
            br = [_perm_worker(l) for l in labs]
        nge = sum(1 for b in br if b >= beta)
        nle = sum(1 for b in br if b <= beta)
        pu = (1 + nge) / (nperm + 1)
        pl = (1 + nle) / (nperm + 1)
        srt = sorted(br)
        print("perm beta: mean %.10f, min %.10f, median %.10f, max %.10f"
              % (sum(br) / len(br), srt[0], srt[len(srt) // 2], srt[-1]))
        print("first 5 perm betas: " + ", ".join("%.10f" % b for b in br[:5]))
        print("#>= %d  #<= %d" % (nge, nle))
    print("p_upper %s  p_lower %s" % (g8(pu), g8(pl)))

    print("\n== Verdict")
    ev_s1 = R["O_s"]
    ev_z1s0 = R["O_z0"]
    if nev < 100 or ev_s1 < 20 or ev_z1s0 < 20:
        verdict = "evidence gap"
    elif (beta > 0 and pu is not None and pu <= 0.05 and R["gain"] > 0
          and len(scored) > 0 and npos >= len(scored) / 2 and bdom[0] > 0):
        verdict = "supported (H_dir)"
    elif (beta <= 0 and math.exp(hi) < 1.5) or (beta < 0 and pl is not None and pl <= 0.05):
        verdict = "refuted (H_dir)"
    else:
        verdict = "inconclusive"
    print("events %d, s=1 events %d, z=1&s=0 events %d -> verdict: %s"
          % (nev, ev_s1, ev_z1s0, verdict))

    print("\n== Sensitivity and placebo (not used for the verdict)")

    def rep(name, Rs, lab="s"):
        b = Rs["beta"]
        print("%-22s events %d  O_%s %d  E_%s %.10f  beta: %s  HR_%s %.10f  gain %.10f"
              % (name, len(Rs["events"]), lab, Rs["O_s"], lab, Rs["E_s"],
                 ", ".join("%.10f" % x for x in b), lab, math.exp(b[0]), Rs["gain"]))

    rep("edge 0.05 ms", analyse(D, cases, "e05", edge=F(5, 100)))
    rep("edge 0.20 ms", analyse(D, cases, "e20", edge=F(20, 100)))
    rep("cue window 2 s", analyse(D, cases, "c2", cue=F(2)))
    rep("masking", analyse(D, cases, "mask", mask=True))
    rep("without sw061b", analyse(D, cases, "no61", drop_tags=("sw061b",)))
    rep("future placebo", analyse(D, cases, "fut", future=True), lab="sf")
    return verdict


# ---------------------------------------------------------------- self-tests
def selftest():
    # window edges
    class Fake:
        pass
    tf = Fake()
    tf.ends = [F(10), F(15), F(16)]
    tf.wends = []
    p = covariate_pair(tf, F(15), CUE, False)
    assert (p[0], p[1]) == (1, 2), p           # end 10 excluded (open left), 15 included, 16 after t
    p = covariate_pair(tf, F(20), CUE, False)
    assert (p[0], p[1]) == (2, 3), p  # 15 excluded at t=20
    # steadiness
    r = Row(); r.rated = True; r.iprange = F("3.09") - F("3.00")
    assert is_steady(r, EDGE)
    r.iprange = F("3.0900001") - F("3.0")
    assert not is_steady(r, EDGE)
    d = {"Tag": "x", "TsTo": "1.0", "nClicks": "3", "Focal": "0.0", "Whale": "",
         "codaNUM2018": "1", "IPI1": "3.1", "IPI2": "0.0", "IPI3": "3.1"}
    for k in range(1, 41):
        d["ICI%d" % k] = "0.1" if k <= 2 else "0.0"
    rr = make_row(2, d)
    assert rr.complete and rr.end == F("1.2") and not rr.rated
    d["IPI2"] = "65535.0"
    assert not make_row(2, d).rated
    # Newton vs grid
    rng = random.Random(1)
    mat = []
    for _ in range(15):
        xs = [(float(rng.random() < 0.5), rng.random()) for _ in range(rng.randint(2, 6))]
        mat.append((rng.randrange(len(xs)), xs))
    b, it, conv = fit(mat, 2)
    best = None
    for i in range(-300, 301):
        for j in range(-300, 301):
            bb = (b[0] + i * 1e-4, b[1] + j * 1e-4)
            o = objective(mat, bb)
            if best is None or o > best[0]:
                best = (o, bb)
    assert conv and abs(best[1][0] - b[0]) < 2e-4 and abs(best[1][1] - b[1]) < 2e-4
    assert objective(mat, b) >= best[0] - 1e-12
    print("self-tests passed")


def main(argv):
    if "--test" in argv:
        selftest()
        return
    args = [a for a in argv if not a.startswith("--")]
    nperm = 499
    workers = max(1, (os.cpu_count() or 1))
    for i, a in enumerate(argv):
        if a == "--permutations":
            nperm = int(argv[i + 1])
            args.remove(argv[i + 1])
        if a == "--workers":
            workers = int(argv[i + 1])
            args.remove(argv[i + 1])
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    main_run(args[0], nperm, workers)


if __name__ == "__main__":
    main(sys.argv[1:])
