"""Cross-tag copies of S429C wearer clicks, scored by arrival order.

Usage: python3 -I experiments/hear-who-copies/score.py RETAG_CSV CLALL_TXT [--e-mult 2] [--k K]

Implements experiments/hear-who-copies/plan.md (C1-C7). Reads only Tag, TsTo,
Date, nClicks, ICI1..ICI40 from S19A and sss, tag, z from S429C.
Writes clocks.tsv next to this file (only without --e-mult / --k overrides).
"""
import csv, hashlib, sys, os, re
import numpy as np

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CLALL_SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
C = 1500.0
PAIRS = [  # (A, B, role)
    ("sw090a", "sw090b", "dev"),
    ("sw119a", "sw119b", "test"),
    ("sw078a", "sw078c", "test"),
    ("sw078b", "sw078c", "test"),
]
DATE_OF = {"sw090": "2015-03-31", "sw119": "2014-04-29", "sw078": "2015-03-19"}
HEB = {"ינואר": 1, "פברואר": 2, "מרץ": 3, "מרס": 3, "אפריל": 4, "מאי": 5, "יוני": 6,
       "יולי": 7, "אוגוסט": 8, "ספטמבר": 9, "אוקטובר": 10, "נובמבר": 11, "דצמבר": 12}
BLOCK, MINCL, LMAX, WIN, STEP = 30.0, 10, 0.8, 0.002, 0.0005
KGRID = [6, 8, 10, 12]
DECOYS = [97.3, -61.7]


def cltag(t):
    return "sw%s_%s" % (DATE_OF[t[:5]][2:4], t[2:])


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm_date(s):
    s = s.strip()
    m = re.match(r"^(\d{1,2})-(\d{1,2})-(\d{4})$", s)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    for k, v in HEB.items():
        if k in s:
            d = re.findall(r"\d+", s)
            day = int(d[0]); yr = int([x for x in d if len(x) == 4][0])
            return f"{yr}-{v:02d}-{day:02d}"
    return s


def load_retag(p):
    rows = {}
    with open(p, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            n = int(float(r["nClicks"]))
            if n < 3:
                continue
            ici = [float(r[f"ICI{i}"]) for i in range(1, min(n, 41))]  # S19A holds at most 40 ICIs
            rows.setdefault(r["Tag"], []).append((float(r["TsTo"]), n, ici, norm_date(r["Date"])))
    return rows


def coda_clock(ra, rb):
    cand = []
    for (ta, na, ia, da) in ra:
        for (tb, nb, ib, db) in rb:
            if na != nb or da != db:
                continue
            dmax = max(abs(x - y) for x, y in zip(ia, ib))
            if dmax <= 0.002:
                cand.append((ta - tb, dmax, ta, tb))
    if not cand:
        return None
    r = np.round([c[0] for c in cand], 1)
    vals, cnt = np.unique(r, return_counts=True)
    mode = vals[np.argmax(cnt)]
    cand = sorted([c for c in cand if abs(c[0] - mode) <= 5.0], key=lambda c: c[1])
    ua, ub, keep = set(), set(), []
    for c in cand:
        if c[2] in ua or c[3] in ub:
            continue
        ua.add(c[2]); ub.add(c[3]); keep.append(c)
    o = np.array([c[0] for c in keep]); tb = np.array([c[3] for c in keep]); ta = np.array([c[2] for c in keep])
    span = tb.max() - tb.min()
    if span >= 3600 and len(o) >= 3:
        b, a = np.polyfit(tb, o, 1)
        res = o - (a + b * tb)
    else:
        b, a = 0.0, float(np.median(o))
        res = o - a
    sd = float(np.sqrt(np.mean(res ** 2))) if len(o) > 1 else 0.0
    if span >= 3600:
        sd = float(np.std(res, ddof=2))
    return dict(n=len(o), span=span, a=a, b=b, sd=sd, omin=o.min(), omax=o.max(),
                ta0=ta.min(), ta1=ta.max())


def load_clall(p, tags):
    out = {t: ([], []) for t in tags}
    with open(p) as f:
        next(f)
        for line in f:
            parts = line.split()
            tg = parts[2].strip('"')
            if tg in out:
                out[tg][0].append(float(parts[1])); out[tg][1].append(float(parts[3]))
    return {t: (np.array(v[0]), np.array(v[1])) for t, v in out.items()}


def blocks(tA, zA, tBp, zB, shiftB=0.0):
    """Return list of dicts per covered block with n*, L*, matched click sets."""
    tB = tBp + shiftB
    res = []
    lo, hi = max(tA.min(), tB.min()), min(tA.max(), tB.max())
    if hi <= lo:
        return res
    k0, k1 = int(lo // BLOCK), int(hi // BLOCK)
    for k in range(k0, k1 + 1):
        s, e = k * BLOCK, (k + 1) * BLOCK
        ia = np.where((tA >= s) & (tA < e))[0]
        ib_core = np.where((tB >= s) & (tB < e))[0]
        if len(ia) < MINCL or len(ib_core) < MINCL:
            continue
        ib = np.where((tB >= s - LMAX) & (tB < e + LMAX))[0]
        Ls, Ai, Bj = [], [], []
        for i in ia:
            j = ib[np.abs(tA[i] - tB[ib]) <= LMAX]
            if len(j):
                Ls.append(tA[i] - tB[j]); Ai.append(np.full(len(j), i)); Bj.append(j)
        if not Ls:
            nstar, Lstar, ma, mb = 0, np.nan, np.array([], int), np.array([], int)
        else:
            L = np.concatenate(Ls); A = np.concatenate(Ai); B = np.concatenate(Bj)
            order = np.argsort(L); L, A, B = L[order], A[order], B[order]
            best = (0, np.inf, 0, 0)
            starts = np.arange(-LMAX, LMAX - WIN + 1e-12, STEP)
            lefts = np.searchsorted(L, starts, "left")
            rights = np.searchsorted(L, starts + WIN, "right")
            for st, l, r in zip(starts, lefts, rights):
                if r - l < best[0] or r <= l:
                    continue
                n = len(np.unique(A[l:r]))
                med = float(np.median(L[l:r]))
                if n > best[0] or (n == best[0] and abs(med) < abs(best[1])):
                    best = (n, med, l, r)
            nstar, Lstar = best[0], best[1]
            ma = np.unique(A[best[2]:best[3]]); mb = np.unique(B[best[2]:best[3]])
        res.append(dict(k=k, s=s, nA=len(ia), nB=len(ib_core), nstar=nstar, L=Lstar,
                        ma=ma, mb=mb, dz=abs(np.median(zA[ia]) - np.median(zB[ib_core]))))
    return res


def shared(bl, K):
    return [b for b in bl if b["nstar"] >= K and b["nstar"] >= 0.3 * min(b["nA"], b["nB"])]


def bouts(sh):
    out, cur = [], []
    for b in sorted(sh, key=lambda b: b["s"]):
        if cur and b["s"] - (cur[-1]["s"] + BLOCK) > 120:
            out.append(cur); cur = []
        cur.append(b)
    if cur:
        out.append(cur)
    return out


def main():
    args = sys.argv[1:]
    emult = float(args[args.index("--e-mult") + 1]) if "--e-mult" in args else 1.0
    kforce = int(args[args.index("--k") + 1]) if "--k" in args else None
    retag, clall = args[0], args[1]
    for p, ref in ((retag, RETAG_SHA), (clall, CLALL_SHA)):
        h = sha(p); print(os.path.basename(p), "sha256", h, "OK" if h == ref else "MISMATCH")
        if h != ref:
            sys.exit(1)
    rt = load_retag(retag)
    tags = sorted({t for a, b, _ in PAIRS for t in (a, b)})
    cl = load_clall(clall, [cltag(t) for t in tags])
    print(f"e multiplier {emult}")
    clocks = {}
    print("\n# C1 coda clocks (o = TsTo_A - TsTo_B = a + b*TsTo_B)")
    print("pair\tn\tspan_s\ta_s\tb_ppm\tsd_ms\tomin\tomax")
    for a, b, _ in PAIRS:
        ck = coda_clock(rt[a], rt[b]); clocks[(a, b)] = ck
        print(f"{a}/{b}\t{ck['n']}\t{ck['span']:.0f}\t{ck['a']:.4f}\t{ck['b']*1e6:.2f}\t{ck['sd']*1e3:.2f}\t{ck['omin']:.4f}\t{ck['omax']:.4f}")
    if emult == 1.0 and kforce is None:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clocks.tsv"), "w") as f:
            f.write("pair\tdate\tn_matched\tspan_s_on_B\ta_s\tb_ppm\tresid_sd_ms\toffset_min_s\toffset_max_s\tmodel\n")
            for (a, b), ck in clocks.items():
                f.write(f"{a}/{b}\t{DATE_OF[a[:5]]}\t{ck['n']}\t{ck['span']:.0f}\t{ck['a']:.4f}\t{ck['b']*1e6:.3f}\t{ck['sd']*1e3:.3f}\t{ck['omin']:.4f}\t{ck['omax']:.4f}\t{'line' if ck['span']>=3600 else 'constant'}\n")
    data = {}
    for a, b, role in PAIRS:
        ck = clocks[(a, b)]
        tA, zA = cl[cltag(a)]
        tB, zB = cl[cltag(b)]
        tBp = tB + ck["a"] + ck["b"] * tB
        real = blocks(tA, zA, tBp, zB)
        dec = [blocks(tA, zA, tBp, zB, s) for s in DECOYS]
        data[(a, b)] = (real, dec, tA, tB)
    # choose K on dev
    print("\n# K choice on dev (090a/b)")
    real, dec, _, _ = data[("sw090a", "sw090b")]
    K = None
    for k in KGRID:
        nr = len(shared(real, k)); nd = np.mean([len(shared(d, k)) for d in dec])
        rate = nd / nr if nr else np.nan
        print(f"K={k}: real shared {nr}, decoy mean {nd:.1f}, rate {rate:.3f}")
        if K is None and nr and rate <= 0.10:
            K = k
    if K is None:
        K = 12
    if kforce:
        K = kforce
    print("K =", K)
    rng = np.random.default_rng(20261225)
    print("\n# Per pair")
    summary = {}
    for a, b, role in PAIRS:
        real, dec, tA, tB = data[(a, b)]
        ck = clocks[(a, b)]
        cov = real
        sh = shared(real, K)
        nd = np.mean([len(shared(d, K)) for d in dec])
        rows = []
        for blk in sh:
            dist = max(0.0, ck["ta0"] - (blk["s"] + BLOCK), blk["s"] - ck["ta1"])
            e = emult * (0.010 + 3 * ck["sd"] + 10e-6 * dist)
            L = blk["L"]
            cls = "A-first" if L < -e else ("B-first" if L > e else "undecided")
            floor = (blk["dz"] - 10.0) / C - e
            c6 = None if cls == "undecided" else bool(abs(L) >= floor)
            rows.append(dict(blk, e=e, cls=cls, floor=floor, c6=c6))
        nA_cov = sum(b_["nA"] for b_ in cov); nB_cov = sum(b_["nB"] for b_ in cov)
        wrongA = sum(len(r["ma"]) for r in rows if r["cls"] == "B-first")
        wrongB = sum(len(r["mb"]) for r in rows if r["cls"] == "A-first")
        ambA = sum(len(r["ma"]) for r in rows if r["cls"] == "undecided")
        ambB = sum(len(r["mb"]) for r in rows if r["cls"] == "undecided")
        bt = bouts(rows)
        boutsA_later = sum(1 for bo in bt if any(r["cls"] == "B-first" for r in bo))
        boutsB_later = sum(1 for bo in bt if any(r["cls"] == "A-first" for r in bo))
        dec_rows = [r for r in rows if r["cls"] != "undecided"]
        c6pass = sum(1 for r in dec_rows if r["c6"])
        big = [r for r in dec_rows if r["dz"] >= 50]
        bigpass = sum(1 for r in big if r["c6"])
        print(f"\n## {a}/{b} ({role}, {DATE_OF[a[:5]]})")
        print(f"covered blocks {len(cov)}; covered clicks A {nA_cov}, B {nB_cov}")
        print(f"shared blocks {len(sh)} in {len(bt)} bouts; decoy mean {nd:.1f} (rate {nd/len(sh) if sh else float('nan'):.3f})")
        print(f"classes: A-first {sum(r['cls']=='A-first' for r in rows)}, B-first {sum(r['cls']=='B-first' for r in rows)}, undecided {sum(r['cls']=='undecided' for r in rows)}")
        print(f"bouts with A later {boutsA_later}, with B later {boutsB_later}")
        print(f"wrong credits: A {wrongA}/{nA_cov} = {wrongA/max(nA_cov,1):.4f}; B {wrongB}/{nB_cov} = {wrongB/max(nB_cov,1):.4f}")
        print(f"ambiguous (undecided shared): A {ambA}, B {ambB}")
        print(f"C6 depth check: {c6pass}/{len(dec_rows)} decided pass; dz>=50 m: {bigpass}/{len(big)}")
        # bootstrap over bouts for wrong shares
        if bt:
            bs = []
            for _ in range(2000):
                pick = rng.integers(0, len(bt), len(bt))
                wa = sum(len(r["ma"]) for i in pick for r in bt[i] if r["cls"] == "B-first")
                wb = sum(len(r["mb"]) for i in pick for r in bt[i] if r["cls"] == "A-first")
                bs.append((wa / max(nA_cov, 1), wb / max(nB_cov, 1)))
            bs = np.array(bs)
            print(f"bootstrap over bouts 95%: A {np.percentile(bs[:,0],2.5):.4f}-{np.percentile(bs[:,0],97.5):.4f}; B {np.percentile(bs[:,1],2.5):.4f}-{np.percentile(bs[:,1],97.5):.4f}")
        print("blocks: s\tnA\tnB\tn*\tL*_ms\te_ms\tclass\tdz_m\tfloor_ms\tC6")
        for r in rows:
            print(f"  {r['s']:.0f}\t{r['nA']}\t{r['nB']}\t{r['nstar']}\t{r['L']*1e3:+.2f}\t{r['e']*1e3:.1f}\t{r['cls']}\t{r['dz']:.1f}\t{r['floor']*1e3:.1f}\t{r['c6']}")
        summary[(a, b)] = dict(role=role, shared=len(sh), dec=len(dec_rows), decoy=nd / len(sh) if sh else np.nan,
                               wA=wrongA / max(nA_cov, 1), wB=wrongB / max(nB_cov, 1), bA=boutsA_later, bB=boutsB_later,
                               c6=(c6pass, len(dec_rows)), big=(bigpass, len(big)))
    # verdict per held-out date
    print("\n# Verdict (held-out dates)")
    dates = {"2014-04-29": [("sw119a", "sw119b")], "2015-03-19": [("sw078a", "sw078c"), ("sw078b", "sw078c")]}
    ndec = sum(summary[p]["dec"] for ps in dates.values() for p in ps)
    nsh = sum(summary[p]["shared"] for ps in dates.values() for p in ps)
    ndecoy = sum(summary[p]["decoy"] * summary[p]["shared"] for ps in dates.values() for p in ps if summary[p]["shared"])
    print(f"held-out decided blocks {ndec}; shared {nsh}; decoy rate {ndecoy/nsh if nsh else float('nan'):.3f}")
    verdicts = {}
    for d, ps in dates.items():
        # per tag wrong share and later bouts (tag-level: combine pairs on 078c by max)
        fail = any((summary[p]["wA"] > 0.05 and summary[p]["bA"] >= 3) or (summary[p]["wB"] > 0.05 and summary[p]["bB"] >= 3) for p in ps)
        dec_ = sum(summary[p]["dec"] for p in ps); c6p = sum(summary[p]["c6"][0] for p in ps)
        dr = sum(summary[p]["decoy"] * summary[p]["shared"] for p in ps if summary[p]["shared"]) / max(sum(summary[p]["shared"] for p in ps), 1)
        hold = all(summary[p]["wA"] <= 0.02 and summary[p]["wB"] <= 0.02 for p in ps) and dr <= 0.10 and dec_ > 0 and c6p >= 0.9 * dec_
        verdicts[d] = "credits fail" if fail else ("credits hold" if hold else "inconclusive")
        print(f"{d}: {verdicts[d]} (decided {dec_}, C6 pass {c6p}, decoy rate {dr:.3f})")
    if ndec < 5 or (nsh and ndecoy / nsh > 0.20):
        print("OVERALL: insufficient")
    else:
        big = sum(summary[p]["big"][1] for ps in dates.values() for p in ps)
        bigp = sum(summary[p]["big"][0] for ps in dates.values() for p in ps)
        settled = all(v == "credits hold" for v in verdicts.values()) and big >= 10 and bigp >= 0.9 * big
        print("OVERALL:", "; ".join(f"{d} {v}" for d, v in verdicts.items()))
        print(f"Stage 1 settled pass: {settled} (dz>=50 m decided {big}, pass C6 {bigp})")


if __name__ == "__main__":
    main()
