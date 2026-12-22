"""Does a coda from a larger whale bring a faster reply from the tag wearer?

Implements experiments/size-reply-plan.md. Needs NumPy.
    python -I experiments/size_reply.py "$D" [--shuffles 1000] [--details]
    python -I experiments/size_reply.py --self-test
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
H, LOOK, ACTIVE, NWEAR = 3.0, 30.0, 30.0, 5
NEAR_WEARER, DUP = 0.10, 0.002
# Post hoc (review fix 1): S19A stores at most 40 ICIs. A coda whose gap vector is
# incomplete has an unknown end. Abstain if it is the cue or if it started within
# LOOK + REACH s before t0, so its end could fall in the history window or after t0.
# REACH = 10 s exceeds every coda Duration in S19A (max 3.45 s).
NICI, REACH = 40, 10.0
# Post hoc (review fix 3): the IPI band is compared in exact arithmetic. Stored IPI
# strings are rounded (5-7 decimals) values on a 1/120 ms grid, or 1/125 ms on the
# three tags below. Each is read as a Fraction and snapped to its tag's grid (all
# lie within 3.4e-6 ms of it); medians stay exact Fractions. "decimal" uses the
# Fraction of the stored string without snapping, "float" the first-scored floats
# with tolerance EPS (sensitivities).
GRID125 = {"sw115b", "sw133b", "sw134a"}
NEAR_EXACT = Fraction(1, 10)
IPI_MODE = "grid"
END_RULE = "gaps"  # "columns" (sensitivity): only codas with more than 40 gaps
# Post hoc (review fix 4): coverage of the horizon. The table is a partial annotation,
# so a coda after t0 + H shows coverage only nearby. Y = 0 now needs an annotated coda
# (any role, same tag and REC) starting in (t0 + H, t0 + H + COVER]. COVER = 30 s is the
# pre-set ACTIVE/LOOK window, not tuned on outcomes. COVER = None is the frozen rule
# (any later coda, however late), kept as a sensitivity (--coverage any).
COVER = 30.0
FLAGGED_IPI = False  # post hoc fix 5; True: flagged wearer codas may enter the IPI (--wearer-ipi all)
EPS, LAM, SEED = 1e-9, 1.0, 20261220
REASONS = ["no focal label", "end unknown", "no recent wearer coda", "cue overlaps wearer coda",
           "wearer already calling", "no IPI",
           "voice close to wearer", "duplicate in history",
           "duplicate in target", "wearer IPI only flagged"]


class Coda:
    def __init__(self, row, tag, rec, focal, start, gaps, ipi, complete=True):
        self.row, self.tag, self.rec, self.focal = row, tag, rec, focal
        self.start, self.gaps, self.ipi = start, gaps, ipi
        # For an incomplete gap vector `end` is only the end of the recoverable
        # prefix (a lower bound) and `complete` is False: the true end is unknown.
        self.end = start + sum(gaps)
        self.complete = complete
        self.n = len(gaps) + 1
        self.flag = False


def checked(root, rel):
    p = Path(root) / rel
    if hashlib.sha256(p.read_bytes()).hexdigest() != SHA[rel]:
        sys.exit(f"checksum mismatch: {rel}")
    return p


def voice(vals):
    v = [x for x in vals if x is not None and x > 0 and x != 65535]
    return statistics.median(v) if len(v) >= 3 else None


def ipi_value(s, tag):
    """One stored IPI string -> exact value (grid / decimal) or float; None if not a number."""
    s = (s or "").strip()
    try:
        v = Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None
    if IPI_MODE == "float":
        return float(s)
    if IPI_MODE == "decimal" or v <= 0 or v == 65535:
        return v
    g = 125 if tag in GRID125 else 120
    k = round(v * g)
    if abs(v - Fraction(k, g)) > Fraction(1, 100000):
        sys.exit(f"IPI {s} on {tag} is not on the 1/{g} ms grid")
    return Fraction(k, g)


def close_to_wearer(d):
    if IPI_MODE == "float":
        return abs(d) <= NEAR_WEARER + EPS
    return abs(d) <= NEAR_EXACT


def num(s):
    try:
        return float(s)
    except ValueError:
        return float("nan")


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
            gaps = [num(r.get(f"ICI{k}") or "0") for k in range(1, n)]
            gaps = [0.0 if math.isnan(g) else g for g in gaps]
            # complete only if every one of the n - 1 gaps is stored and positive
            complete = n - 1 <= NICI and (END_RULE == "columns" or all(g > 0 for g in gaps))
            ipi = voice([ipi_value(r.get(f"IPI{k}"), r["Tag"]) for k in range(1, 41)])
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"])
            codas.append(Coda(row, r["Tag"], r["REC"], focal, float(r["TsTo"]), gaps, ipi,
                              complete))
            if r["codaNUM2018"] in dates:
                joined[r["Tag"]][dates[r["codaNUM2018"]]] += 1
    tagdate = {t: c.most_common(1)[0][0] for t, c in joined.items()}
    return codas, tagdate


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
                        if b.n == a.n and all(abs(p - q) <= DUP + EPS for p, q in zip(a.gaps, b.gaps)):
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
    if not c.complete:
        return dict(res, reason="end unknown")
    if any(x is not c and not x.complete and t0 - LOOK - REACH <= x.start <= t0 for x in stream):
        return dict(res, reason="end unknown")
    done = [x for x in stream if x is not c and x.end <= t0]
    wear = [x for x in done if x.focal == 1]
    if not wear:
        return dict(res, reason="no recent wearer coda")
    w = max(wear, key=lambda x: (x.end, x.row))
    if t0 - w.end > ACTIVE:
        return dict(res, reason="no recent wearer coda")
    if c.start < w.end:
        return dict(res, reason="cue overlaps wearer coda")
    # Post hoc (review fix 2): also a wearer coda that started before the cue and is
    # still running at the cue start (it may run past t0); its start is known at t0.
    if any(x.focal == 1 and x is not c and x.start <= t0
           and (x.start >= c.start or x.end > c.start) for x in stream):
        return dict(res, reason="wearer already calling")
    # Post hoc (review fix 5): a duplicate-flagged wearer coda has a disputed credit and
    # never contributes to the wearer IPI, however old (the history block covers only
    # LOOK s). FLAGGED_IPI = True restores the first-scored rule (sensitivity).
    wsort = [x for x in sorted(wear, key=lambda x: (x.end, x.row)) if x.ipi is not None]
    old_wv = wsort[-NWEAR:]
    wv = old_wv if FLAGGED_IPI else [x for x in wsort if not x.flag][-NWEAR:]
    res["flag_in_ipi"] = any(x.flag for x in old_wv)
    if c.ipi is None or not wsort:
        return dict(res, reason="no IPI")
    # If every IPI contributor is flagged, the size label is undefined; the frozen
    # duplicate blocks still take precedence so their counts keep their meaning.
    if wv:
        wipi = statistics.median(x.ipi for x in wv)
        d = c.ipi - wipi
        if close_to_wearer(d):
            return dict(res, reason="voice close to wearer")
        big = 1 if d > 0 else 0
    if any(x.flag and x.start <= t0 and x.end >= t0 - LOOK for x in stream):
        return dict(res, reason="duplicate in history")
    if any(x.flag and t0 < x.start <= t0 + H for x in stream):
        return dict(res, reason="duplicate in target")
    if not wv:
        return dict(res, reason="wearer IPI only flagged")
    feats = [math.log10(t0 - w.end), math.log10(max(c.start - w.end, 0.001)),
             sum(1 for x in wear if x.end >= t0 - LOOK),
             sum(1 for x in done if x.focal == 0 and x.end >= t0 - LOOK) + 1,
             math.log10(c.n), float(wipi)]
    later = [x for x in stream if x.start > t0]
    if any(x.focal == 1 and x.start <= t0 + H for x in later):
        y = 1
    elif any(t0 + H < x.start and (COVER is None or x.start <= t0 + H + COVER + EPS)
             for x in later):
        y = 0
    else:
        y = None
    nxt = [x.start for x in later if x.start > t0 + H]
    next_gap = min(nxt) - t0 - H if nxt else None
    y_any = 1 if y == 1 else (0 if any(x.start > t0 + H for x in later) else None)
    first = min(later, key=lambda x: (x.start, x.row)) if later else None
    other_next = int(first is not None and first.focal == 0 and first.start <= t0 + H)
    # post hoc (review): position of the cue in the non-wearer run since the wearer's last coda
    pos = 1 + sum(1 for x in done if x.focal == 0 and x.start >= w.end)
    old_d = c.ipi - statistics.median(x.ipi for x in old_wv) if old_wv else None
    old_lab = None if old_d is None or close_to_wearer(old_d) else int(old_d > 0)
    return dict(res, reason=None, big=big, x=feats, y=y, w=w, wipi=wipi, d=d,
                old_lab=old_lab,
                other_next=other_next, pos=pos, y_any=y_any, next_gap=next_gap)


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
    s = np.array([c["big"] if lab is None else lab[id(c)] for c in cases], float)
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
    """Mantel-Haenszel risk difference larger - smaller over an iterable of case lists."""
    num_, den = 0.0, 0.0
    for cs in groups:
        s = [c["y"] for c in cs if c["big"] == 1]
        o = [c["y"] for c in cs if c["big"] == 0]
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
    ok = [d for d in dates if sum(c["big"] for c in by_date[d]) >= 5
          and sum(1 - c["big"] for c in by_date[d]) >= 5]
    if len(ok) < 3:
        return "evidence gap"
    g, rd = mean_gain(res), mh_tag(by_date, dates)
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
        lab = {}
        for d in dates:
            g = defaultdict(list)
            for c in by_date[d]:
                g[c["c"].tag, c["c"].rec].append(c)
            for cs in g.values():
                v = [c["big"] for c in cs]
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


def analyse(root, nshuf, details, cases_path=None):
    codas, tagdate = load(root)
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
    # post hoc (review fix 4): how far apart consecutive annotated codas usually start
    gg = []
    for s in streams.values():
        s = sorted(s, key=lambda c: (c.start, c.row))
        gg += [b.start - a.start for a, b in zip(s, s[1:])]
    gg.sort()
    print(f"Start-to-start gaps between consecutive codas in one tag and REC (all tags): "
          f"n {len(gg)}, median {gg[len(gg) // 2]:.2f} s, 99th pct {gg[int(0.99 * len(gg))]:.2f} s, "
          f"> {COVER} s: {sum(g > (COVER or math.inf) for g in gg)}")
    cases = []
    for k in sorted(streams):
        for e in build(streams[k]):
            e["date"] = tagdate[e["c"].tag]
            cases.append(e)
    if cases_path:
        with open(cases_path, "w") as f:
            for e in cases:
                lab = e["reason"] or ("larger" if e["big"] else "smaller")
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
        fa = Counter(c["reason"] or "retained" for c in cs if c.get("flag_in_ipi"))
        print(f"  post hoc wearer IPI: {sum(fa.values())} candidates had a flagged wearer coda "
              f"among the latest five with an IPI: " + ", ".join(f"{k} {v}" for k, v in sorted(fa.items())))
        fi = [c for c in kept if c["flag_in_ipi"]]
        ch = [c for c in fi if c["old_lab"] != c["big"]]
        print(f"  post hoc wearer IPI: {len(fi)} retained cases had a flagged wearer coda among "
              f"the latest five (now excluded); label differs from the old rule in {len(ch)} "
              f"(now larger {sum(c['big'] for c in ch)}, now smaller "
              f"{sum(1 - c['big'] for c in ch)}; old rule close or no IPI "
              f"{sum(c['old_lab'] is None for c in ch)})")
        lost = [c for c in kept if c["y"] is None and c["y_any"] == 0]
        print(f"  post hoc coverage: {len(lost)} non-replies under the frozen any-later-coda rule "
              f"are unknown here (larger {sum(c['big'] for c in lost)}, smaller "
              f"{sum(1 - c['big'] for c in lost)})"
              + "".join(f"; {c['c'].tag} row {c['c'].row}: next coda {c['next_gap']:.1f} s after "
                        "the horizon" for c in lost))
        print(f"  reconciled: {sum(why.values())} + {len(kept)} = {sum(why.values()) + len(kept)}")
    dev = [c for c in cases if not c["reason"] and c["date"] in DEV]
    later = [c for c in cases if not c["reason"] and c["date"] not in DEV]
    bd = known(dev)
    dates = [d for d in DEV if bd.get(d)]
    print("\nDevelopment cases with known outcome, by date (reply = wearer start within 3 s)")
    print("date tags recs n larger smaller reply_larger reply_smaller unknown_larger unknown_smaller")
    for d in DEV:
        cs = bd.get(d, [])
        unk = [c for c in dev if c["date"] == d and c["y"] is None]
        s = [c for c in cs if c["big"]]
        o = [c for c in cs if not c["big"]]
        print(d, len({c["c"].tag for c in cs}), len({(c["c"].tag, c["c"].rec) for c in cs}),
              len(cs), len(s), len(o), sum(c["y"] for c in s), sum(c["y"] for c in o),
              sum(c["big"] for c in unk), sum(1 - c["big"] for c in unk))
    print("\nBy tag view (stratum of the MH contrast)")
    print("date tag wearer_ipi_median larger smaller reply_larger reply_smaller "
          "caller_ipi_bins_larger caller_ipi_bins_smaller")
    for (d, t), cs in sorted(by_tag([c for d in dates for c in bd[d]]).items()):
        s = [c for c in cs if c["big"]]
        o = [c for c in cs if not c["big"]]
        bins = lambda xs: len({round(float(c["c"].ipi), 1) for c in xs})
        print(d, t, f"{float(statistics.median(c['wipi'] for c in cs)):.3f}", len(s), len(o),
              frac(s) if s else "-", frac(o) if o else "-", bins(s), bins(o))
    res = lodo(bd, dates)
    print("\nLeave-one-date-out Brier (development)")
    print("date n brier_base brier_cue gain coef_larger")
    for d in dates:
        r = res[d]
        print(d, r["n"], f"{r['b0']:.9f} {r['b1']:.9f} {r['gain']:+.9f} {r['coef']:+.9f}")
    g = mean_gain(res)
    rd = mh_tag(bd, dates)
    lo, hi = bootstrap_mh(bd, dates, 2000, SEED)
    print(f"date-mean gain {g:+.9f}; positive on {sum(r['gain'] > 0 for r in res.values())}/{len(res)}; "
          f"coef > 0 in {sum(r['coef'] > 0 for r in res.values())}/{len(res)} folds")
    print(f"MH risk difference larger - smaller, tag-stratified {rd:+.9f} "
          f"(date bootstrap 95% {lo:+.4f} to {hi:+.4f}); date-stratified {mh_date(bd, dates):+.9f}")
    allk = [c for d in dates for c in bd[d]]
    print(f"pooled: larger {frac([c for c in allk if c['big']])}, smaller {frac([c for c in allk if not c['big']])}")
    p = float("nan")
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
    print(f"  date-mean gain {mean_gain(dres):+.9f}; tag-stratified MH {mh_tag(bd, rest):+.9f}")
    for b in (1, 0):
        bb = known(dev, b)
        rb = lodo(bb, [d for d in DEV if bb.get(d)])
        print(f"Bound, unknown outcomes coded {b}: n={sum(len(v) for v in bb.values())}, "
              f"date-mean gain {mean_gain(rb):+.9f}, tag-stratified MH {mh_tag(bb, list(bb)):+.9f}")
    print("\nDescriptive (not scored): the first later annotated coda is a non-wearer start within 3 s")
    for lab, sv in (("larger", 1), ("smaller", 0)):
        cs = [c for c in allk if c["big"] == sv]
        print(f"  {lab}: {sum(c['other_next'] for c in cs)}/{len(cs)}")
    posthoc(streams, allk, dates)
    v = verdict(bd, dates, res, p if nshuf else 0.0, dres)
    print(f"\nVERDICT (development): {v}" + ("" if nshuf else " [shuffle skipped: p treated as 0]"))
    lk = known(later)
    if lk:
        X0, X1, y = mats(allk)
        m0, m1 = fit(X0, y), fit(X1, y)
        print(f"\nSecondary (spent dates), model trained on all development cases, coef {m1[2][-1]:+.9f}")
        print("date n larger smaller reply_larger reply_smaller gain")
        gl = []
        for d in sorted(lk):
            cs = lk[d]
            T0, T1, yt = mats(cs)
            gain = float(np.mean((predict(m0, T0) - yt) ** 2) - np.mean((predict(m1, T1) - yt) ** 2))
            gl.append(gain)
            s = [c for c in cs if c["big"]]
            o = [c for c in cs if not c["big"]]
            print(d, len(cs), len(s), len(o), sum(c["y"] for c in s), sum(c["y"] for c in o), f"{gain:+.9f}")
        print(f"  date-mean gain {statistics.mean(gl):+.9f}; tag-stratified MH {mh_tag(lk, list(lk)):+.9f}")
    if details:
        print("\ntag row date larger y dIPI ipi_cue ipi_wearer")
        for c in dev + later:
            print(c["c"].tag, c["c"].row, c["date"], c["big"], c["y"], f"{float(c['d']):+.4f}",
                  f"{float(c['c'].ipi):.4f} {float(c['wipi']):.4f}")


def posthoc(streams, allk, dates):
    """Post hoc checks requested in review (not part of the frozen verdict)."""
    print("\nPost hoc (review), development dates, not scored:")
    # 1. IPI scatter between consecutive non-wearer codas < 3 s apart (same tag and REC).
    #    Consecutive codas may come from different callers, so this bounds within-caller
    #    scatter from above; a large share means a 0.10 ms band does not separate callers.
    #    The same count for consecutive wearer codas (one known caller) is the reference.
    views = {c["c"].tag for c in allk}
    for focal, who in ((0, "non-wearer"), (1, "wearer")):
        diffs = []
        for (tag, rec), s in streams.items():
            if tag not in views:
                continue
            xs = sorted((x for x in s if x.focal == focal and x.ipi is not None and x.complete),
                        key=lambda x: (x.start, x.row))
            diffs += [b.ipi - a.ipi for a, b in zip(xs, xs[1:]) if b.start - a.end < H]
        out = sum(not close_to_wearer(d) for d in diffs)
        med = float(statistics.median(abs(d) for d in diffs)) if diffs else float("nan")
        print(f"  consecutive {who} codas < 3 s apart on scored tag views: {len(diffs)}; "
              f"|IPI difference| > 0.10 ms in {out} ({out / max(len(diffs), 1):.3f}), "
              f"median |difference| {med:.4f} ms")
    # 2. Effective sample size: distinct anchors (the wearer coda each cue follows).
    anchors = defaultdict(list)
    for c in allk:
        anchors[id(c["w"])].append(c)
    first = [min(cs, key=lambda c: (c["t0"], c["c"].row)) for cs in anchors.values()]
    mixed = sum(len({c["big"] for c in cs}) > 1 for cs in anchors.values())
    print(f"  {len(allk)} known cases follow {len(anchors)} distinct wearer codas "
          f"({mixed} anchors have cues of both classes)")
    fl, fs = [c for c in first if c["big"]], [c for c in first if not c["big"]]
    fd = defaultdict(list)
    for c in first:
        fd[c["date"]].append(c)
    print(f"  first cue per anchor: larger {frac(fl)}, smaller {frac(fs)}, "
          f"tag-stratified MH {mh_tag(fd, list(fd)):+.9f}")
    # 3. Position in the non-wearer run since the wearer's last coda.
    for lo_, hi_, name in ((1, 1, "first"), (2, 10 ** 9, "second or later")):
        cs = [c for c in allk if lo_ <= c["pos"] <= hi_]
        print(f"  {name} non-wearer coda since the wearer's: larger "
              f"{frac([c for c in cs if c['big']]) if any(c['big'] for c in cs) else '0/0'}, "
              f"smaller {frac([c for c in cs if not c['big']])}")
    g = defaultdict(list)
    for c in allk:
        g[c["date"], c["c"].tag, min(c["pos"], 2)].append(c)
    print(f"  MH stratified by tag view and position (1 / 2+): {mh_groups(g.values()):+.9f}")
    # 4. Sensitivity to one tag view: MH with each two-class tag view left out.
    tv = by_tag(allk)
    two = [k for k, cs in sorted(tv.items()) if len({c["big"] for c in cs}) == 2]
    print("  tag-stratified MH leaving out one tag view: " + ", ".join(
        f"{t} {mh_groups(v for k, v in tv.items() if k != (d, t)):+.3f}" for d, t in two))


# ---------------------------------------------------------------- self-tests

def _mk(row, focal, start, n=5, gap=0.2, ipi=3.0, tag="t", rec="r"):
    return Coda(row, tag, rec, focal, start, [gap] * (n - 1), ipi)


def self_test():
    # 1. Selection path: a basic eligible case with a larger caller.
    A = _mk(1, 0, 0.0, ipi=3.5)
    W = _mk(2, 1, 1.5, ipi=3.0)
    C = _mk(3, 0, 3.0, ipi=3.52)
    R = _mk(4, 1, C.end + 1.0, ipi=3.0)
    Z = _mk(5, 0, C.end + 10.0, ipi=4.0)
    e = case(C, [A, W, C, R, Z])
    assert e["reason"] is None and e["big"] == 1 and e["y"] == 1, e
    assert abs(e["wipi"] - 3.0) < 1e-12 and len(e["x"]) == 6
    assert case(_mk(3, 0, 3.0, ipi=2.7), [A, W, R, Z])["big"] == 0
    # 2. Later marks cannot change features or eligibility (even flagged ones beyond the target).
    later = [_mk(10 + k, k % 2, C.end + H + 0.5 + 0.4 * k, ipi=9.0) for k in range(8)]
    for x in later:
        x.flag = True
    e2 = case(C, [A, W, C, Z] + later)
    assert e2["x"] == e["x"] and e2["big"] == e["big"] and e2["reason"] is None
    # 3. A wearer coda that starts before t0 but ends after t0 (or starts after t0)
    #    never enters the wearer IPI or any feature.
    late = _mk(20, 1, C.end + 0.001, ipi=9.0)
    e3 = case(C, [A, W, C, R, Z, late])
    assert e3["x"] == e["x"] and e3["wipi"] == e["wipi"], "post-t0 coda entered a feature"
    late0 = _mk(21, 0, C.end + 0.001, ipi=9.0)
    assert case(C, [A, W, C, R, Z, late0])["x"] == e["x"]
    # 4. Wearer IPI uses the latest five finished wearer codas only.
    ws = [_mk(30 + k, 1, -60 + 5 * k, ipi=v) for k, v in enumerate([9, 9, 3.0, 3.0, 3.0, 3.1, 3.1])]
    ws[-1] = _mk(36, 1, 1.5, ipi=3.1)
    e4 = case(C, ws + [C, Z])
    assert abs(e4["wipi"] - 3.0) < 1e-12, e4["wipi"]
    # 4b. Post hoc fix 5: a flagged wearer coda older than the history window never
    #     enters the wearer IPI. Under the old rule it flips this cue to smaller.
    global FLAGGED_IPI
    Wf = _mk(40, 1, C.end - 50.0, ipi=4.0)  # ends 49.2 s before t0: outside the block
    Wf.flag = True
    Cf = _mk(3, 0, 3.0, ipi=3.3)
    e4b = case(Cf, [Wf, W, Cf, R, Z])
    assert e4b["reason"] is None and e4b["big"] == 1 and e4b["wipi"] == 3.0, e4b
    assert e4b["flag_in_ipi"] and e4b["old_lab"] == 0
    FLAGGED_IPI = True  # first-scored rule: median(4.0, 3.0) = 3.5 -> smaller
    e4c = case(Cf, [Wf, W, Cf, R, Z])
    assert e4c["reason"] is None and e4c["big"] == 0 and e4c["wipi"] == 3.5, e4c
    FLAGGED_IPI = False
    Wn = _mk(2, 1, 1.5, ipi=None)  # the only other wearer coda has no IPI
    assert case(Cf, [Wf, Wn, Cf, R, Z])["reason"] == "wearer IPI only flagged"
    FLAGGED_IPI = True
    assert case(Cf, [Wf, Wn, Cf, R, Z])["big"] == 0
    FLAGGED_IPI = False
    # 5. Flagged history rows block the case regardless of where they sit.
    A.flag = True
    assert case(C, [A, W, C, R, Z])["reason"] == "duplicate in history"
    A.flag = False
    W2 = _mk(2, 1, 1.5, ipi=3.0)
    W2.flag = True
    assert case(C, [A, W2, C, R, Z])["reason"] == "duplicate in history"
    C2 = _mk(3, 0, 3.0, ipi=3.52)
    C2.flag = True
    assert case(C2, [A, W, C2, R, Z])["reason"] == "duplicate in history"
    R2 = _mk(4, 1, C.end + 1.0, ipi=3.0)
    R2.flag = True
    assert case(C, [A, W, C, R2, Z])["reason"] == "duplicate in target"
    # 6. Wearer already calling during the cue -> abstain; overlap -> abstain.
    Wd = _mk(6, 1, C.start + 0.1, ipi=3.0)
    assert case(C, [A, W, C, Wd, Z])["reason"] == "wearer already calling"
    assert case(_mk(3, 0, 1.6, ipi=3.5), [A, W, Z])["reason"] == "cue overlaps wearer coda"
    # 7. Unknown coverage is not coded as a non-reply.
    assert case(C, [A, W, C])["y"] is None
    assert case(C, [A, W, C, Z])["y"] == 0
    # 7b. Post hoc fix 4: coverage must reach past the horizon within COVER s.
    global COVER
    far = _mk(5, 0, C.end + H + COVER + 1.0, ipi=4.0)
    near = _mk(5, 0, C.end + H + COVER - 1.0, ipi=4.0)
    assert case(C, [A, W, C, far])["y"] is None, "a far later coda coded a non-reply"
    assert case(C, [A, W, C, near])["y"] == 0
    assert case(C, [A, W, C, far, R])["y"] == 1
    COVER = None  # frozen rule: any later coda
    assert case(C, [A, W, C, far])["y"] == 0
    COVER = 30.0
    # 8. Close voices and missing IPI abstain.
    assert case(_mk(3, 0, 3.0, ipi=3.05), [A, W])["reason"] == "voice close to wearer"
    assert case(_mk(3, 0, 3.0, ipi=2.95), [A, W])["reason"] == "voice close to wearer"
    assert case(_mk(3, 0, 3.0, ipi=None), [A, W])["reason"] == "no IPI"
    assert case(C, [A, _mk(2, 1, 1.5, ipi=None), C])["reason"] == "no IPI"
    # 9. Duplicate flagging marks both sides.
    a = _mk(1, 1, 0.0, tag="x")
    b = _mk(1, 0, 50.0, gap=0.2015, tag="y")
    c = _mk(2, 0, 60.0, gap=0.205, tag="y")
    flag_duplicates([a, b, c], {"x": "d", "y": "d"})
    assert a.flag and b.flag and not c.flag
    # 9b. Post hoc fix 2: a wearer coda that started before the cue and is still
    #     running at the cue start (and past t0) also means "wearer already calling".
    Cq = _mk(3, 0, 3.0, n=5, gap=0.2, ipi=3.52)           # cue [3.0, 3.8]
    Wr = _mk(6, 1, 2.9, n=11, gap=0.2, ipi=3.0)           # wearer [2.9, 4.9]
    assert abs(Cq.end - 3.8) < 1e-12 and abs(Wr.end - 4.9) < 1e-12
    W0 = _mk(2, 1, 0.5, n=3, gap=0.2, ipi=3.0)            # earlier wearer coda [0.5, 0.9]
    assert case(Cq, [W0, Wr, Cq, Z])["reason"] == "wearer already calling"
    Ws = _mk(6, 1, 2.9, n=5, gap=0.2, ipi=3.0)            # [2.9, 3.7]: running at cue start
    assert case(Cq, [W0, Ws, Cq, Z])["reason"] in ("cue overlaps wearer coda",
                                                   "wearer already calling")
    Wend = _mk(6, 1, 2.2, n=5, gap=0.2, ipi=3.0)          # [2.2, 3.0]: ends at cue start
    assert case(Cq, [W0, Wend, Cq, Z, _mk(9, 1, Cq.end + 1.0)])["reason"] is None
    # 9c. Post hoc fix 3: band edges in exact arithmetic, on the intended side.
    global IPI_MODE
    q = lambda s, tag="t": ipi_value(s, tag)
    Wg = Coda(2, "t", "r", 1, 1.5, [0.2] * 4, voice([q("3.0333333")] * 3))  # 364/120
    def lab(ipi_strings):
        cc = Coda(3, "t", "r", 0, 3.0, [0.2] * 4, voice([q(s) for s in ipi_strings]))
        e = case(cc, [A, Wg, cc, R, Z])
        return e["reason"] or ("larger" if e["big"] else "smaller")
    assert lab(["3.1333333"] * 3) == "voice close to wearer"   # exactly +0.1 (376/120)
    assert lab(["3.133333"] * 3) == "voice close to wearer"    # same value, 6 decimals
    assert lab(["2.9333333"] * 3) == "voice close to wearer"   # exactly -0.1
    assert lab(["3.1416667"] * 3) == "larger"                  # +13/120
    assert lab(["2.925"] * 3) == "smaller"                     # -13/120
    Wg6 = Coda(2, "t", "r", 1, 1.5, [0.2] * 4, voice([q("3.033333")] * 3))
    cc = Coda(3, "t", "r", 0, 3.0, [0.2] * 4, voice([q("3.1333333")] * 3))
    assert case(cc, [A, Wg6, cc, R, Z])["reason"] == "voice close to wearer"
    # exact medians: a half-grid wearer median on the 1/125 grid, cue exactly 0.1 above
    w5 = voice([q(s, "sw134a") for s in ("1.216", "1.216", "1.224", "1.224")])
    assert w5 == Fraction(1525, 1250)
    W5 = Coda(2, "sw134a", "r", 1, 1.5, [0.2] * 4, w5)
    c5 = Coda(3, "sw134a", "r", 0, 3.0, [0.2] * 4, voice([q("1.32", "sw134a")] * 3))
    assert case(c5, [A, W5, c5, R, Z])["reason"] == "voice close to wearer"
    assert q("65535.0") == 65535 and voice([q("65535.0"), q("nan"), q("0.0"), q("")]) is None
    # the decimal-string reading puts the 6-decimal wearer edge pair on the wrong side
    IPI_MODE = "decimal"
    Wd6 = Coda(2, "t", "r", 1, 1.5, [0.2] * 4, voice([q("3.033333")] * 3))
    cd = Coda(3, "t", "r", 0, 3.0, [0.2] * 4, voice([q("3.1333333")] * 3))
    assert case(cd, [A, Wd6, cd, R, Z])["big"] == 1
    IPI_MODE = "grid"
    # 10. Post hoc fix 1: an incomplete gap vector means an unknown end. Such a coda
    #     cannot be the cue, the answered wearer coda or a finished coda in a count.
    Ci = Coda(3, "t", "r", 0, 3.0, [0.2] * 4, 3.52, complete=False)
    assert case(Ci, [A, W, Ci, R, Z])["reason"] == "end unknown"
    Wi = Coda(2, "t", "r", 1, 1.5, [0.2] * 4, 3.0, complete=False)
    assert case(C, [A, Wi, C, R, Z])["reason"] == "end unknown"
    Ai = Coda(1, "t", "r", 0, 0.0, [0.2] * 4, 3.5, complete=False)
    assert case(C, [Ai, W, C, R, Z])["reason"] == "end unknown"
    old = Coda(7, "t", "r", 1, C.end - LOOK - REACH - 1, [0.2] * 4, 3.0, complete=False)
    assert case(C, [old, A, W, C, R, Z])["reason"] is None  # far older than the window
    Ri = Coda(4, "t", "r", 1, C.end + 1.0, [0.2] * 4, 3.0, complete=False)
    e10 = case(C, [A, W, C, Ri, Z])  # a start is known even when the end is not
    assert e10["reason"] is None and e10["y"] == 1
    # 11. Verdict direction: synthetic forward is supported, reverse is not.
    for sign, want in ((+1, "supported"), (-1, "fails")):
        rng = random.Random(1)
        bd = {}
        for d in range(5):
            cs = []
            for _ in range(200):
                s = rng.random() < 0.5
                x = [rng.gauss(0, 1) for _ in range(6)]
                pr = 1 / (1 + math.exp(-(0.3 * x[0] + sign * 1.5 * (1 if s else -1))))
                cs.append(dict(x=x, big=int(s), y=int(rng.random() < pr), date=d,
                               c=_mk(0, 0, 0, tag=str(rng.randrange(3)), rec=str(rng.randrange(10)))))
            bd[d] = cs
        ds = list(bd)
        res = lodo(bd, ds)
        null = shuffle_null(bd, ds, 20, 2)
        p = sum(v >= mean_gain(res) for v in null) / 20
        dom = lodo(bd, ds[1:])
        got = verdict(bd, ds, res, p, dom)
        assert got == want, (sign, got)
    print("self-test passed: selection path, look-ahead, wearer IPI window, duplicates, "
          "flagged wearer IPI, coverage, bounded coverage, unknown ends, running wearer coda, exact band edges, verdict direction")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--shuffles", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--cases", help="write every candidate's disposition to this TSV")
    ap.add_argument("--strict", action="store_true",
                    help="post hoc sensitivity: float IPIs and tolerance 0 on all "
                         "threshold comparisons (first-scored float rule, EPS = 0)")
    ap.add_argument("--ipi", choices=["grid", "decimal", "float"], default="grid",
                    help="post hoc: exact grid IPIs (default), exact stored decimals, "
                         "or the first-scored floats with tolerance 1e-9")
    ap.add_argument("--coverage", choices=["bounded", "any"], default="bounded",
                    help="post hoc: Y = 0 needs a coda within 30 s after the horizon "
                         "(default) or any later coda (frozen first-scored rule)")
    ap.add_argument("--wearer-ipi", choices=["unflagged", "all"], default="unflagged",
                    help="post hoc: exclude duplicate-flagged wearer codas from the wearer "
                         "IPI (default) or allow them (first-scored rule)")
    ap.add_argument("--end-rule", choices=["gaps", "columns"], default="gaps",
                    help="post hoc sensitivity: 'columns' marks only codas with more "
                         "gaps than the 40 ICI columns as of unknown end")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    global EPS, END_RULE, IPI_MODE, COVER, FLAGGED_IPI
    if a.wearer_ipi == "all":
        FLAGGED_IPI = True
        print("SENSITIVITY: flagged wearer codas may enter the wearer IPI")
    END_RULE = a.end_rule
    if a.coverage == "any":
        COVER = None
        print("SENSITIVITY: Y = 0 from any later coda (frozen coverage rule)")
    IPI_MODE = "float" if a.strict else a.ipi
    if IPI_MODE != "grid":
        print(f"SENSITIVITY: IPI band compared as {IPI_MODE}")
    if END_RULE != "gaps":
        print("SENSITIVITY: unknown end only for codas with more than 40 gaps")
    if a.strict:
        EPS = 0.0
        print("SENSITIVITY: tolerance 0 on all threshold comparisons")
    analyse(a.root, a.shuffles, a.details, a.cases)


if __name__ == "__main__":
    main()
