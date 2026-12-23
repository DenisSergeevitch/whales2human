"""Does the voice the wearer just answered bring a faster reply?

Implements experiments/voice-reply-plan.md. Needs NumPy.
    python -I experiments/voice_reply.py "$D" [--shuffles 1000] [--details]
    python -I experiments/voice_reply.py --self-test

IPI band edges (post hoc, review of #386) use exact rational arithmetic on the
stored decimal strings by default (--ipi exact). Sensitivities: --ipi tick
(nearest tick of the tag's own IPI grid), --ipi tolerance (binary floats with
the earlier 1e-9 tolerance) and --ipi float or --strict (binary floats, no
tolerance).

A stored ICI of exactly 0 (physically impossible) is treated as a missing gap
by default (post hoc, contributor self-review of #386 after #403): the coda's
end is unknown, like the incomplete 54-click row. --zero-ici gap restores the
earlier rule (0 used as a real gap), as a sensitivity.

Coverage of a non-reply (post hoc, review of #386 after #403): Y = 0 needs another
annotated coda (any role) on the same tag and REC that starts within 30 s after
the horizon end, in (t0 + 3, t0 + 33]; otherwise the outcome is unknown. The
frozen plan accepted any later coda in the REC, however far; --coverage any
restores that rule as a sensitivity.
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
H, LOOK, ACTIVE, ANSWER = 3.0, 30.0, 30.0, 10.0
SAME, DIFF, NEAR_WEARER, DUP = 0.05, 0.10, 0.10, 0.002
EPS, LAM, SEED = 1e-9, 1.0, 20261220
# Post hoc (review of #386): how IPI band edges are compared. "exact" (primary):
# medians of the stored decimal strings as exact fractions. "tick": each stored
# value moved to the nearest tick of its tag's grid (integer ticks per ms), then
# exact. "tolerance": binary floats, edges widened by EPS (the earlier primary).
# "float": binary floats, no tolerance (the earlier --strict).
IPI_MODES = ("exact", "tick", "tolerance", "float")
MODE = "exact"
# Post hoc (self-review of #386): a stored ICI of exactly 0 is missing ("missing",
# primary) or, as in the earlier version, a real zero-length gap ("gap").
ZERO_ICI = "missing"
# Post hoc (review of #386): a non-reply needs a coda starting in (t0 + H, t0 + H + COVER]
# ("near", primary); "any" is the frozen plan's rule (any later coda in the REC).
COVERAGE, COVER = "near", 30.0
QSAME, QDIFF, QNEAR = Fraction(1, 20), Fraction(1, 10), Fraction(1, 10)
GRID_TOL = Fraction(4, 10000)  # a stored value is on a grid if within 0.0004 tick of it
REASONS = ["no focal label", "no recent wearer coda", "cue overlaps wearer coda",
           "wearer already calling", "no answered voice", "no IPI",
           "voice close to wearer", "ambiguous voice", "duplicate in history",
           "duplicate in target", "incomplete coda"]


class Coda:
    def __init__(self, row, tag, rec, focal, start, gaps, ipi, n=None):
        self.row, self.tag, self.rec, self.focal = row, tag, rec, focal
        self.start, self.gaps, self.ipi = start, gaps, ipi
        # Post hoc (review of #386): a row that declares more clicks than it stores
        # gaps for has an unknown end. `end` is then only the end of the stored prefix.
        self.n = len(gaps) + 1 if n is None else n
        self.complete = len(gaps) == self.n - 1
        self.end = start + sum(gaps)
        self.flag = False
        self.whale = ""
        # Exact median IPI of the stored strings (synthetic codas: the decimal written).
        self.q = None if ipi is None else Fraction(repr(ipi))
        self.qtick = self.q  # median after moving each value to its tag's grid
        self.qraw = []     # stored IPI values as Fractions (positive, not 65535)


def checked(root, rel):
    p = Path(root) / rel
    if hashlib.sha256(p.read_bytes()).hexdigest() != SHA[rel]:
        sys.exit(f"checksum mismatch: {rel}")
    return p


def voice(vals):
    v = [x for x in vals if math.isfinite(x) and x > 0 and x != 65535]
    return statistics.median(v) if len(v) >= 3 else None


def qnum(s):
    """Exact value of a stored decimal string, or None (no float rounding)."""
    try:
        x = Fraction(s.strip())
    except (ValueError, ZeroDivisionError):
        return None
    return x if x > 0 and x != 65535 else None


def qvoice(vals):
    v = [x for x in vals if x is not None]
    return statistics.median(v) if len(v) >= 3 else None


def tag_rates(codas):
    """Integer ticks per ms (1-200) on which every stored IPI of a tag lies; None if not unique."""
    vals = defaultdict(list)
    for c in codas:
        vals[c.tag].extend(c.qraw)
    out = {}
    for t, xs in vals.items():
        ok = [r for r in range(1, 201) if all(abs(x * r - round(x * r)) <= GRID_TOL for x in xs)]
        out[t] = ok[0] if len(ok) == 1 else None
    return out


def ipi_of(c):
    return {"exact": c.q, "tick": c.qtick}.get(MODE, c.ipi)


def close(u, v, lim):
    """|u - v| <= lim ms for two IPI values of the current MODE (Fraction lim)."""
    if MODE in ("exact", "tick"):
        return abs(u - v) <= lim
    return abs(u - v) <= float(lim) + (EPS if MODE == "tolerance" else 0.0)


def within(x, y, lim):
    """|IPI(x) - IPI(y)| <= lim ms, in the arithmetic chosen by MODE."""
    return close(ipi_of(x), ipi_of(y), lim)


def num(s):
    try:
        return float(s)
    except ValueError:
        return float("nan")


def stored_gaps(vals, zero=None):
    """Stored ICIs up to the first missing one (NaN/empty; also 0 unless zero == "gap")."""
    zero = ZERO_ICI if zero is None else zero
    gaps = []
    for g in vals:
        if math.isnan(g) or (g == 0 and zero != "gap"):
            break  # stored gaps end here; the coda's end is unknown
        gaps.append(g)
    return gaps


def iso(d):
    d = d.replace("/", "-")
    dd, mm, yy = d.split("-")
    return f"{yy}-{int(mm):02d}-{int(dd):02d}"


def load(root):
    dates = {}
    with checked(root, S01).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    codas, joined = [], defaultdict(Counter)
    with checked(root, S19A).open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = stored_gaps([num(r.get(f"ICI{k}") or "nan") for k in range(1, n)])
            ipi = voice([num(r.get(f"IPI{k}") or "nan") for k in range(1, 41)])
            qraw = [qnum(r.get(f"IPI{k}") or "") for k in range(1, 41)]
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"])
            codas.append(Coda(row, r["Tag"], r["REC"], focal, float(r["TsTo"]), gaps, ipi, n))
            codas[-1].whale = r.get("Whale", "")  # review diagnostic only; never used in a case
            codas[-1].qraw = [x for x in qraw if x is not None]
            codas[-1].q = qvoice(qraw)
            if r["codaNUM2018"] in dates:
                joined[r["Tag"]][dates[r["codaNUM2018"]]] += 1
    tagdate = {t: c.most_common(1)[0][0] for t, c in joined.items()}
    rates = tag_rates(codas)
    for c in codas:
        r = rates.get(c.tag)
        c.qtick = qvoice([Fraction(round(x * r), r) for x in c.qraw]) if r and c.q is not None else None
    return codas, tagdate, rates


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
                    if a.focal != 1 or not a.complete:
                        continue
                    for b in tags[y]:
                        if b.complete and b.n == a.n and all(abs(p - q) <= DUP + EPS for p, q in zip(a.gaps, b.gaps)):
                            a.flag = b.flag = True
    return sum(c.flag for c in codas)


def build(stream):
    """Classify every non-wearer coda of one (tag, REC) stream. Returns list of dicts."""
    stream = sorted(stream, key=lambda c: (c.start, c.row))
    out = []
    for c in stream:
        if c.focal is None:
            out.append(dict(c=c, reason="no focal label"))
            continue
        if c.focal != 0:
            continue
        out.append(case(c, stream))
    return out


def case(c, stream):
    t0 = c.end
    res = dict(c=c, t0=t0)
    # Post hoc (review of #386): an incomplete coda has no known end. It cannot be a
    # cue (no prediction time), and any case whose history it may touch abstains:
    # it started by t0 and its stored prefix ends no earlier than t0 - 30 - 10 s
    # (the activity window plus the answered-voice search).
    if not c.complete or any(not x.complete and x.start <= t0 and x.end >= t0 - LOOK - ANSWER
                             for x in stream):
        return dict(res, reason="incomplete coda")
    done = [x for x in stream if x is not c and x.end <= t0]
    wear = [x for x in done if x.focal == 1]
    if not wear:
        return dict(res, reason="no recent wearer coda")
    w = max(wear, key=lambda x: (x.end, x.row))
    if t0 - w.end > ACTIVE:
        return dict(res, reason="no recent wearer coda")
    if c.start < w.end:
        return dict(res, reason="cue overlaps wearer coda")
    if any(x.focal == 1 and c.start <= x.start <= t0 for x in stream):
        return dict(res, reason="wearer already calling")
    # Post hoc (review of #386): a wearer coda that began before the cue and has not
    # finished by t0 is also "already calling" (start and unfinished status are known at t0).
    if any(x.focal == 1 and x.start < c.start and x.end > t0 for x in stream):
        return dict(res, reason="wearer already calling")
    ans = [x for x in done if x.focal == 0 and x.end <= w.start and w.start - x.end <= ANSWER]
    if not ans:
        return dict(res, reason="no answered voice")
    a = max(ans, key=lambda x: (x.end, x.row))
    if ipi_of(c) is None or ipi_of(a) is None or ipi_of(w) is None:
        return dict(res, reason="no IPI")
    if within(c, w, QNEAR) or within(a, w, QNEAR):
        return dict(res, reason="voice close to wearer")
    d = abs(c.ipi - a.ipi)  # float, for printing only
    if not within(c, a, QSAME) and within(c, a, QDIFF):
        return dict(res, reason="ambiguous voice")
    same = 1 if within(c, a, QSAME) else 0
    lo = min(a.start, t0 - LOOK)
    if any(x.flag and x.start <= t0 and x.end >= lo for x in stream):
        return dict(res, reason="duplicate in history")
    if any(x.flag and t0 < x.start <= t0 + H for x in stream):
        return dict(res, reason="duplicate in target")
    feats = [math.log10(t0 - w.end), math.log10(max(c.start - w.end, 0.001)),
             sum(1 for x in wear if x.end >= t0 - LOOK),
             sum(1 for x in done if x.focal == 0 and x.end >= t0 - LOOK) + 1,
             math.log10(c.n)]
    later = [x for x in stream if x.start > t0]
    if any(x.focal == 1 and x.start <= t0 + H for x in later):
        y = 1
    elif any(x.start > t0 + H and (COVERAGE == "any" or x.start <= t0 + H + COVER) for x in later):
        y = 0
    else:
        y = None
    y_any = y if y is not None or not any(x.start > t0 + H for x in later) else 0  # frozen-plan rule
    first = min(later, key=lambda x: (x.start, x.row)) if later else None
    other_next = int(first is not None and first.focal == 0 and first.start <= t0 + H)
    # Post hoc (review of #386): position of C in the non-wearer run since the wearer's
    # last coda (1 = first non-wearer coda after W), from codas finished by t0.
    pos = 1 + sum(1 for x in done if x.focal == 0 and x.start >= w.end)
    return dict(res, reason=None, same=same, x=feats, y=y, y_any=y_any, a=a, w=w, d=d, other_next=other_next,
                pos=pos, delay=c.start - w.end)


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


def mats(cases, same=None):
    X0 = np.array([c["x"] for c in cases], float)
    s = np.array([c["same"] if same is None else same[id(c)] for c in cases], float)
    return X0, np.column_stack([X0, s]), np.array([c["y"] for c in cases], float)


def lodo(by_date, dates, same=None):
    res = {}
    for d in dates:
        tr = [c for e in dates if e != d for c in by_date[e]]
        te = by_date[d]
        X0, X1, y = mats(tr, same)
        T0, T1, yt = mats(te, same)
        m0, m1 = fit(X0, y), fit(X1, y)
        b0 = float(np.mean((predict(m0, T0) - yt) ** 2))
        b1 = float(np.mean((predict(m1, T1) - yt) ** 2))
        res[d] = dict(n=len(te), b0=b0, b1=b1, gain=b0 - b1, coef=float(m1[2][-1]))
    return res


def mean_gain(res):
    return statistics.mean(r["gain"] for r in res.values())


def mh(by_date, dates):
    num_, den = 0.0, 0.0
    for d in dates:
        s = [c["y"] for c in by_date[d] if c["same"] == 1]
        o = [c["y"] for c in by_date[d] if c["same"] == 0]
        if s and o:
            w = len(s) * len(o) / (len(s) + len(o))
            num_ += w * (sum(s) / len(s) - sum(o) / len(o))
            den += w
    return num_ / den if den else float("nan")


def verdict(by_date, dates, res, p, dom):
    ok = [d for d in dates if sum(c["same"] for c in by_date[d]) >= 5
          and sum(1 - c["same"] for c in by_date[d]) >= 5]
    if len(ok) < 3:
        return "evidence gap"
    g, rd = mean_gain(res), mh(by_date, dates)
    if g <= 0 or not rd > 0:
        return "fails"
    pos = sum(r["gain"] > 0 for r in res.values())
    if (pos * 2 > len(res) and all(r["coef"] > 0 for r in res.values()) and p <= 0.05
            and dom is not None and mean_gain(dom) > 0
            and all(r["coef"] > 0 for r in dom.values())):
        return "supported"
    return "inconclusive"


def shuffle_null(by_date, dates, n, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        same = {}
        for d in dates:
            g = defaultdict(list)
            for c in by_date[d]:
                g[c["c"].tag, c["c"].rec].append(c)
            for cs in g.values():
                lab = [c["same"] for c in cs]
                rng.shuffle(lab)
                for c, v in zip(cs, lab):
                    same[id(c)] = v
        out.append(mean_gain(lodo(by_date, dates, same)))
    return out


def bootstrap_mh(by_date, dates, n, seed):
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [rng.choice(dates) for _ in dates]
        bd = {f"{k}:{d}": by_date[d] for k, d in enumerate(pick)}
        v = mh(bd, list(bd))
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


def analyse(root, nshuf, details, cases_path=None):
    codas, tagdate, rates = load(root)
    print(f"IPI band arithmetic: {MODE}")
    print(f"Non-reply coverage: {COVERAGE}" + (f" (a coda within {COVER:g} s after the horizon)"
                                               if COVERAGE == "near" else " (any later coda in the REC)"))
    print(f"Stored ICI of exactly 0: {ZERO_ICI}; incomplete rows (unknown end) "
          f"{sum(not c.complete for c in codas)}")
    print("IPI grid (integer ticks per ms on which every stored IPI of the tag lies, 1-200):")
    for r in sorted(set(rates.values()), key=str):
        print(f"  {r}: " + " ".join(sorted(t for t in rates if rates[t] == r)))
    print("Tag dates from S01 DominicaCodas.csv Date (via codaNUM2018):")
    for t in sorted(tagdate):
        print(f"  {t} {tagdate[t]}")
    nflag = flag_duplicates(codas, tagdate)
    nflag_w = sum(c.flag and c.focal == 1 for c in codas)
    print(f"Cross-view duplicate flags: {nflag} rows ({nflag_w} wearer rows, "
          f"{nflag - nflag_w} matched rows on the other side)")
    streams = defaultdict(list)
    for c in codas:
        streams[c.tag, c.rec].append(c)
    cases = []
    for k in sorted(streams):
        for e in build(streams[k]):
            e["date"] = tagdate[e["c"].tag]
            cases.append(e)
    if cases_path:
        with open(cases_path, "w") as f:
            for e in cases:
                lab = e["reason"] or ("same" if e["same"] else "different")
                y = "" if e["reason"] else ("unknown" if e["y"] is None else e["y"])
                f.write(f"{e['c'].tag}\t{e['c'].row}\t{e['date']}\t{lab}\t{y}\n")
    for label, sel in (("Development", lambda d: d in DEV), ("Later (spent)", lambda d: d not in DEV)):
        cs = [c for c in cases if sel(c["date"])]
        why = Counter(c["reason"] for c in cs if c["reason"])
        kept = [c for c in cs if not c["reason"]]
        kn = sum(c["y"] is not None for c in kept)
        print(f"\n{label}: {len(cs)} candidate non-wearer codas (incl. unlabelled tags)")
        for r in REASONS:
            print(f"  excluded {r}: {why[r]}")
        print(f"  retained {len(kept)} = {kn} known outcome + {len(kept) - kn} unknown outcome")
        print(f"  reconciled: {sum(why.values())} + {len(kept)} = {sum(why.values()) + len(kept)}")
        print(f"  non-reply coverage: {sum(c['y'] is None and c['y_any'] == 0 for c in kept)} known-0 outcomes "
              f"under the frozen plan's rule are unknown under the 30 s rule")
    dev = [c for c in cases if not c["reason"] and c["date"] in DEV]
    later = [c for c in cases if not c["reason"] and c["date"] not in DEV]
    bd = known(dev)
    dates = [d for d in DEV if bd.get(d)]
    print("\nDevelopment cases with known outcome, by date")
    print("date tags recs n same diff reply_same reply_diff unknown_same unknown_diff")
    for d in DEV:
        cs = bd.get(d, [])
        unk = [c for c in dev if c["date"] == d and c["y"] is None]
        s = [c for c in cs if c["same"]]
        o = [c for c in cs if not c["same"]]
        print(d, len({c["c"].tag for c in cs}), len({(c["c"].tag, c["c"].rec) for c in cs}),
              len(cs), len(s), len(o), sum(c["y"] for c in s), sum(c["y"] for c in o),
              sum(c["same"] for c in unk), sum(1 - c["same"] for c in unk))
    res = lodo(bd, dates)
    print("\nLeave-one-date-out Brier (development)")
    print("date n brier_base brier_cue gain coef_same")
    for d in dates:
        r = res[d]
        print(d, r["n"], f"{r['b0']:.9f} {r['b1']:.9f} {r['gain']:+.9f} {r['coef']:+.9f}")
    g = mean_gain(res)
    rd = mh(bd, dates)
    lo, hi = bootstrap_mh(bd, dates, 2000, SEED)
    print(f"date-mean gain {g:+.9f}; positive on {sum(r['gain'] > 0 for r in res.values())}/{len(res)}; "
          f"coef > 0 in {sum(r['coef'] > 0 for r in res.values())}/{len(res)} folds")
    print(f"MH risk difference same - different {rd:+.9f} (date bootstrap 95% {lo:+.4f} to {hi:+.4f})")
    p = float("nan")
    if nshuf:
        null = shuffle_null(bd, dates, nshuf, SEED)
        p = sum(v >= g for v in null) / nshuf
        print(f"within-REC shuffle: null mean {statistics.mean(null):+.6f}, "
              f"95th pct {sorted(null)[int(0.95 * nshuf) - 1]:+.6f}, p = {p:.4f}")
    dom = max(dates, key=lambda d: len(bd[d]))
    rest = [d for d in dates if d != dom]
    dres = lodo(bd, rest)
    print(f"\nDominant date {dom} ({len(bd[dom])} cases) dropped from training and testing, refit:")
    for d in rest:
        print(" ", d, f"{dres[d]['gain']:+.9f} coef {dres[d]['coef']:+.9f}")
    print(f"  date-mean gain {mean_gain(dres):+.9f}")
    # Uniform imputations are sensitivities, not bounds: a same-minus-different
    # contrast is extreme when unknown same and different cases get opposite values.
    for b in (1, 0):
        bb = known(dev, b)
        rb = lodo(bb, [d for d in DEV if bb.get(d)])
        print(f"Imputation sensitivity, all unknown outcomes coded {b}: n={sum(len(v) for v in bb.values())}, "
              f"date-mean gain {mean_gain(rb):+.9f}, MH RD {mh(bb, list(bb)):+.9f}")
    unk = [c for c in dev if c["y"] is None]
    gs, rs = [], []
    for bits in range(2 ** len(unk)):
        fill = {id(c): (bits >> k) & 1 for k, c in enumerate(unk)}
        bb = defaultdict(list)
        for c in dev:
            bb[c["date"]].append(c if c["y"] is not None else dict(c, y=fill[id(c)]))
        rs.append(mh(bb, list(bb)))
        gs.append(mean_gain(lodo(bb, [d for d in DEV if bb.get(d)])))
    print(f"All {len(rs)} completions of the {len(unk)} unknown outcomes (exact range over completions): "
          f"MH RD {min(rs):+.9f} to {max(rs):+.9f}; refitted date-mean gain {min(gs):+.9f} to {max(gs):+.9f}")
    print("\nDescriptive (not scored): the first later annotated coda is a non-wearer start within 3 s")
    for lab, sv in (("same", 1), ("different", 0)):
        cs = [c for d in dates for c in bd[d] if c["same"] == sv]
        by = ", ".join(f"{d} {sum(c['other_next'] for c in bd[d] if c['same'] == sv)}/"
                       f"{sum(1 for c in bd[d] if c['same'] == sv)}" for d in dates)
        print(f"  {lab}: {sum(c['other_next'] for c in cs)}/{len(cs)} ({by})")
    effective_size(bd, dates)
    voice_diagnostics(codas, bd, dates)
    run_position(bd, dates)
    v = verdict(bd, dates, res, p if nshuf else 0.0, dres)
    print(f"\nVERDICT (development): {v}" + ("" if nshuf else " [shuffle skipped: p treated as 0]"))
    # Secondary: train on all development cases, test each spent date once.
    lk = known(later)
    if lk:
        X0, X1, y = mats([c for d in dates for c in bd[d]])
        m0, m1 = fit(X0, y), fit(X1, y)
        print(f"\nSecondary (spent dates), model trained on all development cases, coef {m1[2][-1]:+.6f}")
        print("date n same diff reply_same reply_diff gain")
        gl = []
        for d in sorted(lk):
            cs = lk[d]
            T0, T1, yt = mats(cs)
            gain = float(np.mean((predict(m0, T0) - yt) ** 2) - np.mean((predict(m1, T1) - yt) ** 2))
            gl.append(gain)
            s = [c for c in cs if c["same"]]
            o = [c for c in cs if not c["same"]]
            print(d, len(cs), len(s), len(o), sum(c["y"] for c in s), sum(c["y"] for c in o), f"{gain:+.9f}")
        print(f"  date-mean gain {statistics.mean(gl):+.9f}; MH RD {mh(lk, list(lk)):+.9f}")
    if details:
        print("\ntag row date same y dIPI ipi_cue ipi_answered ipi_wearer")
        for c in dev + later:
            print(c["c"].tag, c["c"].row, c["date"], c["same"], c["y"], f"{c['d']:.4f}",
                  f"{c['c'].ipi:.4f} {c['a'].ipi:.4f} {c['w'].ipi:.4f}")


def contrast(cs):
    s = [c for c in cs if c["same"]]
    o = [c for c in cs if not c["same"]]
    return f"{sum(c['y'] for c in s)}/{len(s)} vs {sum(c['y'] for c in o)}/{len(o)}"


def effective_size(bd, dates):
    """Post hoc (review of #386): how many independent-ish units carry the contrast."""
    cs = [c for d in dates for c in bd[d]]
    anchors = defaultdict(list)
    for c in cs:
        anchors[c["a"].tag, c["a"].row].append(c)
    multi = [v for v in anchors.values() if len(v) > 1]
    print("\nPost hoc effective sample size (descriptive, not in the frozen plan)")
    print(f"  {len(cs)} known cases share {len(anchors)} answered-coda anchors; "
          f"{len(multi)} anchors carry 2-{max(map(len, multi)) if multi else 1} cases "
          f"({sum(map(len, multi))} cases)")
    recs = Counter((c["c"].tag, c["c"].rec, c["date"]) for c in cs)
    (t, r, d), n = recs.most_common(1)[0]
    print(f"  {len(recs)} tag-REC streams; largest {t} {r} ({d}) with {n} of {len(bd[d])} cases on its date")
    first = defaultdict(list)
    for v in anchors.values():
        c = min(v, key=lambda c: (c["t0"], c["c"].row))
        first[c["date"]].append(c)
    fd = [d for d in dates if first.get(d)]
    print(f"  first cue per anchor: {sum(len(v) for v in first.values())} cases, "
          f"{contrast([c for d in fd for c in first[d]])}, MH RD {mh(first, fd):+.9f}")
    rng = random.Random(SEED)
    byrec = {d: defaultdict(list) for d in dates}
    for d in dates:
        for c in bd[d]:
            byrec[d][c["c"].tag, c["c"].rec].append(c)
    vals = []
    for _ in range(2000):
        nb = {}
        for d in dates:
            ks = list(byrec[d])
            nb[d] = [c for _k in ks for c in byrec[d][rng.choice(ks)]]
        v = mh(nb, dates)
        if not math.isnan(v):
            vals.append(v)
    vals.sort()
    print(f"  REC-within-date bootstrap of MH RD (2000, seed {SEED}): "
          f"{vals[int(0.025 * len(vals))]:+.4f} to {vals[int(0.975 * len(vals)) - 1]:+.4f}")


def voice_diagnostics(codas, bd, dates):
    """Post hoc (review of #386): what does 'IPI within 0.05 ms' measure?"""
    print("\nPost hoc voice diagnostics (descriptive, not in the frozen plan)")
    wmed = {}
    for t in {c.tag for c in codas}:
        v = [ipi_of(c) for c in codas if c.tag == t and c.focal == 1 and ipi_of(c) is not None]
        if v:
            wmed[t] = statistics.median(v)
    nw = [c for c in codas if c.focal == 0 and ipi_of(c) is not None and c.tag in wmed]
    near = [c for c in nw if close(ipi_of(c), wmed[c.tag], QNEAR)]
    print(f"  non-wearer codas within 0.10 ms of their tag wearer's median IPI: "
          f"{len(near)}/{len(nw)} ({100 * len(near) / len(nw):.1f}%)")
    per = []
    for t in sorted(wmed):
        a = [c for c in nw if c.tag == t]
        if len(a) >= 20:
            per.append((sum(close(ipi_of(c), wmed[t], QNEAR) for c in a) / len(a), t, len(a)))
    print("  highest tags: " + ", ".join(f"{t} {100 * f:.0f}% of {n}" for f, t, n in sorted(per)[::-1][:4]))
    streams = defaultdict(list)
    for c in codas:
        streams[c.tag, c.rec].append(c)
    pairs = {0: [0, 0], 1: [0, 0]}
    for st in streams.values():
        st = sorted(st, key=lambda c: (c.start, c.row))
        for x, y in zip(st, st[1:]):
            if (x.focal == y.focal and x.focal in (0, 1) and ipi_of(x) is not None
                    and ipi_of(y) is not None and x.complete and y.start - x.end < H):
                pairs[x.focal][0] += within(x, y, QSAME)
                pairs[x.focal][1] += 1
    for f, lab in ((0, "non-wearer"), (1, "wearer")):
        k, n = pairs[f]
        print(f"  consecutive {lab} codas < 3 s apart with IPI within 0.05 ms: {k}/{n} ({100 * k / n:.0f}%)")
    for lab, sv in (("same", 1), ("different", 0)):
        cs = [c for d in dates for c in bd[d] if c["same"] == sv]
        k = sum(c["c"].whale == c["a"].whale for c in cs)
        print(f"  annotators' Whale label of cue equals answered coda's ({lab}, diagnostic only): {k}/{len(cs)}")


def run_position(bd, dates):
    """Post hoc (review of #386): is the contrast a turn-structure effect?"""
    print("\nPost hoc run position (descriptive, not in the frozen plan)")
    cs = [c for d in dates for c in bd[d]]
    for lab, sv in (("same", 1), ("different", 0)):
        g = [c for c in cs if c["same"] == sv]
        print(f"  {lab}: second or later in the non-wearer run {sum(c['pos'] > 1 for c in g)}/{len(g)}; "
              f"median delay after the wearer's last coda {statistics.median(c['delay'] for c in g):.2f} s")
    for lab, sel in (("first in run", lambda c: c["pos"] == 1), ("later in run", lambda c: c["pos"] > 1)):
        sub = {d: [c for c in bd[d] if sel(c)] for d in dates}
        print(f"  {lab}: {contrast([c for d in dates for c in sub[d]])}, MH RD {mh(sub, dates):+.9f}")
    ext = {d: [dict(c, x=c["x"] + [float(c["pos"] > 1)]) for c in bd[d]] for d in dates}
    r = lodo(ext, dates)
    print(f"  baseline + 'later in run' term, then matched-IPI cue: date-mean gain {mean_gain(r):+.9f}; "
          f"coef > 0 in {sum(v['coef'] > 0 for v in r.values())}/{len(r)} folds")


# ---------------------------------------------------------------- self-tests

def _mk(row, focal, start, n=5, gap=0.2, ipi=3.0, tag="t", rec="r"):
    return Coda(row, tag, rec, focal, start, [gap] * (n - 1), ipi)


def _q(c, s_):
    """Give a synthetic coda the exact stored IPI string s_."""
    c.q = c.qtick = Fraction(s_)
    return c


def self_test():
    # 1. Selection path: a basic eligible case.
    A = _mk(1, 0, 0.0, ipi=3.5)
    W = _mk(2, 1, 1.5, ipi=3.0)
    C = _mk(3, 0, 3.0, ipi=3.52)
    R = _mk(4, 1, C.end + 1.0, ipi=3.0)
    Z = _mk(5, 0, C.end + 10.0, ipi=4.0)
    e = case(C, [A, W, C, R, Z])
    assert e["reason"] is None and e["same"] == 1 and e["y"] == 1, e
    # 2. Later marks cannot change features or eligibility.
    later = [_mk(10 + k, k % 2, C.end + H + 0.5 + 0.4 * k, ipi=9.0) for k in range(8)]
    for x in later:
        x.flag = True  # even flagged later rows outside the target window
    e2 = case(C, [A, W, C, Z] + [x for x in later if x.start > C.end + H])
    assert e2["x"] == e["x"] and e2["same"] == e["same"]
    # 3. A coda that starts after t0 never enters features.
    late = _mk(20, 0, C.end + 0.001, ipi=3.5)
    e3 = case(C, [A, W, C, R, Z, late])
    assert e3["x"] == e["x"], "post-t0 coda entered a feature"
    # 4. Flagged history row blocks the case regardless of where it sits.
    A.flag = True
    assert case(C, [A, W, C, R, Z])["reason"] == "duplicate in history"
    A.flag = False
    W2 = _mk(2, 1, 1.5, ipi=3.0)
    W2.flag = True
    assert case(C, [A, W2, C, R, Z])["reason"] == "duplicate in history"
    R2 = _mk(4, 1, C.end + 1.0, ipi=3.0)
    R2.flag = True
    assert case(C, [A, W, C, R2, Z])["reason"] == "duplicate in target"
    # 5. Wearer already calling during the cue -> abstain.
    Wd = _mk(6, 1, C.start + 0.1, ipi=3.0)
    assert case(C, [A, W, C, Wd, Z])["reason"] == "wearer already calling"
    # 5b. Wearer coda begun before the cue and still running at t0 -> abstain (review P1).
    Cs = _mk(3, 0, 3.0, n=5, gap=0.2, ipi=3.52)          # cue [3.0, 3.8]
    Wp = Coda(7, "t", "r", 1, 2.9, [0.5] * 4, 3.0)        # wearer [2.9, 4.9]
    assert case(Cs, [A, W, Wp, Cs, R, Z])["reason"] == "wearer already calling"
    # 6. Unknown coverage is not coded as a non-reply.
    assert case(C, [A, W, C])["y"] is None
    assert case(C, [A, W, C, Z])["y"] == 0
    # 6b. Post hoc (review of #386): a non-reply needs a coda within 30 s after the horizon.
    global COVERAGE
    edge = _mk(8, 0, C.end + H + COVER, ipi=4.0)
    far0 = _mk(8, 0, C.end + H + COVER + 0.01, ipi=4.0)
    assert case(C, [A, W, C, edge])["y"] == 0              # 30 s exactly: covered
    assert case(C, [A, W, C, far0])["y"] is None           # beyond 30 s: unknown
    assert case(C, [A, W, C, R, far0])["y"] == 1           # a reply needs no coverage check
    COVERAGE = "any"
    try:
        assert case(C, [A, W, C, far0])["y"] == 0          # the frozen plan's rule
    finally:
        COVERAGE = "near"
    # 7. Ambiguous and wearer-close voices abstain.
    assert case(_mk(3, 0, 3.0, ipi=3.58), [A, W])["reason"] == "ambiguous voice"
    assert case(_mk(3, 0, 3.0, ipi=3.05), [A, W])["reason"] == "voice close to wearer"
    # 8. Duplicate flagging marks both sides.
    a = _mk(1, 1, 0.0, tag="x")
    b = _mk(1, 0, 50.0, gap=0.2015, tag="y")
    c = _mk(2, 0, 60.0, gap=0.205, tag="y")
    flag_duplicates([a, b, c], {"x": "d", "y": "d"})
    assert a.flag and b.flag and not c.flag
    # 9. Verdict direction: synthetic forward is supported, reverse is not.
    for sign, want in ((+1, "supported"), (-1, "fails")):
        rng = random.Random(1)
        bd = {}
        for d in range(5):
            cs = []
            for _ in range(200):
                s = rng.random() < 0.5
                x = [rng.gauss(0, 1) for _ in range(5)]
                pr = 1 / (1 + math.exp(-(0.3 * x[0] + sign * 1.5 * (1 if s else -1))))
                cs.append(dict(x=x, same=int(s), y=int(rng.random() < pr),
                               c=_mk(0, 0, 0, rec=str(rng.randrange(10)))))
            bd[d] = cs
        ds = list(bd)
        res = lodo(bd, ds)
        null = shuffle_null(bd, ds, 20, 2)
        p = sum(v >= mean_gain(res) for v in null) / 20
        dom = lodo(bd, ds[1:])
        got = verdict(bd, ds, res, p, dom)
        assert got == want, (sign, got)
    # 10. Incomplete gap vector (declares more clicks than stored gaps): its end is unknown.
    Wi = Coda(2, "t", "r", 1, 1.5, [0.2] * 4, 3.0, n=12)
    assert not Wi.complete
    assert case(C, [A, Wi, C, R, Z])["reason"] == "incomplete coda"
    Ci = Coda(3, "t", "r", 0, 3.0, [0.2] * 4, 3.52, n=9)
    assert case(Ci, [A, W, Ci, R, Z])["reason"] == "incomplete coda"
    far = Coda(0, "t", "r", 1, C.end - LOOK - ANSWER - 5.0, [0.2] * 4, 3.0, n=12)
    assert case(C, [far, A, W, C, R, Z])["reason"] is None  # too old to touch history
    late_i = Coda(9, "t", "r", 1, C.end + 1.0, [0.2] * 4, 3.0, n=12)
    assert case(C, [A, W, C, late_i, Z])["y"] == 1  # an incomplete reply still has a start
    # 10b. Post hoc (self-review of #386): a stored ICI of exactly 0 is a missing gap.
    assert stored_gaps([0.2, 0.0, 0.3], "missing") == [0.2]
    assert stored_gaps([0.2, 0.0, 0.3], "gap") == [0.2, 0.0, 0.3]
    assert stored_gaps([0.2, 1e-7, float("nan"), 0.3], "missing") == [0.2, 1e-7]
    Cz = Coda(3, "t", "r", 0, 3.0, stored_gaps([0.2, 0.0, 0.2, 0.2], "missing"), 3.52, n=5)
    assert not Cz.complete and case(Cz, [A, W, Cz, R, Z])["reason"] == "incomplete coda"
    Wz = Coda(2, "t", "r", 1, 1.5, stored_gaps([0.2, 0.2, 0.2, 0.0], "missing"), 3.0, n=5)
    assert case(C, [A, Wz, C, R, Z])["reason"] == "incomplete coda"
    Wg = Coda(2, "t", "r", 1, 1.5, stored_gaps([0.2, 0.2, 0.2, 0.0], "gap"), 3.0, n=5)
    assert Wg.complete and case(C, [A, Wg, C, R, Z])["reason"] is None  # earlier rule
    # 11. Post hoc (review of #386): exact band edges on stored decimal strings.
    global MODE
    saved = MODE
    try:
        def sc(cue, ans, wearer="2.0", mode="exact"):
            global MODE
            MODE = mode
            mk = lambda row, focal, start, s_: _q(_mk(row, focal, start, ipi=float(s_)), s_)
            A_, W_, C_ = mk(1, 0, 0.0, ans), mk(2, 1, 1.5, wearer), mk(3, 0, 3.0, cue)
            return case(C_, [A_, W_, C_, _mk(4, 1, C_.end + 1.0, ipi=2.0), _mk(5, 0, C_.end + 10, ipi=9.0)])
        # Stored medians exactly 0.05 ms apart (S19A rows 1405 and 1410): inside the band.
        assert Fraction("3.4666667") - Fraction("3.4166667") == Fraction(1, 20)
        assert sc("3.4666667", "3.4166667")["same"] == 1
        assert abs(3.4666667 - 3.4166667) > 0.05  # binary floats put the pair outside
        assert sc("3.4666667", "3.4166667", mode="float")["reason"] == "ambiguous voice"
        assert sc("3.4666667", "3.4166667", mode="tolerance")["same"] == 1
        assert sc("3.4666668", "3.4166667")["reason"] == "ambiguous voice"  # just outside
        assert sc("3.5", "3.4")["reason"] == "ambiguous voice"              # 0.10 exactly: not distant
        assert sc("3.5000001", "3.4")["same"] == 0                          # beyond 0.10: distant
        assert sc("3.1", "3.5", wearer="3.0")["reason"] == "voice close to wearer"  # 0.10 to wearer
        # Exact medians of strings, including an even count.
        assert qvoice([Fraction("3.1"), Fraction("3.2"), Fraction("3.3"), Fraction("3.5")]) == Fraction("3.25")
        assert qnum("65535") is None and qnum("nan") is None and qnum("") is None
        # Tick grid: a 1/120 ms grid stored with 7 decimals maps back to whole ticks.
        t = Coda(1, "g", "r", 0, 0.0, [0.2], None)
        t.qraw = [Fraction("3.1083333"), Fraction("3.158333"), Fraction("2.95")]
        u = Coda(2, "h", "r", 0, 0.0, [0.2], None)
        u.qraw = [Fraction("3.104"), Fraction("3.16"), Fraction("2.952")]
        assert tag_rates([t, u]) == {"g": 120, "h": 125}
    finally:
        MODE = saved
    print("self-test passed: selection path, look-ahead, duplicates, coverage, verdict direction, "
          "non-reply coverage, incomplete codas, zero ICIs, exact IPI band edges, tick grids")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--cases", help="write every candidate's disposition to this TSV")
    ap.add_argument("--ipi", choices=IPI_MODES, default="exact",
                    help="IPI band arithmetic (default exact; the others are sensitivities)")
    ap.add_argument("--strict", action="store_true",
                    help="sensitivity: binary floats with tolerance 0 everywhere (= --ipi float)")
    ap.add_argument("--zero-ici", choices=("missing", "gap"), default="missing",
                    help="a stored ICI of exactly 0: missing gap, unknown end (default; post hoc) "
                         "or a real gap (the earlier rule; sensitivity)")
    ap.add_argument("--coverage", choices=("near", "any"), default="near",
                    help="Y = 0 needs a coda within 30 s after the horizon (default; post hoc) "
                         "or any later coda in the REC (the frozen plan's rule; sensitivity)")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    global EPS, MODE, ZERO_ICI, COVERAGE
    MODE, ZERO_ICI, COVERAGE = a.ipi, a.zero_ici, a.coverage
    if COVERAGE != "near":
        print("SENSITIVITY: any later coda in the REC counts as coverage for Y = 0 (frozen plan's rule)")
    if ZERO_ICI != "missing":
        print("SENSITIVITY: stored ICI of 0 used as a real gap (earlier rule)")
    if a.strict:
        EPS, MODE = 0.0, "float"
        print("SENSITIVITY: tolerance 0 on all threshold comparisons")
    elif MODE != "exact":
        print(f"SENSITIVITY: IPI band arithmetic {MODE}")
    analyse(a.root, a.shuffles, a.details, a.cases)


if __name__ == "__main__":
    main()
