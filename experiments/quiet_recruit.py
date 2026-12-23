"""Does another whale's coda bring a quiet tag wearer into calling?

Implements experiments/quiet-recruit-plan.md. Needs NumPy.
    python -I experiments/quiet_recruit.py "$D" [--rotations 1000] [--details]
    python -I experiments/quiet_recruit.py "$D" --as-released   # earlier version
    python -I experiments/quiet_recruit.py --self-test

Post hoc correction (PR #417 review): the S19A label sw061b00 is a known
truncated REC that joins three S01 recording sections (002/003/004, breaks
over 600 s; see theories/failed/local-turn.md). By default each of its rows
gets the unique S01 sperm-whale-dialogues.csv REC with the same tag and the
exact decimal TsTo before any grid is built, so no grid point, history or
outcome crosses a section break. --as-released keeps the raw S19A label
(the run first scored and published).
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
S01D = "S01/sperm-whale-dialogues.csv"
SHA = {S19A: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       S01: "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       S01D: "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"}
TRUNCATED = {"sw061b00"}   # post hoc: known truncated S19A REC labels
DEV = ["2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
       "2015-03-26", "2015-03-31"]
QUIET, H, FRESH, LOOK, UNK = 30, 5.0, 3.0, 60.0, 90.0
OLD = (10.0, 13.0)
DUP, EPS, LAM, SEED = 0.002, 1e-9, 1.0, 20261220
REASONS = ["no focal label", "coda end unknown", "wearer calling or recent",
           "duplicate in history", "duplicate in target", "outcome unknown"]


class Coda:
    def __init__(self, row, tag, rec, focal, start, n, gaps, ts=None):
        self.row, self.tag, self.rec, self.focal = row, tag, rec, focal
        self.label, self.ts = rec, ts   # raw S19A REC and TsTo string
        self.start, self.n, self.gaps = start, n, gaps
        ok = n <= 41 and len(gaps) == n - 1 and all(g > 0 for g in gaps)
        self.end = start + sum(gaps) if ok else None
        self.flag = False


def checked(root, rel):
    p = Path(root) / rel
    if hashlib.sha256(p.read_bytes()).hexdigest() != SHA[rel]:
        sys.exit(f"checksum mismatch: {rel}")
    return p


def num(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def iso(d):
    dd, mm, yy = d.replace("/", "-").split("-")
    return f"{yy}-{int(mm):02d}-{int(dd):02d}"


def restore_sections(codas, s01_rows):
    """Post hoc. Give every row of a TRUNCATED label the single S01 REC on the
    same tag (6-character prefix) whose TsTo equals its own as an exact
    decimal. Any unmatched or ambiguous row is an error. Returns a Counter of
    (raw label, restored label)."""
    by_time = defaultdict(set)
    for rec, ts in s01_rows:
        by_time[rec[:6], Fraction(ts)].add(rec)
    moved = Counter()
    for c in codas:
        if c.label not in TRUNCATED:
            continue
        m = by_time.get((c.tag, Fraction(c.ts)), set())
        if len(m) != 1:
            raise ValueError(f"S19A line {c.row}: {len(m)} S01 sections match {c.tag} {c.ts}")
        c.rec = next(iter(m))
        moved[c.label, c.rec] += 1
    return moved


def load(root, as_released=False):
    dates = {}
    with checked(root, S01).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates[r["codaNUM2018"]] = iso(r["Date"])
    codas, joined = [], defaultdict(Counter)
    with checked(root, S19A).open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = []
            for k in range(1, min(n, 41)):
                g = num(r.get(f"ICI{k}"))
                if g is None or g <= 0:
                    break
                gaps.append(g)
            focal = {"1.0": 1, "0.0": 0}.get(r["Focal"])
            codas.append(Coda(row, r["Tag"], r["REC"], focal, float(r["TsTo"]), n, gaps,
                              r["TsTo"]))
            if r["codaNUM2018"] in dates:
                joined[r["Tag"]][dates[r["codaNUM2018"]]] += 1
    tagdate = {t: c.most_common(1)[0][0] for t, c in joined.items()}
    if not as_released:
        with checked(root, S01D).open(encoding="utf-8-sig", newline="") as f:
            s01 = [(r["REC"], r["TsTo"]) for r in csv.DictReader(f)]
        for (raw, rec), n in sorted(restore_sections(codas, s01).items()):
            print(f"restored section: S19A {raw} -> S01 {rec}: {n} rows")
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
                        if (b.n == a.n and len(a.gaps) == len(b.gaps)
                                and all(abs(p - q) <= DUP + EPS for p, q in zip(a.gaps, b.gaps))):
                            a.flag = b.flag = True
    return sum(c.flag for c in codas)


def done_by(x, t):
    """True if x has started by t and its known end is <= t."""
    return x.start <= t and x.end is not None and x.end <= t


def point(stream, t, first, nofocal):
    """Classify grid time t of one stream. Uses only marks available at t,
    except the duplicate-target block and the outcome."""
    res = dict(t=t)
    if nofocal:
        return dict(res, reason="no focal label")
    started = [x for x in stream if x.start <= t]
    if any(x.end is None and x.start > t - UNK for x in started):
        return dict(res, reason="coda end unknown")
    for x in started:
        # an unknown-end row that started more than UNK s ago has surely ended
        # (codas last seconds); a recent one was already rejected above
        if x.focal == 1 and x.end is not None and x.end > t - QUIET:
            return dict(res, reason="wearer calling or recent")
    wstarted = [x for x in started if x.focal == 1]
    if wstarted and max(wstarted, key=lambda x: (x.start, x.row)).end is None:
        return dict(res, reason="coda end unknown")   # quiet duration undefined
    done = [x for x in started if done_by(x, t)]
    wear = [x for x in done if x.focal == 1]
    last_w = max(wear, key=lambda x: (x.end, x.row)) if wear else None
    if (any(x.flag and (x.end is None or x.end >= t - LOOK) for x in started)
            or (last_w is not None and last_w.flag)):
        return dict(res, reason="duplicate in history")
    if any(x.flag and t < x.start <= t + H for x in stream):
        return dict(res, reason="duplicate in target")
    later = [x for x in stream if x.start > t]
    if any(x.focal == 1 and x.start <= t + H for x in later):
        y = 1
    elif any(x.start > t + H for x in later):
        y = 0
    else:
        return dict(res, reason="outcome unknown", unknown=True)
    other = [x for x in done if x.focal == 0]
    q = t - last_w.end if last_w else t - first
    fresh_rows = [x for x in other if x.end > t - FRESH]
    feats = [math.log10(q), 0.0 if last_w else 1.0,
             sum(1 for x in other if t - 30 < x.end <= t - FRESH),
             sum(1 for x in other if t - LOOK < x.end <= t - 30)]
    return dict(res, reason=None, x=feats, y=y,
                fresh=int(bool(fresh_rows)),
                old=int(any(t - OLD[1] < x.end <= t - OLD[0] for x in other)),
                cue_rows=[x.row for x in fresh_rows])


def streams_of(codas):
    st = defaultdict(list)
    for c in codas:
        st[c.tag, c.rec].append(c)
    return st


def build(codas, tagdate):
    nofocal_tags = {t for t in {c.tag for c in codas}
                    if all(c.focal is None for c in codas if c.tag == t)}
    pts = []
    for (tag, rec), s in sorted(streams_of(codas).items()):
        s = sorted(s, key=lambda c: (c.start, c.row))
        if len(s) < 2:
            continue
        first, last = s[0].start, max(c.start for c in s)
        k = 0
        while first + QUIET + k < last:
            p = point(s, first + QUIET + k, first, tag in nofocal_tags)
            p.update(tag=tag, rec=rec, date=tagdate[tag], k=k)
            pts.append(p)
            k += 1
    return pts


def wearer_events(codas, tagdate):
    """Event-time description: wearer starts after >= QUIET s without a wearer coda."""
    ev = []
    for (tag, rec), s in sorted(streams_of(codas).items()):
        s = sorted(s, key=lambda c: (c.start, c.row))
        first = s[0].start
        for c in s:
            if c.focal != 1 or c.start < first + QUIET:
                continue
            t = c.start
            before = [x for x in s if x is not c and x.start < t]
            if any(x.end is None and x.start > t - UNK for x in before):
                continue
            if any(x.focal == 1 and x.end is not None and x.end > t - QUIET for x in before):
                continue
            wb = [x for x in before if x.focal == 1]
            if wb and max(wb, key=lambda x: (x.start, x.row)).end is None:
                continue
            if c.flag or any(x.flag and (x.end is None or x.end >= t - LOOK) for x in before):
                continue
            other = [x.end for x in before if x.focal == 0 and done_by(x, t)]
            ev.append(dict(tag=tag, date=tagdate[tag], row=c.row,
                           since=(t - max(other)) if other else None))
    return ev


# ---------------- model ----------------

def fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    b = np.zeros(Z.shape[1])
    pen = np.full(Z.shape[1], LAM)
    pen[0] = 0
    for _ in range(500):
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


def arrays(pts, key, lab=None):
    X = np.array([p["x"] for p in pts], float)
    if key is not None:
        s = np.array([p[key] if lab is None else lab[i] for i, p in enumerate(pts)], float)
        X = np.column_stack([X, s])
    return X, np.array([p["y"] for p in pts], float)


def lodo(by_date, dates, key, lab=None):
    """lab: optional dict date -> array of substitute cue values."""
    res = {}
    for d in dates:
        tr_dates = [e for e in dates if e != d]
        tr = [p for e in tr_dates for p in by_date[e]]
        trl = None if lab is None else np.concatenate([lab[e] for e in tr_dates])
        X, y = arrays(tr, key, trl)
        T, yt = arrays(by_date[d], key, None if lab is None else lab[d])
        m = fit(X, y)
        res[d] = dict(n=len(yt), brier=float(np.mean((predict(m, T) - yt) ** 2)),
                      coef=float(m[2][-1]))
    return res


def score(by_date, dates, lab=None):
    b0 = lodo(by_date, dates, None)
    b1 = lodo(by_date, dates, "fresh", lab)
    bp = lodo(by_date, dates, "old")
    out = {}
    for d in dates:
        out[d] = dict(n=b0[d]["n"], b0=b0[d]["brier"], b1=b1[d]["brier"], bp=bp[d]["brier"],
                      gain=b0[d]["brier"] - b1[d]["brier"],
                      pgain=b0[d]["brier"] - bp[d]["brier"],
                      coef=b1[d]["coef"], pcoef=bp[d]["coef"])
    return out


def mean_gain(res, k="gain"):
    return statistics.mean(r[k] for r in res.values())


def mh(groups):
    num_, den = 0.0, 0.0
    for ps in groups:
        a = [p["y"] for p in ps if p["fresh"] == 1]
        b = [p["y"] for p in ps if p["fresh"] == 0]
        if a and b:
            w = len(a) * len(b) / (len(a) + len(b))
            num_ += w * (sum(a) / len(a) - sum(b) / len(b))
            den += w
    return num_ / den if den else float("nan")


def mh_tag(by_date, dates):
    g = defaultdict(list)
    for d in dates:
        for p in by_date[d]:
            g[d, p["tag"]].append(p)
    return mh(g.values())


def mh_date(by_date, dates):
    return mh(by_date[d] for d in dates)


def bootstrap(by_date, dates, n, seed):
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [rng.choice(dates) for _ in dates]
        g = defaultdict(list)
        for i, d in enumerate(pick):
            for p in by_date[d]:
                g[i, p["tag"]].append(p)
        v = mh(g.values())
        if not math.isnan(v):
            vals.append(v)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def rotations(by_date, dates, n, seed):
    rng = random.Random(seed)
    out = []
    groups = {d: defaultdict(list) for d in dates}
    for d in dates:
        for i, p in enumerate(by_date[d]):
            groups[d][p["tag"], p["rec"]].append(i)
    for _ in range(n):
        lab = {}
        for d in dates:
            arr = np.array([p["fresh"] for p in by_date[d]], float)
            new = arr.copy()
            for idx in groups[d].values():
                m = len(idx)
                if m < 2:
                    continue
                off = rng.randint(1, m - 1)
                vals = [arr[i] for i in idx]
                for j, i in enumerate(idx):
                    new[i] = vals[(j - off) % m]
            lab[d] = new
        b1 = lodo(by_date, dates, "fresh", lab)
        out.append(b1)
    return out


def scorable(by_date, d):
    ps = by_date.get(d, [])
    cue = {r for p in ps if p["fresh"] for r in p["cue_rows"]}
    return len(ps) >= 20 and len(cue) >= 5 and sum(p["y"] for p in ps) >= 1


def verdict(by_date, dates, res, p, dom):
    if sum(scorable(by_date, d) for d in dates) < 3:
        return "evidence gap"
    g, rd = mean_gain(res), mh_tag(by_date, dates)
    if g <= 0 or not rd > 0:
        return "fails"
    pos = sum(r["gain"] > 0 for r in res.values())
    if (pos * 2 > len(res) and all(r["coef"] > 0 for r in res.values()) and p <= 0.05
            and dom is not None and mean_gain(dom) > 0
            and all(r["coef"] > 0 for r in dom.values())
            and g > mean_gain(res, "pgain")):
        return "supported"
    return "inconclusive"


def analyse(pts, nrot, seed, quiet=False):
    kept = [p for p in pts if p["reason"] is None]
    by_date = defaultdict(list)
    for p in kept:
        by_date[p["date"]].append(p)
    dates = [d for d in DEV if by_date.get(d)]
    res = score(by_date, dates)
    g = mean_gain(res)
    null = []
    for b1 in rotations(by_date, dates, nrot, seed):
        null.append(statistics.mean(res[d]["b0"] - b1[d]["brier"] for d in dates))
    p = (1 + sum(v >= g - 1e-15 for v in null)) / (1 + len(null))
    dom_date = max(dates, key=lambda d: len(by_date[d]))
    rest = [d for d in dates if d != dom_date]
    dom = score(by_date, rest) if len(rest) >= 2 else None
    v = verdict(by_date, dates, res, p, dom)
    return dict(by_date=by_date, dates=dates, res=res, G=g, Gp=mean_gain(res, "pgain"),
                p=p, dom_date=dom_date, dom=dom, verdict=v, null=null)


# ---------------- report ----------------

def dump(pts, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tag", "rec", "k", "reason", "y", "fresh", "old", "x0", "x1", "x2", "x3"])
        for p in sorted(pts, key=lambda p: (p["tag"], p["rec"], p["k"])):
            x = p.get("x") or ["", "", "", ""]
            w.writerow([p["tag"], p["rec"], p["k"], p["reason"] or "", p.get("y", ""),
                        p.get("fresh", ""), p.get("old", ""),
                        *[repr(v) if v != "" else "" for v in x]])


def report(codas, tagdate, nrot, details, dump_path=None):
    nflag = flag_duplicates(codas, tagdate)
    pts = build(codas, tagdate)
    if dump_path:
        dump(pts, dump_path)
    print("S19A rows:", len(codas), "| cross-view duplicate rows flagged:", nflag)
    print("Tag dates (from S01 DominicaCodas Date):",
          ", ".join(f"{t} {d}" for t, d in sorted(tagdate.items())))
    alld = sorted({p["date"] for p in pts})
    print("\n## Grid accounting (candidate 1 s grid points)")
    print("date | candidates | retained | " + " | ".join(REASONS))
    tot = Counter()
    for d in alld:
        ps = [p for p in pts if p["date"] == d]
        c = Counter(p["reason"] for p in ps)
        kept = c[None]
        row = [c[r] for r in REASONS]
        assert kept + sum(row) == len(ps)
        tot["cand"] += len(ps)
        tot["kept"] += kept
        for r in REASONS:
            tot[r] += c[r]
        tag = " (dev)" if d in DEV else " (spent)"
        print(f"{d}{tag} | {len(ps)} | {kept} | " + " | ".join(map(str, row)))
    print(f"TOTAL | {tot['cand']} | {tot['kept']} | " + " | ".join(str(tot[r]) for r in REASONS))
    assert tot["kept"] + sum(tot[r] for r in REASONS) == tot["cand"]
    print(f"Reconciled: {tot['kept']} retained + {sum(tot[r] for r in REASONS)} excluded"
          f" = {tot['cand']} candidates")
    print("Duplicate rule removed", tot["duplicate in history"], "points (history) and",
          tot["duplicate in target"], "points (target)")

    A = analyse(pts, nrot, SEED)
    bd, dates = A["by_date"], A["dates"]
    print("\n## Development retained points by date and tag view")
    print("date | tag | points | fresh points | Y=1 fresh | Y=1 not fresh | distinct cue codas")
    for d in dates:
        for tag in sorted({p["tag"] for p in bd[d]}):
            ps = [p for p in bd[d] if p["tag"] == tag]
            f = [p for p in ps if p["fresh"]]
            nf = [p for p in ps if not p["fresh"]]
            cue = {r for p in f for r in p["cue_rows"]}
            print(f"{d} | {tag} | {len(ps)} | {len(f)} | {sum(p['y'] for p in f)}/{len(f)} | "
                  f"{sum(p['y'] for p in nf)}/{len(nf)} | {len(cue)}")
    print("Scorable dates (>=20 points, >=5 cue codas, >=1 start):",
          [d for d in dates if scorable(bd, d)])

    print("\n## Leave-one-date-out (development)")
    print("date | n | Brier base | Brier fresh | gain | fresh coef | Brier placebo | placebo gain")
    for d in dates:
        r = A["res"][d]
        print(f"{d} | {r['n']} | {r['b0']:.10f} | {r['b1']:.10f} | {r['gain']:+.6f} | "
              f"{r['coef']:+.4f} | {r['bp']:.10f} | {r['pgain']:+.6f}")
    pos = sum(r["gain"] > 0 for r in A["res"].values())
    print(f"Mean gain G = {A['G']:+.6f} ({pos}/{len(dates)} dates positive); "
          f"placebo Gp = {A['Gp']:+.6f}")
    rd = mh_tag(bd, dates)
    lo, hi = bootstrap(bd, dates, 2000, SEED)
    print(f"MH risk difference fresh - not fresh, by tag view: {rd:+.4f} "
          f"(date-cluster bootstrap 95% {lo:+.4f} to {hi:+.4f}); by date: {mh_date(bd, dates):+.4f}")
    print(f"Rotation null: {len(A['null'])} draws, p = {A['p']:.4f}, "
          f"null mean {statistics.mean(A['null']) if A['null'] else float('nan'):+.6f}")
    if A["dom"] is not None:
        print(f"Drop dominant date {A['dom_date']} from training and testing: "
              f"G = {mean_gain(A['dom']):+.6f}, gains "
              + ", ".join(f"{d} {r['gain']:+.6f} (coef {r['coef']:+.3f})" for d, r in A["dom"].items()))

    # unknown-outcome bounds
    for fill in (1, 0):
        alt = []
        for p in pts:
            if p.get("unknown"):
                q = point_fill(p, codas, fill)
                if q is not None:
                    alt.append(q)
            elif p["reason"] is None:
                alt.append(p)
        bdd = defaultdict(list)
        for p in alt:
            bdd[p["date"]].append(p)
        ds = [d for d in DEV if bdd.get(d)]
        r = score(bdd, ds)
        print(f"Bound: unknown outcomes set to {fill}: G = {mean_gain(r):+.6f}, "
              f"MH(tag) = {mh_tag(bdd, ds):+.4f}, n = {sum(len(bdd[d]) for d in ds)}")

    print("\n## Verdict (development):", A["verdict"].upper())

    # secondary: spent dates, trained on all development dates
    print("\n## Secondary (spent dates, scored once, cannot rescue development)")
    kept = [p for p in pts if p["reason"] is None]
    tr = [p for d in dates for p in bd[d]]
    m0 = fit(*arrays(tr, None))
    m1 = fit(*arrays(tr, "fresh"))
    for d in sorted({p["date"] for p in kept if p["date"] not in DEV}):
        te = [p for p in kept if p["date"] == d]
        T0, yt = arrays(te, None)
        T1, _ = arrays(te, "fresh")
        b0 = float(np.mean((predict(m0, T0) - yt) ** 2))
        b1 = float(np.mean((predict(m1, T1) - yt) ** 2))
        f = [p for p in te if p["fresh"]]
        print(f"{d} | n {len(te)} | fresh {len(f)} | Y=1 points {int(yt.sum())} | "
              f"base {b0:.6f} | fresh {b1:.6f} | gain {b0 - b1:+.6f}")
    print(f"All-development fit fresh coefficient (standardized): {m1[2][-1]:+.4f}")

    print("\n## Event-time description: wearer starts after >= 30 s without a wearer coda")
    ev = wearer_events(codas, tagdate)
    print("date | quiet-wearer starts | non-wearer coda ended within 3-8 s before | 0-3 s | none in stream before")
    for d in sorted({e["date"] for e in ev}):
        es = [e for e in ev if e["date"] == d]
        a = sum(1 for e in es if e["since"] is not None and 3 <= e["since"] <= 8)
        b = sum(1 for e in es if e["since"] is not None and e["since"] < 3)
        c = sum(1 for e in es if e["since"] is None)
        print(f"{d} | {len(es)} | {a} | {b} | {c}")
    if details:
        for e in ev:
            print("  event", e)
    return A


def point_fill(p, codas, fill):
    """Recompute an unknown-outcome point's features with y forced to fill."""
    s = [c for c in codas if c.tag == p["tag"] and c.rec == p["rec"]]
    s.sort(key=lambda c: (c.start, c.row))
    q = point_features(s, p["t"], s[0].start)
    if q is None:
        return None
    q.update(tag=p["tag"], rec=p["rec"], date=p["date"], y=fill, reason=None)
    return q


def point_features(s, t, first):
    started = [x for x in s if x.start <= t]
    done = [x for x in started if done_by(x, t)]
    wear = [x for x in done if x.focal == 1]
    last_w = max(wear, key=lambda x: (x.end, x.row)) if wear else None
    other = [x for x in done if x.focal == 0]
    q = t - last_w.end if last_w else t - first
    fr = [x for x in other if x.end > t - FRESH]
    return dict(t=t, x=[math.log10(q), 0.0 if last_w else 1.0,
                        sum(1 for x in other if t - 30 < x.end <= t - FRESH),
                        sum(1 for x in other if t - LOOK < x.end <= t - 30)],
                fresh=int(bool(fr)),
                old=int(any(t - OLD[1] < x.end <= t - OLD[0] for x in other)),
                cue_rows=[x.row for x in fr])


# ---------------- self-test ----------------

def mk(row, tag, focal, start, n=5, gap=0.2, rec="R"):
    return Coda(row, tag, rec, focal, start, n, [gap] * (n - 1))


def self_test():
    # 1. a row ending after t cannot enter features or eligibility
    s = [mk(1, "a", 0, 0.0), mk(2, "a", 0, 50.0), mk(3, "a", 0, 99.5), mk(4, "a", 0, 200.0)]
    p = point(s, 100.0, 0.0, False)
    assert p["reason"] is None and p["fresh"] == 0, p   # row 3 ends 100.3 > t
    p = point(s, 100.3, 0.0, False)
    assert p["fresh"] == 1, p                            # ends exactly at t: finished
    s2 = [mk(1, "a", 0, 0.0), mk(2, "a", 1, 99.9), mk(4, "a", 0, 200.0)]
    p = point(s2, 100.0, 0.0, False)
    assert p["reason"] == "wearer calling or recent", p  # running wearer coda
    s3 = [mk(1, "a", 0, 0.0), mk(2, "a", 1, 100.5), mk(4, "a", 0, 200.0)]
    p = point(s3, 100.0, 0.0, False)
    assert p["reason"] is None and p["y"] == 1 and p["x"][1] == 1.0, p  # future wearer not in features
    # 2. unknown end abstains, missing gaps never filled with zero
    c = Coda(9, "a", "R", 0, 95.0, 50, [0.05] * 39)
    assert c.end is None
    p = point([mk(1, "a", 0, 0.0), c, mk(4, "a", 0, 200.0)], 100.0, 0.0, False)
    assert p["reason"] == "coda end unknown"
    # 3. duplicate flags block history and target
    s4 = [mk(1, "a", 0, 0.0), mk(2, "a", 0, 80.0), mk(4, "a", 0, 200.0)]
    s4[1].flag = True
    assert point(s4, 100.0, 0.0, False)["reason"] == "duplicate in history"
    s5 = [mk(1, "a", 0, 0.0), mk(2, "a", 1, 102.0), mk(4, "a", 0, 200.0)]
    s5[1].flag = True
    assert point(s5, 100.0, 0.0, False)["reason"] == "duplicate in target"
    # flagged row as last wearer coda, far back
    s6 = [mk(1, "a", 1, 0.0), mk(4, "a", 0, 200.0)]
    s6[0].flag = True
    assert point(s6, 100.0, 0.0, False)["reason"] == "duplicate in history"
    # 4. duplicate flagging on whole table (selection path)
    a = mk(1, "a", 1, 10.0)
    b = Coda(2, "b", "R", 0, 500.0, 5, [0.2, 0.2, 0.2, 0.2015])
    cc = Coda(3, "b", "R", 0, 600.0, 5, [0.2, 0.2, 0.2, 0.203])
    flag_duplicates([a, b, cc], {"a": "d", "b": "d"})
    assert a.flag and b.flag and not cc.flag
    # 5. outcome unknown when annotation stops
    s7 = [mk(1, "a", 0, 0.0), mk(2, "a", 0, 103.0)]
    assert point(s7, 100.0, 0.0, False)["reason"] == "outcome unknown"
    # 6. synthetic forward / reverse direction verdicts
    for direction, want in ((+1, "supported"), (-1, {"fails", "inconclusive"})):
        rng = random.Random(7)
        pts = []
        for di, d in enumerate(DEV):
            for tg in range(2):
                for k in range(400):
                    fresh = int(rng.random() < 0.2)
                    x = [rng.uniform(1.5, 3), float(rng.random() < 0.3),
                         float(rng.randint(0, 4)), float(rng.randint(0, 4))]
                    pr = 0.05 + 0.002 * x[2] + (0.25 * fresh if direction > 0 else -0.045 * fresh)
                    pts.append(dict(reason=None, date=d, tag=f"t{di}{tg}", rec="R", x=x,
                                    y=int(rng.random() < pr), fresh=fresh,
                                    old=int(rng.random() < 0.2), cue_rows=[k] if fresh else []))
        A = analyse(pts, 50, 1, quiet=True)
        ok = A["verdict"] == want if isinstance(want, str) else A["verdict"] in want
        assert ok, (direction, A["verdict"], A["G"])
        print(f"synthetic direction {direction:+d}: verdict {A['verdict']}, G {A['G']:+.5f}")
    # 7. post hoc: restoring a truncated label splits the stream at the break
    s01 = [("sw061b002", "100.0"), ("sw061b002", "130.5"), ("sw061b003", "900.25"),
           ("sw061b003", "960.0"), ("sw099a001", "100.0")]
    rows = [Coda(2, "sw061b", "sw061b00", 0, 100.0, 5, [0.2] * 4, "100"),
            Coda(3, "sw061b", "sw061b00", 0, 130.5, 5, [0.2] * 4, "130.50"),
            Coda(4, "sw061b", "sw061b00", 1, 900.25, 5, [0.2] * 4, "900.25"),
            Coda(5, "sw061b", "sw061b00", 0, 960.0, 5, [0.2] * 4, "960.0")]
    raw = build(rows, {"sw061b": "d"})
    assert any(p.get("y") == 0 and 131 < p["t"] < 900 for p in raw)   # bridged "no start"
    moved = restore_sections(rows, s01)
    assert moved == {("sw061b00", "sw061b002"): 2, ("sw061b00", "sw061b003"): 2}, moved
    assert [c.rec for c in rows] == ["sw061b002", "sw061b002", "sw061b003", "sw061b003"]
    fixed = build(rows, {"sw061b": "d"})
    assert all(p["t"] < 130.5 or p["t"] > 900.25 for p in fixed), fixed
    assert all(p.get("y") != 0 or p["rec"] != "sw061b002" for p in fixed)
    bad = [Coda(6, "sw061b", "sw061b00", 0, 5.0, 5, [0.2] * 4, "5")]
    try:
        restore_sections(bad, s01)
        raise AssertionError("unmatched row accepted")
    except ValueError:
        pass
    amb = [Coda(7, "sw061b", "sw061b00", 0, 100.0, 5, [0.2] * 4, "100")]
    try:
        restore_sections(amb, s01 + [("sw061b003", "100.00")])
        raise AssertionError("ambiguous row accepted")
    except ValueError:
        pass
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?")
    ap.add_argument("--rotations", type=int, default=1000)
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--dump", help="write every grid disposition to this CSV")
    ap.add_argument("--as-released", action="store_true",
                    help="keep the truncated S19A label sw061b00 (earlier version)")
    a = ap.parse_args()
    if a.self_test:
        self_test()
        return
    codas, tagdate = load(a.root, a.as_released)
    print("REC labels:", "as released (earlier version)" if a.as_released
          else "sw061b00 restored to S01 sections (post hoc correction, primary)")
    report(codas, tagdate, a.rotations, a.details, a.dump)


if __name__ == "__main__":
    main()
