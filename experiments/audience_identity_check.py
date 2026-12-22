"""Independent re-implementation of experiments/audience-identity-plan.md.

Written from the plan text only (own parser, selection loop and solver).
Standard library only. Usage:
    python3 -I experiments/audience_identity_check.py INPUT_DIR [--cases FILE] [--reach S]

--reach S is a post hoc sensitivity added after review (not in the plan):
an unknown-end wearer row counts as "wearer already calling" only while
t0 - its first click <= S seconds (the repository's REACH = 10 s).
--recover is a post hoc sensitivity added after review (not in the plan):
when a zero or negative value sits among the first nClicks-1 stored
intervals, use the first nClicks-1 strictly positive stored intervals
instead, provided there are that many and they add up to Duration
(within 1e-9 s). Otherwise the row keeps an unknown end.
"""
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

S01 = "S01/DominicaCodas.csv"
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
TARGET = "1+1+3"
W60, W120 = Decimal(60), Decimal(120)
TOL = Decimal("0.002")
REASONS = ["not EC1 tag", "duplicate in target", "wearer already calling",
           "no recent own coda", "feature unknown", "duplicate in history",
           "retained"]
M0_COLS = ["own_prev", "own_frac", "oth_log", "oth_frac"]
M1_COLS = M0_COLS + ["voices"]


def verify(root):
    sums = Path(__file__).with_name("audience-identity.sha256").read_text().split("\n")
    for line in sums:
        if not line.strip():
            continue
        want, name = line.split()
        got = hashlib.sha256((root / name).read_bytes()).hexdigest()
        if got != want:
            sys.exit(f"refusing {name}: sha256 {got} != {want}")


def iso_date(s):
    s = s.strip().replace("/", "-")
    d, m, y = s.split("-")
    return f"{int(y):04d}-{int(m):02d}-{int(d):02d}"


def recovered(n, stored, duration):
    """Positive-interval recovery for one row, or None (see --recover)."""
    if n > 40:
        return None
    head = stored[:n - 1]
    if all(x and Decimal(x) > 0 for x in head):
        return None
    pos = [x for x in stored if x and Decimal(x) > 0][:n - 1]
    if len(pos) < n - 1:
        return None
    if abs(sum((Decimal(x) for x in pos), Decimal(0)) - Decimal(duration)) > Decimal("1e-9"):
        return None
    return pos


def load(root, recover=False):
    s01 = {}
    with open(root / S01, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            s01[int(Decimal(r["codaNUM2018"]))] = (iso_date(r["Date"]), r["Clan"].strip())
    rows = []
    with open(root / S19A, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        for r in rd:
            n = int(Decimal(r["nClicks"]))
            stored = [r[f"ICI{k}"].strip() for k in range(1, 41)]
            ngap = min(n - 1, 40)
            fixed = recovered(n, stored, r["Duration"].strip()) if recover else None
            if fixed is not None:
                stored = fixed + [""] * (40 - len(fixed))
                RECOVERED.append(rd.line_num)
            gaps, known = [], (n <= 40)
            for k in range(ngap):
                g = Decimal(stored[k]) if stored[k] else None
                if g is None or g <= 0:
                    known = False
                    break
                gaps.append(g)
            t0 = Decimal(r["TsTo"])
            last = t0 + sum(gaps, Decimal(0))
            assert last - t0 <= W60, "row lasts more than 60 s"
            cn = r["codaNUM2018"].strip()
            rows.append(dict(
                line=rd.line_num, tag=r["Tag"], t0=t0, n=n,
                cmp=[Decimal(x) if x else None for x in stored[:ngap]],
                known=known, last=last, wearer=(r["Focal"].strip() == "1.0"),
                whale=r["Whale"].strip(), y=int(r["guy_coda_type"].strip() == TARGET),
                sec=r["REC"].strip().partition("_")[0],
                key=int(Decimal(cn)) if cn else None))
    return s01, rows


RECOVERED = []


def tag_meta(s01, rows):
    dates, clans = defaultdict(Counter), defaultdict(Counter)
    for r in rows:
        if r["key"] in s01:
            d, c = s01[r["key"]]
            dates[r["tag"]][d] += 1
            clans[r["tag"]][c] += 1
    meta = {}
    for tag in {r["tag"] for r in rows}:
        d = dates[tag].most_common()
        c = clans[tag].most_common()
        for name, lst in (("date", d), ("clan", c)):
            if len(lst) > 1 and lst[0][1] == lst[1][1]:
                print(f"WARNING: tie in most common {name} for {tag}: {lst[:3]}")
        meta[tag] = (d[0][0] if d else None, c[0][0] if c else None)
    return meta


def flag_duplicates(rows, meta):
    by = defaultdict(list)
    for i, r in enumerate(rows):
        d = meta[r["tag"]][0]
        if d is not None:
            by[(d, r["n"])].append(i)
    flags = set()
    for idx in by.values():
        for a in idx:
            if not rows[a]["wearer"]:
                continue
            for b in idx:
                ra, rb = rows[a], rows[b]
                if ra["tag"] == rb["tag"]:
                    continue
                if any(x is None or y is None or abs(x - y) > TOL
                       for x, y in zip(ra["cmp"], rb["cmp"])):
                    continue
                flags.add(a)
                flags.add(b)
    return flags


def still_calling(o, t0, reach):
    """Plan step 3 for one earlier wearer row o."""
    if not o["known"]:
        return reach is None or t0 - o["t0"] <= reach
    return o["last"] > t0


def select(rows, meta, flags, use_flags=True, reach=None):
    """Return list of (row index, reason, features-or-None) for every candidate."""
    tags = defaultdict(list)
    for i, r in enumerate(rows):
        tags[r["tag"]].append(i)
    out = []
    for tag, idx in tags.items():
        for i in idx:
            tgt = rows[i]
            if not tgt["wearer"]:
                continue
            t0 = tgt["t0"]
            lo60, lo120 = t0 - W60, t0 - W120
            others = [rows[j] | {"j": j} for j in idx if j != i]
            reason = None
            if meta[tag][1] != "EC1":
                reason = REASONS[0]
            elif use_flags and i in flags:
                reason = REASONS[1]
            elif any(o["wearer"] and o["t0"] < t0 and still_calling(o, t0, reach)
                     for o in others):
                reason = REASONS[2]
            elif not any(o["wearer"] and o["known"] and lo60 <= o["last"] <= t0
                         for o in others):
                reason = REASONS[3]
            elif any(lo120 <= o["t0"] < t0 and not o["known"] and o["last"] < t0
                     for o in others):
                reason = REASONS[4]
            elif use_flags and any(lo120 <= o["t0"] < t0 and o["j"] in flags
                                   for o in others):
                reason = REASONS[5]
            if reason:
                out.append((i, reason, None))
                continue
            fin = [o for o in others if o["known"] and o["last"] <= t0]
            own_all = [o for o in fin if o["wearer"]]
            prev = max(own_all, key=lambda o: o["last"])
            own = [o for o in own_all if o["last"] >= lo60]
            oth = [o for o in fin if not o["wearer"] and o["last"] >= lo60]
            feats = dict(
                own_prev=prev["y"],
                own_frac=sum(o["y"] for o in own) / len(own),
                oth_log=math.log(1 + len(oth)),
                oth_frac=(sum(o["y"] for o in oth) / len(oth)) if oth else 0.0,
                voices=min(3, len({o["whale"] for o in oth})))
            out.append((i, REASONS[6], feats))
    return out


# ---------- ridge logistic via Newton + Cholesky ----------

def cholesky_solve(A, b):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if s <= 0:
                    raise ArithmeticError("matrix not positive definite")
                L[i][i] = math.sqrt(s)
            else:
                L[i][j] = s / L[j][j]
    z = [0.0] * n
    for i in range(n):
        z[i] = (b[i] - sum(L[i][k] * z[k] for k in range(i))) / L[i][i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (z[i] - sum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def standardiser(X):
    k = len(X[0])
    mu = [sum(r[c] for r in X) / len(X) for c in range(k)]
    sd = [math.sqrt(sum((r[c] - mu[c]) ** 2 for r in X) / len(X)) for c in range(k)]

    def apply(R):
        return [[1.0] + [((r[c] - mu[c]) / sd[c]) if sd[c] > 0 else 0.0
                         for c in range(k)] for r in R]
    return apply


def fit(Z, y, lam=1.0, tol=1e-12):
    p = len(Z[0])
    beta = [0.0] * p
    for _ in range(200):
        H = [[lam if (a == b and a > 0) else 0.0 for b in range(p)] for a in range(p)]
        g = [lam * beta[a] if a > 0 else 0.0 for a in range(p)]
        for z, yi in zip(Z, y):
            pi = sigmoid(sum(bj * zj for bj, zj in zip(beta, z)))
            w = pi * (1 - pi)
            for a in range(p):
                g[a] += (pi - yi) * z[a]
                wa = w * z[a]
                for b in range(a + 1):
                    H[a][b] += wa * z[b]
        for a in range(p):
            for b in range(a):
                H[b][a] = H[a][b]
        step = cholesky_solve(H, g)
        beta = [bj - sj for bj, sj in zip(beta, step)]
        if max(abs(s) for s in step) < tol:
            return beta
    raise RuntimeError("Newton did not converge")


def logloss(beta, Z, y):
    out = []
    for z, yi in zip(Z, y):
        pi = sigmoid(sum(b * v for b, v in zip(beta, z)))
        out.append(-math.log(pi) if yi else -math.log(1 - pi))
    return out


def lodo(cases, cols):
    """Return per-case held-out losses (aligned to cases) and per-fold coefficients."""
    dates = sorted({c["date"] for c in cases})
    loss = [None] * len(cases)
    coefs = {}
    for d in dates:
        tr = [c for c in cases if c["date"] != d]
        te_i = [k for k, c in enumerate(cases) if c["date"] == d]
        st = standardiser([[c[x] for x in cols] for c in tr])
        beta = fit(st([[c[x] for x in cols] for c in tr]), [c["y"] for c in tr])
        coefs[d] = beta
        ll = logloss(beta, st([[cases[k][x] for x in cols] for k in te_i]),
                     [cases[k]["y"] for k in te_i])
        for k, v in zip(te_i, ll):
            loss[k] = v
    return loss, coefs


def all_fit(cases, cols):
    st = standardiser([[c[x] for x in cols] for c in cases])
    Z = st([[c[x] for x in cols] for c in cases])
    return fit(Z, [c["y"] for c in cases]), Z


def evaluate(cases, label):
    l0, _ = lodo(cases, M0_COLS)
    l1, c1 = lodo(cases, M1_COLS)
    m0, m1 = sum(l0) / len(l0), sum(l1) / len(l1)
    b1, _ = all_fit(cases, M1_COLS)
    print(f"\n== {label}: {len(cases)} cases, {len({c['date'] for c in cases})} dates")
    print("all-date M1 coefficients (standardised): " +
          ", ".join(f"{n}={b:.10f}" for n, b in zip(["intercept"] + M1_COLS, b1)))
    print(f"held-out log loss M0 = {m0:.10f}")
    print(f"held-out log loss M1 = {m1:.10f}")
    print(f"gain = {m0 - m1:.10f}")
    print("date        n  n_v>=2  voices_coef_fold   gain_date")
    for d in sorted(c1):
        k = [i for i, c in enumerate(cases) if c["date"] == d]
        g = sum(l0[i] - l1[i] for i in k) / len(k)
        nv = sum(cases[i]["voices"] >= 2 for i in k)
        print(f"{d} {len(k):4d} {nv:6d}  {c1[d][-1]:16.10f}  {g:12.10f}")
    return m0 - m1, b1


def selftest():
    """REACH bound: unknown end blocks within reach of its first click, not after."""
    unk = dict(known=False, t0=Decimal(0), last=Decimal(1))
    assert still_calling(unk, Decimal(500), None)
    assert still_calling(unk, Decimal(10), Decimal(10))
    assert not still_calling(unk, Decimal("10.001"), Decimal(10))
    kn = dict(known=True, t0=Decimal(0), last=Decimal(2))
    assert still_calling(kn, Decimal("1.5"), Decimal(10))
    assert not still_calling(kn, Decimal(2), None)
    z = ["0.2", "0", "0.3", "0.1"] + ["0"] * 36
    assert recovered(4, z, "0.6") == ["0.2", "0.3", "0.1"]
    assert recovered(4, z, "0.7") is None and recovered(5, z, "0.6") is None
    assert recovered(3, ["0.2", "0.3"] + ["0"] * 38, "9") is None


def main(argv):
    args = argv[1:]
    cases_file = None
    if "--cases" in args:
        k = args.index("--cases")
        cases_file = args[k + 1]
        del args[k:k + 2]
    recover = "--recover" in args
    if recover:
        args.remove("--recover")
    reach = None
    if "--reach" in args:
        k = args.index("--reach")
        reach = Decimal(args[k + 1])
        del args[k:k + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    selftest()
    root = Path(args[0])
    verify(root)
    s01, rows = load(root, recover)
    if recover:
        print(f"POST HOC SENSITIVITY: {len(RECOVERED)} rows recovered from zero gaps "
              f"(file lines {RECOVERED}); still unknown end: "
              f"{[r['line'] for r in rows if not r['known']]}")
    meta = tag_meta(s01, rows)
    flags = flag_duplicates(rows, meta)
    if reach is not None:
        print(f"POST HOC SENSITIVITY: unknown wearer ends bounded at first click + {reach} s")
    sel = select(rows, meta, flags, reach=reach)
    sel_nf = select(rows, meta, flags, use_flags=False, reach=reach)

    print("tag     date        clan  " + "  ".join(f"{r[:12]:>12}" for r in REASONS)
          + "  candidates")
    table = defaultdict(Counter)
    for i, reason, _ in sel:
        table[rows[i]["tag"]][reason] += 1
    for tag in sorted(table):
        d, c = meta[tag]
        tot = sum(table[tag].values())
        assert tot == sum(table[tag][r] for r in REASONS)
        print(f"{tag:7s} {str(d):11s} {str(c):5s} "
              + "  ".join(f"{table[tag][r]:12d}" for r in REASONS) + f"  {tot:10d}")
    allc = Counter(r for _, r, _ in sel)
    print("TOTAL                     " + "  ".join(f"{allc[r]:12d}" for r in REASONS)
          + f"  {len(sel):10d}")
    print(f"candidates={len(sel)} wearer rows={sum(r['wearer'] for r in rows)}; "
          f"duplicate-flagged rows={len(flags)} "
          f"(wearer {sum(rows[i]['wearer'] for i in flags)})")
    kept = {i for i, r, _ in sel if r == "retained"}
    kept_nf = {i for i, r, _ in sel_nf if r == "retained"}
    print(f"cases removed by the duplicate rule: {len(kept_nf - kept)}"
          f" (retained only with flags: {len(kept - kept_nf)})")

    cases = []
    for i, reason, f in sel:
        if f is None:
            continue
        r = rows[i]
        cases.append(dict(tag=r["tag"], line=r["line"], t0=r["t0"],
                          date=meta[r["tag"]][0], y=r["y"], **f))
    cases.sort(key=lambda c: (c["tag"], c["line"]))
    vc = Counter(c["voices"] for c in cases)
    print(f"retained cases: {len(cases)}; y=1: {sum(c['y'] for c in cases)}; voices "
          + ", ".join(f"{v}:{vc[v]}" for v in range(4)))
    for d in sorted({c["date"] for c in cases}):
        cs = [c for c in cases if c["date"] == d]
        print(f"  {d} n={len(cs)} 1+1+3 rate by voices: " + ", ".join(
            f"{v}:{sum(c['y'] for c in cs if c['voices'] == v)}/"
            f"{sum(c['voices'] == v for c in cs)}" for v in range(4)))

    gain, b1 = evaluate(cases, "all dates")

    v2 = Counter(c["tag"] for c in cases if c["voices"] >= 2)
    dom = max(sorted(v2), key=lambda t: v2[t])
    ddate = meta[dom][0]
    print(f"\ndominant tag {dom} ({v2[dom]} of {sum(v2.values())} voices>=2 cases,"
          f" share {v2[dom] / sum(v2.values()):.4f}); dropping date {ddate}"
          f" (tags {sorted({c['tag'] for c in cases if c['date'] == ddate})})")
    g4_gain, g4_b = evaluate([c for c in cases if c["date"] != ddate], "G4 without dominant date")
    print(f"G4: gain={g4_gain:.10f} voices coef={g4_b[-1]:.10f}")

    b0, Z0 = all_fit(cases, M0_COLS)
    p0 = [sigmoid(sum(b * z for b, z in zip(b0, zz))) for zz in Z0]
    vs = [c["voices"] for c in cases]
    mu = sum(vs) / len(vs)
    sd = math.sqrt(sum((v - mu) ** 2 for v in vs) / len(vs))
    v = [(x - mu) / sd if sd > 0 else 0.0 for x in vs]
    res = [c["y"] - p for c, p in zip(cases, p0)]
    S = sum(a * b for a, b in zip(res, v))
    print(f"\nG3 score statistic S = {S:.10f}")
    # rotation null: own seed, so p is only indicative vs the reference scorer
    by_tag = defaultdict(list)
    for k in sorted(range(len(cases)), key=lambda k: (cases[k]["tag"], cases[k]["t0"])):
        by_tag[cases[k]["tag"]].append(k)
    rng = random.Random(20261221)
    nsh, ge = 10000, 0
    for _ in range(nsh):
        s = 0.0
        for idx in by_tag.values():
            o = rng.randrange(len(idx))
            vv = [v[k] for k in idx]
            vv = vv[o:] + vv[:o]
            s += sum(res[k] * x for k, x in zip(idx, vv))
        ge += s >= S
    print(f"rotation p (10000 shuffles, own seed) = {(1 + ge) / (1 + nsh):.4f}")

    review5(rows, cases)

    if cases_file:
        with open(cases_file, "w", newline="\n") as f:
            f.write("tag\tline\tdate\tvoices\town_prev\town_frac\toth_log\toth_frac\ty\n")
            for c in cases:
                f.write(f"{c['tag']}\t{c['line']}\t{c['date']}\t{c['voices']}\t"
                        f"{c['own_prev']}\t{c['own_frac']:.12f}\t{c['oth_log']:.12f}\t"
                        f"{c['oth_frac']:.12f}\t{c['y']}\n")
        print(f"wrote {len(cases)} cases to {cases_file}")


def review5(rows, cases):
    """Post hoc (review 5, @siriusfreak), written separately from the
    scorer's version: coverage of zero-voice cases and Mantel-Haenszel
    odds ratios for 2 vs 1 voices."""
    first, last = {}, {}
    for r in rows:
        if not r["wearer"]:
            k = (r["tag"], r["sec"])
            first[k] = min(first.get(k, r["t0"]), r["t0"])
            last[k] = max(last.get(k, r["t0"]), r["t0"])
    sec = {(r["tag"], r["line"]): r["sec"] for r in rows}
    ins = {}
    for c in cases:
        k = (c["tag"], sec[(c["tag"], c["line"])])
        ins[c["line"]] = k in first and first[k] <= c["t0"] <= last[k]
    z = [c for c in cases if c["voices"] == 0]
    print(f"\nPOST HOC (review 5): zero-voice cases outside the other-voice span "
          f"{sum(not ins[c['line']] for c in z)}/{len(z)}; inside the span by voices: " + ", ".join(
              f"{v}:{sum(c['y'] for c in cases if c['voices'] == v and ins[c['line']])}/"
              f"{sum(1 for c in cases if c['voices'] == v and ins[c['line']])}" for v in range(4)))
    pair = [c for c in cases if c["voices"] in (1, 2)]
    cls = lambda c: min(2, int(c["oth_frac"] > 0) + int(c["oth_frac"] == 1))
    for name, key in (("crude", lambda c: ()), ("own_prev", lambda c: (c["own_prev"],)),
                      ("+share", lambda c: (c["own_prev"], cls(c))),
                      ("+date", lambda c: (c["own_prev"], cls(c), c["date"]))):
        groups = defaultdict(list)
        for c in pair:
            groups[key(c)].append(c)
        num = den = 0.0
        for g in groups.values():
            n = len(g)
            a = sum(c["voices"] == 2 and c["y"] == 1 for c in g)
            b = sum(c["voices"] == 2 and c["y"] == 0 for c in g)
            c_ = sum(c["voices"] == 1 and c["y"] == 1 for c in g)
            d = sum(c["voices"] == 1 and c["y"] == 0 for c in g)
            num += a * d / n
            den += b * c_ / n
        print(f"POST HOC (review 5): MH odds ratio 2 vs 1 voices, {name}: {num / den:.4f}")


if __name__ == "__main__":
    main(sys.argv)
