"""Independent check of experiments/shared-overlap-plan.md (standard library only).

Usage: python3 -I experiments/shared_overlap_check.py INPUT_DIR [--cases FILE]
"""
import csv, hashlib, os, random, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S01 = "S01/DominicaCodas.csv"
TOL2 = Fr(2, 1000)


def check_hashes(d):
    for ln in open(os.path.join(HERE, "shared-overlap.sha256")):
        if not ln.strip():
            continue
        h, p = ln.split()
        got = hashlib.sha256(open(os.path.join(d, p), "rb").read()).hexdigest()
        if got != h:
            sys.exit(f"hash mismatch for {p}")
    print("hashes OK")


def iso(s):
    a = s.strip().replace("/", "-").split("-")
    return f"{int(a[2]):04d}-{int(a[1]):02d}-{int(a[0]):02d}"


def load(d):
    dates = {}
    with open(os.path.join(d, S01), newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["codaNUM2018"].strip() and r["Date"].strip():
                dates[r["codaNUM2018"].strip()] = iso(r["Date"])
    rows = []
    with open(os.path.join(d, S19A), newline="", encoding="utf-8-sig") as f:
        rd = csv.reader(f)
        hdr = next(rd)
        ix = {h: i for i, h in enumerate(hdr)}
        prev = rd.line_num
        for rec in rd:
            line = prev + 1
            prev = rd.line_num
            g = lambda k: rec[ix[k]].strip()
            n = int(Fr(g("nClicks")))
            start = Fr(g("TsTo"))
            stored = []
            for i in range(1, min(n - 1, 40) + 1):
                s = g(f"ICI{i}")
                stored.append(Fr(s) if s else None)
            clicks = [start]
            for v in stored:
                if v is None or v <= 0:
                    break
                clicks.append(clicks[-1] + v)
            complete = n <= 40 and len(clicks) == n
            rows.append(dict(line=line, tag=g("Tag"), focal=g("Focal"), n=n, start=start,
                             stored=stored, clicks=clicks, complete=complete,
                             reach=clicks[-1], code=g("codaNUM2018"), bout=g("Bout")))
    bytag = defaultdict(list)
    for r in rows:
        bytag[r["tag"]].append(r)
    tagdate = {}
    for t, rs in bytag.items():
        c = Counter(dates[r["code"]] for r in rs if r["code"] in dates)
        tagdate[t] = c.most_common(1)[0][0] if c else None
    for r in rows:
        r["date"] = tagdate[r["tag"]]
    return rows, bytag


def same_icis(a, b):
    if a["n"] != b["n"] or len(a["stored"]) != len(b["stored"]):
        return False
    for x, y in zip(a["stored"], b["stored"]):
        if x is None or y is None or abs(x - y) > TOL2:
            return False
    return True


def dup_flags(rows):
    grp = defaultdict(list)
    for r in rows:
        if r["date"] is not None:
            grp[(r["date"], r["n"])].append(r)
    flagged = set()
    for rs in grp.values():
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                if a["tag"] != b["tag"] and ("1.0" in (a["focal"], b["focal"])) and same_icis(a, b):
                    flagged.add(a["line"]); flagged.add(b["line"])
    return flagged


def shared_counts(bytag, tol_max):
    """For each other-voice row: list over nearby wearer rows of sorted per-click min distances."""
    out = {}
    for t, rs in bytag.items():
        wear = [r for r in rs if r["focal"] == "1.0"]
        for b in rs:
            if b["focal"] != "0.0":
                continue
            lst = []
            for a in wear:
                if a["reach"] < b["start"] - tol_max or a["start"] > b["reach"] + tol_max:
                    continue
                ds = sorted(min(abs(x - y) for y in a["clicks"]) for x in b["clicks"])
                lst.append(ds)
            out[b["line"]] = lst
    return out


def is_shared(dists, tol, k):
    return any(len(ds) >= k and ds[k - 1] <= tol for ds in dists)


def echo_flags(bytag):
    out = set()
    for t, rs in bytag.items():
        wear = [r for r in rs if r["focal"] == "1.0"]
        for b in rs:
            if b["focal"] == "0.0" and any(abs(a["start"] - b["start"]) <= 1 and same_icis(a, b) for a in wear):
                out.add(b["line"])
    return out


def union(iv):
    iv = sorted(x for x in iv if x[1] >= x[0])
    out = []
    for s, e in iv:
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(x) for x in out]


def clip(iv, lo, hi):
    return [(max(s, lo), min(e, hi)) for s, e in iv if min(e, hi) >= max(s, lo)]


def subtract(A, B):
    out = []
    for s, e in A:
        cur = s
        for bs, be in B:
            if be < cur or bs > e:
                continue
            if bs > cur:
                out.append((cur, bs))
            cur = max(cur, be)
            if cur >= e:
                break
        if cur < e:
            out.append((cur, e))
    return [x for x in out if x[1] > x[0]]


def meas(iv):
    return sum((e - s for s, e in iv), Fr(0))


def meas_in(iv, lo, hi):
    return sum((min(e, hi) - max(s, lo) for s, e in iv if min(e, hi) > max(s, lo)), Fr(0))


def inside(iv, x):
    return any(s <= x <= e for s, e in iv)


def clusters(rs, G, bout):
    order = sorted(rs, key=lambda r: (r["start"], r["line"]))
    cl = []
    if bout:
        idx = {}
        for r in order:
            if r["bout"] not in idx:
                idx[r["bout"]] = len(cl); cl.append([])
            cl[idx[r["bout"]]].append(r)
    else:
        reach = None
        for r in order:
            if cl and r["start"] <= reach + G:
                cl[-1].append(r); reach = max(reach, r["reach"])
            else:
                cl.append([r]); reach = r["reach"]
    return cl


REASONS = ["focal unknown", "duplicate flag", "short cluster", "no wearer coda in cluster",
           "onset in blocked time", "retained"]


def analyse(rows, bytag, flagged, dists, echo, G=Fr(30), bout=False, tol=Fr(1, 1000), k=2, m=Fr(2)):
    excl = Counter(); cases = []
    for t in sorted(bytag):
        for ci, cl in enumerate(clusters(bytag[t], G, bout)):
            a = min(r["start"] for r in cl); z = max(r["reach"] for r in cl); L = z - a
            W = union(clip([(r["start"], r["clicks"][-1]) for r in cl
                            if r["focal"] == "1.0" and r["complete"] and r["line"] not in flagged], a, z))
            Bl = union(clip([(r["start"], r["clicks"][-1] if r["complete"] else r["clicks"][-1] + 5) for r in cl
                             if (r["focal"] == "1.0" and (not r["complete"] or r["line"] in flagged))
                             or r["focal"] == ""], a, z))
            R = subtract(W, Bl)
            # post hoc (review of #457, after T-124): first 0.5 s of each retained wearer coda
            Rn = subtract(union(clip([(r["start"], min(r["start"] + Fr(1, 2), r["clicks"][-1])) for r in cl
                                      if r["focal"] == "1.0" and r["complete"] and r["line"] not in flagged],
                                     a, z)), Bl)
            for r in cl:
                if r["focal"] == "1.0":
                    continue
                if r["focal"] == "":
                    why = REASONS[0]
                elif r["line"] in flagged:
                    why = REASONS[1]
                elif L < 10:
                    why = REASONS[2]
                elif meas(R) == 0:
                    why = REASONS[3]
                elif inside(Bl, r["start"]):
                    why = REASONS[4]
                else:
                    why = REASONS[5]
                excl[why] += 1
                if why != REASONS[5]:
                    continue
                u = r["start"] - a
                Rl = [(s - a, e - a) for s, e in R]; Bll = [(s - a, e - a) for s, e in Bl]
                arcs = [(max(c - m, Fr(0)), min(c + m, L)) for c in (u - L, u, u + L)]
                rin = sum((meas_in(Rl, lo, hi) for lo, hi in arcs if hi > lo), Fr(0))
                bin_ = sum((meas_in(Bll, lo, hi) for lo, hi in arcs if hi > lo), Fr(0))
                q = (meas(Rl) - rin) / (L - 2 * m); bq = (meas(Bll) - bin_) / (L - 2 * m)
                assert bq != 1, r["line"]
                e = q / (1 - bq)
                Rnl = [(s - a, e_ - a) for s, e_ in Rn]
                qn = (meas(Rnl) - sum((meas_in(Rnl, lo, hi) for lo, hi in arcs if hi > lo), Fr(0))) / (L - 2 * m)
                sh = is_shared(dists[r["line"]], tol, k)
                cases.append(dict(line=r["line"], tag=t, date=r["date"], cluster=ci, onset=r["start"],
                                  inside=inside(W, r["start"]), e=e, shared=sh, echo=r["line"] in echo,
                                  lo=a, hi=z, R=R, Bl=Bl, near=inside(Rn, r["start"]), en=qn / (1 - bq)))
    return excl, cases


def per_date(cases, drop=None):
    pd = defaultdict(lambda: [0, Fr(0), 0, Fr(0), 0, 0, 0])
    for c in cases:
        if c["date"] == drop:
            continue
        v = pd[c["date"]]
        scr = not (c["shared"] or c["echo"])
        v[0] += c["inside"]; v[1] += c["e"]; v[4] += 1; v[5] += c["shared"]; v[6] += c["echo"]
        if scr:
            v[2] += c["inside"]; v[3] += c["e"]
    return dict(pd)


def point(pd):
    O, E, Os, Es = (sum((v[i] for v in pd.values()), Fr(0)) for i in range(4))
    Ra = O / E if E else None; Rs = Os / Es if Es else None
    Da, Ds = O - E, Os - Es
    F = (Da - Ds) / Da if Da > 0 else None
    return O, E, Os, Es, Ra, Rs, F


def bootstrap(pd, B=10000, seed=20261221):
    if B == 0:
        return None, None, None
    ds = sorted(pd); n = len(ds); vals = [[float(x) for x in pd[d][:4]] for d in ds]
    rng = random.Random(seed); ra, rs, fs = [], [], []
    for _ in range(B):
        O = E = Os = Es = 0.0
        for _ in range(n):
            v = vals[rng.randrange(n)]
            O += v[0]; E += v[1]; Os += v[2]; Es += v[3]
        ra.append(O / E if E else float("inf")); rs.append(Os / Es if Es else float("inf"))
        Da = O - E
        if Da > 0:
            fs.append((Da - (Os - Es)) / Da)
    lo, hi = int(0.025 * B) - 1, int(0.975 * B) - 1
    ra.sort(); rs.sort(); fs.sort()
    ci_f = None
    if B - len(fs) <= 0.05 * B and fs:
        kk = len(fs); ci_f = (fs[max(int(0.025 * kk) - 1, 0)], fs[int(0.975 * kk) - 1])
    return (ra[lo], ra[hi]), (rs[lo], rs[hi]), ci_f


def fmt(x):
    return "undefined" if x is None else f"{float(x):.6f}"


def main():
    a = sys.argv[1:]
    d = a[0]; cases_file = a[a.index("--cases") + 1] if "--cases" in a else None
    check_hashes(d)
    rows, bytag = load(d)
    flagged = dup_flags(rows)
    dists = shared_counts(bytag, Fr(2, 1000))
    echo = echo_flags(bytag)
    excl, cases = analyse(rows, bytag, flagged, dists, echo)
    print("== Exclusions (non-wearer rows) ==")
    for k in REASONS:
        print(f"  {k}: {excl[k]}")
    nonw = sum(1 for r in rows if r["focal"] != "1.0")
    print(f"  total {sum(excl.values())} (non-wearer rows {nonw})")
    w = [r for r in rows if r["focal"] == "1.0"]
    ret = sum(1 for r in w if r["complete"] and r["line"] not in flagged)
    unk = sum(1 for r in w if not r["complete"])
    dupw = sum(1 for r in w if r["complete"] and r["line"] in flagged)
    print(f"== Wearer rows: retained {ret}, unknown end {unk}, duplicate flag {dupw}, total {ret+unk+dupw} (of {len(w)})")
    print(f"== Cross-view flagged rows: {len(flagged)}; other-voice rows removed by it: {excl['duplicate flag']}"
          f" (all flagged other-voice rows: {sum(1 for r in rows if r['focal']=='0.0' and r['line'] in flagged)})")
    nsh = sum(c["shared"] for c in cases); neo = sum(c["echo"] and not c["shared"] for c in cases)
    print(f"== Retained cases {len(cases)}: shared {nsh}, echo-only {neo}, screened {len(cases)-nsh-neo}")
    pd = per_date(cases)
    print("== Per date: date cases shared echo O_all E_all O_scr E_scr")
    for dt in sorted(pd):
        v = pd[dt]
        print(f"  {dt} {v[4]} {v[5]} {v[6]} {v[0]} {float(v[1]):.6f} {v[2]} {float(v[3]):.6f}")
    O, E, Os, Es, Ra, Rs, F = point(pd)
    print(f"== O_all {O}  E_all {float(E):.6f} (exact fraction -> {float(E)!r})")
    print(f"   O_scr {Os}  E_scr {float(Es):.6f} (exact fraction -> {float(Es)!r})")
    print(f"   R_all {fmt(Ra)}  R_scr {fmt(Rs)}  D_all {fmt(O-E)}  D_scr {fmt(Os-Es)}  F {fmt(F)}")
    ca, cs, cf = bootstrap(pd)
    show = lambda c: "unknown" if c is None else f"[{c[0]:.6f}, {c[1]:.6f}]"
    print(f"== Bootstrap (B=10000, {len(pd)} dates): R_all {show(ca)}  R_scr {show(cs)}  F {show(cf)}")
    dom = sorted(pd, key=lambda x: (-pd[x][4], x))[0]
    p2 = point(per_date(cases, drop=dom))
    print(f"== Dominant date {dom} ({pd[dom][4]} cases) dropped: R_all {fmt(p2[4])} R_scr {fmt(p2[5])} F {fmt(p2[6])}")
    if ca is None or cs is None or cf is None:
        v = "inconclusive (interval unknown)"
    elif ca[0] <= 1:
        v = "no reliable excess"
    elif F is not None and F >= 0.5 and cs[0] <= 1 and p2[6] is not None and p2[6] >= 0.5:
        v = "annotation explains (H_dup supported)"
    elif (F is not None and F < 0.5 and cs[0] > 1 and p2[5] is not None and p2[5] > 1
          and p2[6] is not None and p2[6] < 0.5):
        v = "annotation does not explain (H_dup refuted; consistent with real overlap)"
    else:
        v = "inconclusive"
    print(f"== Verdict: {v}")
    print("== Sensitivity (point values): name cases O_all E_all R_all R_scr F")
    for name, kw in [("G=15", dict(G=Fr(15))), ("G=60", dict(G=Fr(60))), ("Bout", dict(bout=True)),
                     ("tol=0.0005", dict(tol=Fr(5, 10000))), ("tol=0.002", dict(tol=Fr(2, 1000))),
                     ("k=1", dict(k=1)), ("m=1", dict(m=Fr(1)))]:
        _, cs2 = analyse(rows, bytag, flagged, dists, echo, **kw)
        p = point(per_date(cs2))
        print(f"  {name}: {len(cs2)} {p[0]} {float(p[1]):.6f} {fmt(p[4])} {fmt(p[5])} {fmt(p[6])}")
    # Post hoc diagnostic added in review of #457 (not in the plan): local time scale.
    print("== Post hoc local window (0.25..w s each side, clipped, no wrap): set w O E dates_O>E/dates")
    _, c1 = analyse(rows, bytag, flagged, dists, echo, k=1)
    for label, cs3 in (("screened", cases), ("k=1 screened", c1)):
        cs3 = [c for c in cs3 if not c["shared"] and not c["echo"]]
        for wd in (Fr(1, 2), Fr(1), Fr(2), Fr(4)):
            O3, E3, byd = 0, Fr(0), defaultdict(lambda: [0, Fr(0)])
            for c in cs3:
                u = c["onset"]
                pieces = [(max(c["lo"], u - wd), u - Fr(1, 4)), (u + Fr(1, 4), min(c["hi"], u + wd))]
                pieces = [(x, y) for x, y in pieces if y > x]
                free = sum((y - x - meas_in(c["Bl"], x, y) for x, y in pieces), Fr(0))
                assert free > 0, c["line"]
                q = sum((meas_in(c["R"], x, y) for x, y in pieces), Fr(0)) / free
                O3 += int(c["inside"]); E3 += q
                byd[c["date"]][0] += int(c["inside"]); byd[c["date"]][1] += q
            up = sum(1 for v in byd.values() if v[0] > v[1])
            print(f"  {label} w={float(wd):g}: {O3} {float(E3):.6f} {up}/{len(byd)}")
    # Post hoc split added in review of #457 after T-124 (not in the plan).
    print("== Post hoc near-start split (first 0.5 s of a wearer coda vs later): set O_near E_near O_later E_later")
    for label, cs4 in (("all", cases), ("screened", [c for c in cases if not c["shared"] and not c["echo"]]),
                       ("k=1 screened", [c for c in c1 if not c["shared"] and not c["echo"]]),
                       (f"drop {dom}", [c for c in cases if c["date"] != dom])):
        on = sum(int(c["near"]) for c in cs4); en = sum((c["en"] for c in cs4), Fr(0))
        oa = sum(int(c["inside"]) for c in cs4); ea = sum((c["e"] for c in cs4), Fr(0))
        print(f"  {label}: {on} {float(en):.6f} {oa - on} {float(ea - en):.6f}")
    if cases_file:
        with open(cases_file, "w") as f:
            f.write("line\ttag\tdate\tcluster\tonset\tinside\te\tshared\techo\n")
            for c in sorted(cases, key=lambda c: c["line"]):
                f.write(f"{c['line']}\t{c['tag']}\t{c['date']}\t{c['cluster']}\t{c['onset']}\t{int(c['inside'])}"
                        f"\t{float(c['e']):.12f}\t{int(c['shared'])}\t{int(c['echo'])}\n")


if __name__ == "__main__":
    main()
