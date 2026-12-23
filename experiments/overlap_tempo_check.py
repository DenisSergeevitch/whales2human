"""Independent checker for overlap-tempo-plan.md (written from the plan only).

Own CSV parsing, exact decimal times, closed-form OLS via group means and
Cramer's rule. Skips the random parts (permutation, bootstrap, power).

    python3 -I experiments/overlap_tempo_check.py DATA_DIR [--cases FILE]
"""
import collections
import csv
import decimal
import os
import sys
from decimal import Decimal

S19A = os.path.join("S19A", "dswp-2014-2016-retagged-maor-2025.csv")
S01 = os.path.join("S01", "DominicaCodas.csv")

EXACT = decimal.Context(prec=80, traps=[decimal.Inexact, decimal.InvalidOperation,
                                        decimal.Overflow, decimal.DivisionByZero])
NUM = decimal.Context(prec=60)

HALF = Decimal("0.5")
THREE = Decimal("3")
THREE_HALF = Decimal("3.5")
SIXTY = Decimal("60")
TOL = Decimal("0.002")
MISS_R = Decimal("1.5")   # post hoc missed-click screens (added after review)

REASONS = ["target end unknown", "too few clicks", "duplicate in target",
           "wearer already calling", "no recent own baseline", "cue unknown",
           "duplicate in history", "retained"]


def dec(s, what, line):
    s = s.strip()
    try:
        d = Decimal(s)
    except decimal.InvalidOperation:
        raise SystemExit(f"line {line}: cannot parse {what} {s!r}")
    if not d.is_finite():
        raise SystemExit(f"line {line}: non-finite {what} {s!r}")
    return d


def key_num(s):
    d = Decimal(s.strip())
    if d != d.to_integral_value():
        raise ValueError(s)
    return int(d)


def iso_date(s):
    s = s.strip()
    for sep in ("/", "-"):
        parts = s.split(sep)
        if len(parts) == 3 and len(parts[2]) == 4:
            d, m, y = (int(p) for p in parts)
            return f"{y:04d}-{m:02d}-{d:02d}"
    raise ValueError(s)


class Row:
    __slots__ = ("tag", "line", "start", "n", "gaps", "role", "clicks",
                 "end_known", "last", "date")


def verify(ddir):
    """Refuse inputs whose SHA-256 differs from overlap-tempo.sha256."""
    import hashlib
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "overlap-tempo.sha256")) as fh:
        for line in fh:
            if line.strip():
                want, name = line.split()
                h = hashlib.sha256()
                with open(os.path.join(ddir, name), "rb") as f:
                    for block in iter(lambda: f.read(1 << 20), b""):
                        h.update(block)
                if h.hexdigest() != want:
                    raise SystemExit(f"Unexpected input: {name}")


def load(ddir, recover=False):
    verify(ddir)
    dates = {}
    with open(os.path.join(ddir, S01), encoding="utf-8-sig", newline="") as fh:
        for rec in csv.DictReader(fh):
            dates[key_num(rec["codaNUM2018"])] = iso_date(rec["Date"])

    rows = []
    tagdates = collections.defaultdict(collections.Counter)
    with open(os.path.join(ddir, S19A), encoding="utf-8-sig", newline="") as fh:
        rd = csv.reader(fh)
        header = next(rd)
        col = {h: i for i, h in enumerate(header)}
        for i, rec in enumerate(rd):
            line = i + 2
            r = Row()
            r.tag = rec[col["Tag"]].strip()
            r.line = line
            r.start = dec(rec[col["TsTo"]], "TsTo", line)
            nd = dec(rec[col["nClicks"]], "nClicks", line)
            if nd != nd.to_integral_value() or nd < 1:
                raise SystemExit(f"line {line}: bad nClicks")
            r.n = int(nd)
            m = min(r.n - 1, 40)
            r.gaps = [dec(rec[col[f"ICI{j}"]], f"ICI{j}", line) for j in range(1, m + 1)]
            if recover and r.n <= 40 and any(g <= 0 for g in r.gaps):
                # post hoc (#388 rule): first n-1 positive gaps of the 40 columns
                allg = [dec(rec[col[f"ICI{j}"]], f"ICI{j}", line) for j in range(1, 41)]
                pos = [g for g in allg if g > 0]
                if len(pos) >= r.n - 1:
                    r.gaps = pos[:r.n - 1]
            f = rec[col["Focal"]].strip()
            r.role = "w" if f == "1.0" else ("o" if f == "0.0" else ("u" if f == "" else None))
            if r.role is None:
                raise SystemExit(f"line {line}: unexpected Focal {f!r}")
            t = r.start
            clicks = [t]
            allpos = True
            for g in r.gaps:
                if g <= 0:
                    allpos = False
                    break
                t = EXACT.add(t, g)
                clicks.append(t)
            r.clicks = clicks
            r.end_known = r.n <= 40 and allpos and len(r.gaps) == r.n - 1
            r.last = clicks[-1]
            cn = key_num(rec[col["codaNUM2018"]])
            if cn in dates:
                tagdates[r.tag][dates[cn]] += 1
            rows.append(r)
    tagdate = {}
    for tag, c in tagdates.items():
        best = max(c.values())
        tops = sorted(d for d, k in c.items() if k == best)
        if len(tops) > 1:
            print(f"warning: date tie on {tag}: {tops}; using {tops[0]}")
        tagdate[tag] = tops[0]
    for r in rows:
        r.date = tagdate.get(r.tag)
    return rows, tagdate


def dup_flags(rows):
    groups = collections.defaultdict(list)
    for r in rows:
        if r.date is not None:
            groups[(r.date, r.n)].append(r)
    flagged = set()
    for g in groups.values():
        for a in g:
            if a.role != "w":
                continue
            for b in g:
                if b.tag == a.tag:
                    continue
                if all(abs(EXACT.subtract(x, y)) <= TOL for x, y in zip(a.gaps, b.gaps)):
                    flagged.add(a.line)
                    flagged.add(b.line)
    return flagged


def window(others, t0, lo, hi, before):
    """Return 1, 0 or None (unknown) for a cue-type window [lo, hi]."""
    for o in others:
        if o.start < before and any(lo <= k <= hi for k in o.clicks):
            return 1
    for o in others:
        if EXACT.subtract(t0, SIXTY) <= o.start < before and not o.end_known and o.last < hi:
            return None
    return 0


def mean_ici(r):
    return NUM.divide(sum(r.gaps, Decimal(0)), Decimal(r.n - 1))


def evaluate(rows, flagged):
    bytag = collections.defaultdict(list)
    for r in rows:
        bytag[r.tag].append(r)
    out = []
    for tag, trs in bytag.items():
        wear = [r for r in trs if r.role == "w"]
        others = [r for r in trs if r.role != "w"]
        for r in wear:
            t0 = r.start
            res = {"row": r, "reason": None}
            out.append(res)
            if r.n > 40 or any(g <= 0 for g in r.gaps):
                res["reason"] = REASONS[0]; continue
            if r.n < 3:
                res["reason"] = REASONS[1]; continue
            if r.line in flagged:
                res["reason"] = REASONS[2]; continue
            lo60 = EXACT.subtract(t0, SIXTY)
            if any(w is not r and lo60 <= w.start < t0 and (not w.end_known or w.last > t0)
                   for w in wear):
                res["reason"] = REASONS[3]; continue
            bases = [w for w in wear if w is not r and w.n == r.n and w.end_known
                     and lo60 <= w.last <= t0]
            if not bases:
                res["reason"] = REASONS[4]; continue
            base = max(bases, key=lambda w: (w.last, w.start, w.line))
            cue = window(others, t0, EXACT.subtract(t0, HALF), t0, t0)
            pt = EXACT.subtract(t0, THREE)
            plac = window(others, t0, EXACT.subtract(t0, THREE_HALF), pt, pt)
            if cue is None or plac is None:
                res["reason"] = REASONS[5]; continue
            lo35 = EXACT.subtract(t0, THREE_HALF)
            hist = {base.line}
            for o in trs:
                if base.start <= o.start < t0:
                    hist.add(o.line)
                if lo60 <= o.start < t0 and any(lo35 <= k <= t0 for k in o.clicks):
                    hist.add(o.line)
            if hist & flagged:
                res["reason"] = REASONS[6]; continue
            res["reason"] = REASONS[7]
            # post hoc: a qualifying series whose second click is marked by t0
            lo5 = EXACT.subtract(t0, HALF)
            cue2 = int(any(o.start < t0 and any(lo5 <= k <= t0 for k in o.clicks)
                           and len(o.clicks) >= 2 and o.clicks[1] <= t0 for o in others))
            res.update(cue=cue, plac=plac, base=base, cue2=cue2,
                       y=NUM.subtract(NUM.ln(mean_ici(r)), NUM.ln(mean_ici(base))))
    return out


# ---------- closed-form models ----------

def mean(v):
    return NUM.divide(sum(v, Decimal(0)), Decimal(len(v))) if v else None


def fit(model, train):
    """Return a predictor function (or None if undefined) and coefficient dict."""
    if model == "M0":
        a = mean([c["y"] for c in train])
        return (lambda c: a), {"a": a}
    if model in ("M1", "Mp"):
        k = "cue" if model == "M1" else "plac"
        m0 = mean([c["y"] for c in train if c[k] == 0])
        m1 = mean([c["y"] for c in train if c[k] == 1])
        if m0 is None or m1 is None:
            return None, {"b": None}
        return (lambda c: m1 if c[k] == 1 else m0), {"a": m0, "b": m1 - m0}
    # M2: y = a + g*plac + b*cue, normal equations via Cramer's rule
    N = Decimal(len(train))
    Sp = Decimal(sum(c["plac"] for c in train))
    Sc = Decimal(sum(c["cue"] for c in train))
    Spc = Decimal(sum(c["plac"] * c["cue"] for c in train))
    Sy = sum((c["y"] for c in train), Decimal(0))
    Spy = sum((c["y"] for c in train if c["plac"]), Decimal(0))
    Scy = sum((c["y"] for c in train if c["cue"]), Decimal(0))
    A = [[N, Sp, Sc], [Sp, Sp, Spc], [Sc, Spc, Sc]]
    rhs = [Sy, Spy, Scy]

    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    with decimal.localcontext(NUM):
        D = det(A)
        if D == 0:
            return None, {"b": None}
        sol = []
        for j in range(3):
            Mj = [[rhs[i] if jj == j else A[i][jj] for jj in range(3)] for i in range(3)]
            sol.append(det(Mj) / D)
    a, g, b = sol
    return (lambda c: a + g * c["plac"] + b * c["cue"]), {"a": a, "g": g, "b": b}


def lodo(cases, models=("M0", "M1", "Mp", "M2")):
    dates = sorted({c["date"] for c in cases})
    sq = {m: {} for m in models}   # model -> date -> list of squared errors
    foldb = {}
    with decimal.localcontext(NUM):
        for d in dates:
            train = [c for c in cases if c["date"] != d]
            test = [c for c in cases if c["date"] == d]
            for m in models:
                pred, coef = fit(m, train)
                if m == "M1":
                    foldb[d] = coef["b"]
                if pred is None:
                    sq[m][d] = None
                    continue
                sq[m][d] = [(c["y"] - pred(c)) ** 2 for c in test]
        mse = {}
        for m in models:
            if any(v is None for v in sq[m].values()):
                mse[m] = None
                continue
            allv = [e for v in sq[m].values() for e in v]
            mse[m] = sum(allv, Decimal(0)) / len(allv)
    return mse, sq, foldb


def gain(mse, x, y):
    if mse[x] is None or mse[y] is None:
        return None
    return NUM.subtract(mse[y], mse[x])


def fmt(v, nd=12):
    return "undefined" if v is None else f"{float(v):+.{nd}f}"


# ---------- post hoc sensitivities (added after the review of #435) ----------

def med(v):
    v = sorted(v)
    k = len(v)
    return v[k // 2] if k % 2 else NUM.divide(v[k // 2 - 1] + v[k // 2], Decimal(2))


def miss_flags(c):
    t, b = c["tg"], c["bg"]
    m = max(t) >= MISS_R * med(b)
    p = any(x >= MISS_R * y or y >= MISS_R * x for x, y in zip(t, b))
    return m, p


def summary(label, cases):
    """Deterministic part of a variant: Delta, all-date b, M0/M1 held-out MSE, gain."""
    yc = mean([c["y"] for c in cases if c["cue"] == 1])
    yn = mean([c["y"] for c in cases if c["cue"] == 0])
    mse, _, foldb = lodo(cases, ("M0", "M1"))
    pos = sum(1 for b in foldb.values() if b is not None and b > 0)
    print(f"  {label}: n {len(cases)}, cue {sum(c['cue'] for c in cases)}, "
          f"Delta {fmt(NUM.subtract(yc, yn), 6)}, M0 {fmt(mse['M0'], 8)}, M1 {fmt(mse['M1'], 8)}, "
          f"gain {fmt(gain(mse, 'M1', 'M0'), 9)}, folds b>0 {pos}/{len(foldb)}")


def missed_click_check(cases):
    print("post hoc missed-click screens:")
    fl = [miss_flags(c) for c in cases]
    for k, name in enumerate(("median", "pairwise")):
        print(f"  {name} flags cue {sum(f[k] for f, c in zip(fl, cases) if c['cue'])}, "
              f"other {sum(f[k] for f, c in zip(fl, cases) if not c['cue'])}")
    summary("drop median-screen cases", [c for c, f in zip(cases, fl) if not f[0]])
    summary("drop pairwise-screen cases", [c for c, f in zip(cases, fl) if not f[1]])


def recovery_check(ddir, cases):
    print("post hoc gap recovery (#388 rule):")
    rows, _ = load(ddir, recover=True)
    res = evaluate(rows, dup_flags(rows))
    tot = collections.Counter(x["reason"] for x in res)
    print("  " + ", ".join(f"{k} {tot[k]}" for k in REASONS))
    old = {c["line"]: c for c in cases}
    rec = []
    for x in res:
        if x["reason"] == "retained":
            r = x["row"]
            rec.append({"tag": r.tag, "line": r.line, "date": r.date, "cue": x["cue"],
                        "plac": x["plac"], "y": x["y"], "base_line": x["base"].line})
    new = {c["line"]: c for c in rec}
    changed = sum(1 for l in old if l in new and any(old[l][k] != new[l][k]
                                                     for k in ("cue", "plac", "y", "base_line")))
    added = [c for c in rec if c["line"] not in old]
    print(f"  lost {sum(1 for l in old if l not in new)}, changed {changed}, added {len(added)} "
          f"({sum(c['cue'] for c in added)} cue, sw061b {sum(c['tag'] == 'sw061b' for c in added)})")
    summary("recovered gaps", rec)


def main(argv):
    args = list(argv[1:])
    cases_file = None
    if "--cases" in args:
        i = args.index("--cases")
        cases_file = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1:
        raise SystemExit(__doc__)
    rows, tagdate = load(args[0])
    flagged = dup_flags(rows)
    res = evaluate(rows, flagged)
    res0 = evaluate(rows, set())

    print(f"rows {len(rows)}; flagged duplicate rows {len(flagged)}")
    tags = sorted({r["row"].tag for r in res} | set(tagdate))
    short = ["end?", "<3", "dupT", "calling", "nobase", "cue?", "dupH", "kept"]
    print("tag      date        cand " + " ".join(f"{s:>7}" for s in short) + "     cue")
    tot = collections.Counter()
    totc = 0
    for tag in tags:
        sub = [x for x in res if x["row"].tag == tag]
        c = collections.Counter(x["reason"] for x in sub)
        assert sum(c.values()) == len(sub)
        ncue = sum(1 for x in sub if x["reason"] == "retained" and x["cue"] == 1)
        tot.update(c)
        totc += ncue
        print(f"{tag:8} {tagdate.get(tag, '?'):10} {len(sub):5} "
              + " ".join(f"{c[k]:7d}" for k in REASONS) + f" {ncue:7d}")
    print(f"{'total':8} {'':10} {sum(tot.values()):5} "
          + " ".join(f"{tot[k]:7d}" for k in REASONS) + f" {totc:7d}")
    print("reconciled:", sum(tot.values()) == len(res))

    kept0 = {x["row"].line for x in res0 if x["reason"] == "retained"}
    kept = {x["row"].line for x in res if x["reason"] == "retained"}
    removed = kept0 - kept
    rc = collections.Counter(x["reason"] for x in res if x["row"].line in removed)
    print(f"removed by duplicate rule: {len(removed)} "
          f"(target {rc['duplicate in target']}, history {rc['duplicate in history']}, "
          f"other {len(removed) - rc['duplicate in target'] - rc['duplicate in history']}); "
          f"kept with flags but not without: {len(kept - kept0)}")

    cases = []
    for x in res:
        if x["reason"] == "retained":
            r = x["row"]
            cases.append({"tag": r.tag, "line": r.line, "start": r.start, "date": r.date,
                          "n": r.n, "cue": x["cue"], "plac": x["plac"],
                          "base_line": x["base"].line, "y": x["y"],
                          "tg": r.gaps, "bg": x["base"].gaps, "cue2": x["cue2"]})
    cases.sort(key=lambda c: (c["tag"], c["start"], c["line"]))
    ncue = sum(c["cue"] for c in cases)
    print(f"retained n {len(cases)}; cue n {ncue}; plac n {sum(c['plac'] for c in cases)}; "
          f"cue&plac {sum(c['cue'] * c['plac'] for c in cases)}; dates {len({c['date'] for c in cases})}")

    yc = mean([c["y"] for c in cases if c["cue"] == 1])
    yn = mean([c["y"] for c in cases if c["cue"] == 0])
    delta = None if yc is None or yn is None else NUM.subtract(yc, yn)
    print(f"Delta = {fmt(delta)} ({float(NUM.exp(delta) - 1) * 100:+.3f}% in mean ICI ratio)"
          if delta is not None else "Delta undefined")
    _, c1 = fit("M1", cases)
    _, c2 = fit("M2", cases)
    print(f"all-date M1 b = {fmt(c1['b'])}")
    print(f"all-date M2 b = {fmt(c2['b'])}  g = {fmt(c2.get('g'))}  a = {fmt(c2.get('a'))}")

    mse, sq, foldb = lodo(cases)
    print("per-fold M1 b:")
    for d in sorted(foldb):
        print(f"  {d} {fmt(foldb[d])}")
    for m in ("M0", "M1", "Mp", "M2"):
        print(f"held-out MSE {m} = {fmt(mse[m], 15)}")
    print(f"gain(M1 over M0) = {fmt(gain(mse, 'M1', 'M0'), 15)}")
    print(f"gain(M2 over Mp) = {fmt(gain(mse, 'M2', 'Mp'), 15)}")
    print("per-date gain(M1 over M0): date n cue gain")
    with decimal.localcontext(NUM):
        for d in sorted(sq["M0"]):
            e0, e1 = sq["M0"][d], sq["M1"][d]
            nd = len(e0)
            nc = sum(c["cue"] for c in cases if c["date"] == d)
            g = None if e1 is None else (sum(e0, Decimal(0)) - sum(e1, Decimal(0))) / nd
            print(f"  {d} {nd:4d} {nc:4d} {fmt(g, 15)}")

    tc = collections.Counter(c["tag"] for c in cases if c["cue"] == 1)
    if tc:
        top = max(tc.values())
        toptags = sorted(t for t, k in tc.items() if k == top)
        domtag = toptags[0]
        if len(toptags) > 1:
            print(f"warning: dominant-tag tie {toptags}; using {domtag}")
        domdate = tagdate[domtag]
        rest = [c for c in cases if c["date"] != domdate]
        mse5, _, _ = lodo(rest, ("M0", "M1"))
        _, c5 = fit("M1", rest)
        print(f"G5: dominant tag {domtag} ({top} of {ncue} cue cases, "
              f"{100 * top / ncue:.1f}%), drop date {domdate}: n {len(rest)}, "
              f"cue n {sum(c['cue'] for c in rest)}, "
              f"gain(M1 over M0) = {fmt(gain(mse5, 'M1', 'M0'), 15)}, b = {fmt(c5['b'])}")

    missed_click_check(cases)
    print("post hoc recognition (second click of a qualifying series marked by t0):")
    for name, sel in (("cue and second click", lambda c: c["cue"] and c["cue2"]),
                      ("cue, first click only", lambda c: c["cue"] and not c["cue2"]),
                      ("no cue", lambda c: not c["cue"])):
        v = [c["y"] for c in cases if sel(c)]
        print(f"  {name}: {len(v)}, mean y {fmt(mean(v), 6)}")
    summary("cue2 vs all other targets", [dict(c, cue=c["cue2"]) for c in cases])
    recovery_check(args[0], cases)

    if cases_file:
        with open(cases_file, "w", encoding="utf-8", newline="") as fh:
            fh.write("tag\tline\tdate\tn\tcue\tplac\tbase_line\ty\n")
            for c in cases:
                y = c["y"].quantize(Decimal("1e-12"), context=NUM)
                fh.write(f"{c['tag']}\t{c['line']}\t{c['date']}\t{c['n']}\t{c['cue']}\t"
                         f"{c['plac']}\t{c['base_line']}\t{y}\n")
        print(f"wrote {len(cases)} cases to {cases_file}")


if __name__ == "__main__":
    main(sys.argv)
