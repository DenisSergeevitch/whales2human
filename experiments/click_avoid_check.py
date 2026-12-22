"""Independent checker for experiments/click-avoid-plan.md.

Written from the plan text only (not from the scorer). Standard library only.
Usage: python3 -I experiments/click_avoid_check.py DATA_DIR --cases OUT.tsv [--posthoc]
--posthoc also reruns the selection with rule 5 from the observed prefix
(post hoc, review of #451).

Resolved ambiguities (see also the report):
- S01 Date strings appear as dd/mm/yyyy and dd-mm-yyyy; both map to ISO.
  Tag date = most common ISO date among its joined rows (ties: earliest).
- Gaps used by a row: ICI1.. up to min(n-1, 40), stopping before the first
  non-positive or blank gap.  Duplicate/echo comparisons need equal nClicks,
  equal number of used gaps, and every used gap within 2 ms (exact).
- Echo flags mark only the non-wearer row.
- "Removed by the duplicate rule" = retained when duplicate flags are ignored
  (echo flags still applied), excluded when they are applied.
- G4 dominant tag ties: alphabetically first tag.
"""
import argparse, csv, hashlib, math, os, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr

HIST = Fr(10)
W = Fr(1, 40)
TOL = Fr(2, 1000)
ECHO_START = Fr(1)
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
REASONS = ["wearer clicks unknown", "duplicate in target", "duplicate in history",
           "echo in history", "second wearer row running", "other clicks unknown"]


def check_hashes(d):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "click-avoid.sha256"), encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            want, rel = line.split(None, 1)
            with open(os.path.join(d, rel.strip()), "rb") as g:
                got = hashlib.sha256(g.read()).hexdigest()
            if got != want:
                sys.exit(f"hash mismatch for {rel.strip()}: {got}")


def iso(s):
    s = s.strip().replace("-", "/")
    dd, mm, yy = s.split("/")
    return f"{int(yy):04d}-{int(mm):02d}-{int(dd):02d}"


class Row:
    pass


def load(d):
    with open(os.path.join(d, S01), encoding="utf-8-sig", newline="") as f:
        num2date = {r["codaNUM2018"].strip(): iso(r["Date"]) for r in csv.DictReader(f)}
    rows, tagdates = [], defaultdict(Counter)
    with open(os.path.join(d, S19A), encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            w = Row()
            w.line, w.tag, w.focal = i + 2, r["Tag"], r["Focal"].strip()
            w.n = int(Fr(r["nClicks"]))
            w.start = Fr(r["TsTo"])
            gaps, unknown = [], w.n > 40
            for j in range(1, min(w.n - 1, 40) + 1):
                s = r[f"ICI{j}"].strip()
                g = Fr(s) if s else Fr(0)
                if g <= 0:
                    unknown = True
                    break
                gaps.append(g)
            w.gaps, w.unknown = gaps, unknown
            w.raw = [Fr(r[f"ICI{j}"].strip() or "0") for j in range(1, min(w.n - 1, 40) + 1)]
            c = [w.start]
            for g in gaps:
                c.append(c[-1] + g)
            w.clicks = c
            w.wearer, w.nonwearer = w.focal == "1.0", w.focal == "0.0"
            w.dup = w.echo = False
            dt = num2date.get(r["codaNUM2018"].strip())
            if dt is not None:
                tagdates[w.tag][dt] += 1
            rows.append(w)
    tdate = {t: min(c.items(), key=lambda kv: (-kv[1], kv[0]))[0] for t, c in tagdates.items()}
    for w in rows:
        w.date = tdate.get(w.tag)
        if not w.unknown:
            assert w.clicks[-1] - w.start < HIST, ("coda lasts >= 10 s", w.line)
    return rows, tdate


def same_gaps(a, b):
    return (a.n == b.n and len(a.gaps) == len(b.gaps)
            and all(abs(p - q) <= TOL for p, q in zip(a.gaps, b.gaps)))


def flag(rows):
    by = defaultdict(list)
    for w in rows:
        by[(w.date, w.n, len(w.gaps))].append(w)
    for (dt, _, _), grp in by.items():
        if dt is None:
            continue
        for a in grp:
            if not a.wearer:
                continue
            for b in grp:
                if b.tag != a.tag and same_gaps(a, b):
                    a.dup = b.dup = True
    bytag = defaultdict(list)
    for w in rows:
        bytag[w.tag].append(w)
    for grp in bytag.values():
        for a in grp:
            if a.wearer:
                for b in grp:
                    if b.nonwearer and abs(a.start - b.start) <= ECHO_START and same_gaps(a, b):
                        b.echo = True
    return bytag


def running_prefix(b, t0):
    """Post hoc (review of #451): rule 5 from b's clicks at or before t0 only.
    Running if those clicks are not all known, if only one is at or before
    t0, or if repeating the last observed gap puts the next click after t0."""
    if b.unknown and b.clicks[-1] < t0:
        return True
    o = [v for v in b.clicks if v <= t0]
    return len(o) == 1 or o[-1] + (o[-1] - o[-2]) > t0


def evaluate(a, k, tagrows, use_dup=True, prefix=False):
    """Return (reason or None, feature dict). prefix=True: post hoc rule 5."""
    t0 = a.clicks[k] if k < len(a.clicks) else None
    if a.unknown:
        return REASONS[0], None
    hist = [b for b in tagrows if t0 - HIST <= b.start <= t0]
    if use_dup and a.dup:
        return REASONS[1], None
    if use_dup and any(b.dup for b in hist if b is not a):
        return REASONS[2], None
    if any(b.echo for b in hist):
        return REASONS[3], None
    if any(b.wearer and b is not a and (running_prefix(b, t0) if prefix else
                                        (b.unknown or b.clicks[-1] >= t0)) for b in hist):
        return REASONS[4], None
    if any(b.nonwearer and b.unknown and b.clicks[-1] < t0 for b in hist):
        return REASONS[5], None
    c = a.clicks
    fw = c[k] + (c[k] - c[k - 1])
    best = brow = None
    for b in sorted(hist, key=lambda r: r.line):
        if not b.nonwearer:
            continue
        o = [v for v in b.clicks if v <= t0]
        if len(o) < 2:
            continue
        fo = o[-1] + (o[-1] - o[-2])
        if fo <= t0:
            continue
        if best is None or abs(fo - fw) < abs(best - fw):
            best, brow = fo, b
    e = c[k + 1] - fw
    y = min(Fr(40), max(Fr(-40), 1000 * e))
    if best is None:
        delta, near, other = None, Fr(0), 0
    else:
        delta, other = best - fw, 1
        near = max(Fr(0), 1 - abs(delta) / W)
    sgn = 0 if delta is None or delta == 0 else (1 if delta > 0 else -1)
    x = -sgn * near
    g1 = c[k] - c[k - 1]
    f = dict(lg=math.log(g1), dr=math.log(g1 / (c[k - 1] - c[k - 2])) if k >= 2 else 0.0,
             first=1 if k == 1 else 0, lk=math.log(k), other=other,
             near=float(near), x=float(x), y=float(y), row=a, cue=brow, t0=t0)
    return None, f


# ---------- ridge solver ----------
def cholesky_solve(A, b):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][m] * L[j][m] for m in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    z = [0.0] * n
    for i in range(n):
        z[i] = (b[i] - sum(L[i][m] * z[m] for m in range(i))) / L[i][i]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (z[i] - sum(L[m][i] * out[m] for m in range(i + 1, n))) / L[i][i]
    return out


def fit(train, cols):
    stats = []
    for c in cols:
        v = [o[c] for o in train]
        mu = sum(v) / len(v)
        sd = math.sqrt(sum((q - mu) ** 2 for q in v) / len(v))
        stats.append((mu, sd))

    def design(o):
        return [1.0] + [0.0 if sd == 0 else (o[c] - mu) / sd for c, (mu, sd) in zip(cols, stats)]
    X = [design(o) for o in train]
    p = len(cols) + 1
    A = [[sum(r[i] * r[j] for r in X) + (1.0 if i == j and i > 0 else 0.0) for j in range(p)]
         for i in range(p)]
    bv = [sum(r[i] * o["y"] for r, o in zip(X, train)) for i in range(p)]
    beta = cholesky_solve(A, bv)
    return beta, lambda o: sum(bi * zi for bi, zi in zip(beta, design(o)))


M0 = ["lg", "dr", "first", "lk", "other", "near"]
M1 = M0 + ["x"]


def lodo(opps):
    dates = sorted({o["date"] for o in opps})
    sq = {0: 0.0, 1: 0.0}
    per, xco = {}, {}
    for dt in dates:
        tr = [o for o in opps if o["date"] != dt]
        te = [o for o in opps if o["date"] == dt]
        e = {}
        for m, cols in ((0, M0), (1, M1)):
            beta, pred = fit(tr, cols)
            e[m] = sum((o["y"] - pred(o)) ** 2 for o in te)
            sq[m] += e[m]
            if m == 1:
                xco[dt] = beta[-1]
        per[dt] = ((e[0] - e[1]) / len(te), len(te), sum(1 for o in te if o["near"] > 0))
    mse0, mse1 = sq[0] / len(opps), sq[1] / len(opps)
    return mse0, mse1, per, xco


def fmt(v):
    s = f"{float(v):.12f}"
    return "0.000000000000" if s == "-0.000000000000" else s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--cases", required=True)
    ap.add_argument("--posthoc", action="store_true",
                    help="also print the post hoc leverage checks added at review")
    args = ap.parse_args()
    check_hashes(args.data)
    rows, tdate = load(args.data)
    bytag = flag(rows)
    counts = defaultdict(Counter)
    opps, small, removed, removed_near = [], 0, 0, 0
    for a in rows:
        if not a.wearer:
            continue
        if a.n < 3:
            small += 1
            continue
        for k in range(1, a.n - 1):
            counts[a.tag]["candidates"] += 1
            why, f = evaluate(a, k, bytag[a.tag])
            if why is None:
                counts[a.tag]["retained"] += 1
                f.update(tag=a.tag, line=a.line, k=k, date=a.date)
                opps.append(f)
                if f["near"] > 0:
                    counts[a.tag]["near>0"] += 1
                continue
            counts[a.tag][why] += 1
            if why in REASONS[1:3]:
                why2, f2 = evaluate(a, k, bytag[a.tag], use_dup=False)
                if why2 is None:
                    removed += 1
                    removed_near += f2["near"] > 0
    assert all(o["date"] is not None for o in opps)

    print(f"wearer rows with n<3 (no candidates): {small}")
    hdr = ["candidates"] + REASONS + ["retained", "near>0"]
    print("tag\tdate\t" + "\t".join(hdr) + "\tcheck")
    tot = Counter()
    for t in sorted(counts):
        c = counts[t]
        tot.update(c)
        ok = c["candidates"] == sum(c[r] for r in REASONS) + c["retained"]
        print(f"{t}\t{tdate.get(t)}\t" + "\t".join(str(c[h]) for h in hdr) + f"\t{'ok' if ok else 'FAIL'}")
    ok = tot["candidates"] == sum(tot[r] for r in REASONS) + tot["retained"]
    print("TOTAL\t-\t" + "\t".join(str(tot[h]) for h in hdr) + f"\t{'ok' if ok else 'FAIL'}")
    print(f"duplicate-flagged rows: {sum(w.dup for w in rows)}; echo-flagged rows: {sum(w.echo for w in rows)}")
    print(f"opportunities removed by duplicate rule: {removed} (near>0: {removed_near})")
    nnear = sum(1 for o in opps if o["near"] > 0)
    codas = len({(o["tag"], o["line"]) for o in opps})
    print(f"retained: {len(opps)}; near>0: {nnear}; wearer codas with retained opp: {codas}")
    for name, sel in (("x>0", lambda o: o["x"] > 0), ("x<0", lambda o: o["x"] < 0)):
        v = [o["y"] for o in opps if sel(o)]
        print(f"mean clipped y on {name}: n={len(v)} mean={sum(v) / len(v) if v else float('nan'):.9f}")

    mse0, mse1, per, xco = lodo(opps)
    print(f"LODO MSE M0 = {mse0:.10f}\nLODO MSE M1 = {mse1:.10f}\ngain = {mse0 - mse1:.10f}")
    print("date\tn\tnear>0\tgain\tfold_x_coef")
    for dt in sorted(per):
        g, n, nn = per[dt]
        print(f"{dt}\t{n}\t{nn}\t{g:.10f}\t{xco[dt]:.9f}")
    beta1, _ = fit(opps, M1)
    print("all-date M1 coefficients (standardised): " +
          ", ".join(f"{c}={b:.9f}" for c, b in zip(["intercept"] + M1, beta1)))
    _, pred0 = fit(opps, M0)
    S = sum((o["y"] - pred0(o)) * o["x"] for o in opps)
    print(f"S = {S:.9f}")

    nearby = Counter(o["tag"] for o in opps if o["near"] > 0)
    dom = min(nearby, key=lambda t: (-nearby[t], t))
    ddate = tdate[dom]
    rest = [o for o in opps if o["date"] != ddate]
    print(f"dominant tag {dom} ({nearby[dom]}/{nnear} near>0 = {nearby[dom] / nnear:.4f}), drop date {ddate}")
    g0, g1, _, _ = lodo(rest)
    bR, _ = fit(rest, M1)
    print(f"G4: n={len(rest)} MSE0={g0:.10f} MSE1={g1:.10f} gain={g0 - g1:.10f} x_coef={bR[-1]:.9f}")

    if args.posthoc:
        posthoc(opps, ddate)
        prefix_check(rows, bytag, opps)

    with open(args.cases, "w", encoding="utf-8", newline="") as f:
        f.write("tag\tline\tk\tdate\tlg\tdr\tfirst\tlk\tother\tnear\tx\ty\n")
        for o in sorted(opps, key=lambda o: (o["tag"], o["line"], o["k"])):
            f.write("\t".join([o["tag"], str(o["line"]), str(o["k"]), o["date"],
                               fmt(o["lg"]), fmt(o["dr"]), str(o["first"]), fmt(o["lk"]),
                               str(o["other"]), fmt(o["near"]), fmt(o["x"]), fmt(o["y"])]) + "\n")


# ---------- post hoc leverage checks (added at review of #451, not in the plan) ----------
MS = Fr(1, 1000)


def n_shared(o):
    """Cue-row clicks at or before t0 within 1 ms of a wearer click at or before t0."""
    mine = [v for v in o["row"].clicks if v <= o["t0"]]
    return sum(1 for v in o["cue"].clicks if v <= o["t0"] and any(abs(v - m) <= MS for m in mine))


def posthoc(opps, ddate):
    def show(label, sub):
        m0, m1, per, xco = lodo(sub)
        b, _ = fit(sub, M1)
        print(f"{label}: n={len(sub)} near>0={sum(o['near'] > 0 for o in sub)} MSE0={m0:.6f} "
              f"MSE1={m1:.6f} gain={m0 - m1:+.6f} x_coef={b[-1]:+.6f} "
              f"folds>0={sum(v > 0 for v in xco.values())}/{len(xco)}")

    p3 = [o for o in opps if not (o["near"] > 0 and n_shared(o) >= 2)]
    base = [o for o in p3 if o["date"] != ddate]
    print("post hoc (not in plan)")
    show(f"P3 shared clicks removed, {ddate} dropped", base)
    show("  minus near cases of S19A line 2605",
         [o for o in base if not (o["row"].line == 2605 and o["near"] > 0)])
    show("  minus whole wearer coda 2605", [o for o in base if o["row"].line != 2605])
    tiny = lambda w: any(g <= MS for g in w.raw)
    scr = lambda sub: [o for o in sub if not tiny(o["row"]) and not (o["cue"] and tiny(o["cue"]))]
    show("  minus cases whose wearer or cue row has a stored gap <= 1 ms", scr(base))
    show("all retained, stored gap <= 1 ms screen only", scr(opps))



def prefix_check(rows, bytag, opps):
    """Post hoc (review of #451): reselect with rule 5 from the observed prefix."""
    why = Counter()
    new = []
    for a in rows:
        if not a.wearer or a.n < 3:
            continue
        for k in range(1, a.n - 1):
            r, f = evaluate(a, k, bytag[a.tag], prefix=True)
            why[r or "retained"] += 1
            if r is None:
                f.update(tag=a.tag, line=a.line, k=k, date=a.date)
                new.append(f)
    print("prefix rule 5: " + "; ".join(f"{r} {why[r]}" for r in REASONS + ["retained"]))
    key = lambda o: (o["line"], o["k"])
    old = {key(o): o for o in opps}
    cols = ["lg", "dr", "first", "lk", "other", "near", "x", "y"]
    same = sum(1 for o in new if key(o) in old and all(old[key(o)][c] == o[c] for c in cols))
    print(f"prefix rule 5: retained {len(new)} (frozen {len(opps)}), identical {same}")
    m0, m1, _, xco = lodo(new)
    b, _ = fit(new, M1)
    _, pred0 = fit(new, M0)
    S = sum((o["y"] - pred0(o)) * o["x"] for o in new)
    nearby = Counter(o["tag"] for o in new if o["near"] > 0)
    dom = min(nearby, key=lambda t: (-nearby[t], t))
    ddate = next(o["date"] for o in new if o["tag"] == dom)
    rest = [o for o in new if o["date"] != ddate]
    g0, g1, _, _ = lodo(rest)
    bR, _ = fit(rest, M1)
    print(f"prefix rule 5: MSE0={m0:.10f} MSE1={m1:.10f} gain={m0 - m1:.10f} x_coef={b[-1]:.9f} "
          f"folds>0={sum(v > 0 for v in xco.values())}/{len(xco)} S={S:.9f}; without {dom} date: "
          f"gain={g0 - g1:.10f} x_coef={bR[-1]:.9f}")


if __name__ == "__main__":
    main()
