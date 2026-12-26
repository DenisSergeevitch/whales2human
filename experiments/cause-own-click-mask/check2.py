"""POST HOC AFTER REVIEW (26 December 2026): widen the independent recount to every number the verdict and the
page lean on. Written from plan.md with the csv module, sharing no code with score.py.

Covers: A1 ratio + date-bootstrap CI + pass; mark-distance bins; the two shared-mark sensitivities; all six A2
covariates (within stratum x date permutation) plus a DATE-CLUSTERED check of the prior-match gap (whole dates'
C labels are not exchangeable, so: date-bootstrap CI of the stratified difference); outcome RD + CI + one-sided p;
E + CI; MDE; placebo + CI; the found flag; windows 10 and 30 ms; development / later / without 2015-03-02.

python3 -I experiments/cause-own-click-mask/check2.py --csv PATH --out experiments/cause-own-click-mask/check2.txt
"""
import argparse, csv, bisect, math, random
from collections import defaultdict

MON = {"מרץ": 3, "מאי": 5}
SH = [s / 1000 for s in range(-100, 101) if abs(s) >= 25]


def day(s):
    a, b, c = s.split("-")
    return "%s-%02d-%s" % (c, MON[b] if b in MON else int(b), a)


def gap(x, arr):
    j = bisect.bisect_left(arr, x)
    return min(abs(arr[j] - x) if j < len(arr) else 9, abs(arr[j - 1] - x) if j else 9)


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Focal"] == "":
                continue
            n = min(int(float(r["nClicks"])), 41)
            t = [float(r["TsTo"])]
            for i in range(1, n):
                t.append(t[-1] + float(r["ICI%d" % i]))
            rows.append(dict(rec=r["REC"], tag=r["Tag"], date=day(r["Date"]), f=float(r["Focal"]),
                             typ=r["guy_coda_type"], t=t, st=float(r["TsTo"])))
    return rows


def cases(rows, win=0.020, mode="all"):
    def hit(ds):
        return any((d <= win) and (mode != "1-20" or d >= 0.001) for d in ds)
    byrec = defaultdict(list)
    for r in rows:
        byrec[r["rec"]].append(r)
    out, bins_o, bins_e = [], [0] * 5, [0.0] * 5
    edges = [0, .001, .005, .010, .020, .040]

    def binc(ds, acc, wt):
        for d in ds:
            for k in range(5):
                if edges[k] <= d < edges[k + 1]:
                    acc[k] += wt
    for rec in sorted(byrec):
        W = [r for r in byrec[rec] if r["f"] == 1]
        allw = sorted(x for r in W for x in r["t"])
        prevs = sorted(r["st"] for r in W)
        for o in (r for r in byrec[rec] if r["f"] == 0):
            ov = [w for w in W if o["t"][0] < w["t"][-1] and o["t"][-1] > w["t"][0]]
            if not ov:
                continue
            w = max(ov, key=lambda z: z["t"][0])
            ds = [gap(x, allw) for x in o["t"]]
            binc(ds, bins_o, 1)
            ph = 0
            for s in SH:
                dss = [gap(x + s, allw) for x in o["t"]]
                ph += hit(dss)
                binc(dss, bins_e, 1 / len(SH))
            ph /= len(SH)
            end = max(o["t"][-1], w["t"][-1])
            nx = sorted((z for z in W if end < z["st"] <= o["t"][-1] + 10), key=lambda z: z["st"])
            ntyp = nx[0]["typ"] if nx else None
            pool = [z["typ"] for z in rows if z["tag"] == o["tag"] and z["f"] == 0 and z["typ"] != w["typ"]
                    and (z["rec"] != rec or abs(z["st"] - o["st"]) > 600)]
            pv = [p for p in prevs if p < w["st"]]
            out.append(dict(date=o["date"], tag=o["tag"], C=int(hit(ds)), ph=ph, s=min(int(ph / 0.2), 4),
                            n=len(o["t"]), dur=o["t"][-1] - o["t"][0], prior=int(o["typ"] == w["typ"]),
                            ofirst=int(o["t"][0] < w["t"][0]),
                            ltp=math.log(w["st"] - pv[-1]) if pv and w["st"] > pv[-1] else None,
                            later=int(o["date"] >= "2015-04-01"), sub1=int(min(ds) < 0.001),
                            ntyp=ntyp, otyp=o["typ"],
                            dec=(sum(p == ntyp for p in pool) / len(pool)) if (ntyp and pool) else None))
    return out, bins_o, bins_e


def mh(cs, key):
    num = den = 0.0
    for k in range(5):
        a = [c[key] for c in cs if c["s"] == k and c["C"] == 1]
        b = [c[key] for c in cs if c["s"] == k and c["C"] == 0]
        if a and b:
            wt = len(a) * len(b) / (len(a) + len(b))
            num += wt * (sum(a) / len(a) - sum(b) / len(b)); den += wt
    return num / den if den else float("nan")


def boot(cs, fn, B=1000, seed=21):
    rnd = random.Random(seed)
    byd = defaultdict(list)
    for c in cs:
        byd[c["date"]].append(c)
    ds = sorted(byd)
    v = []
    for _ in range(B):
        x = fn([c for d in (rnd.choice(ds) for _ in ds) for c in byd[d]])
        if x == x:
            v.append(x)
    v.sort()
    m = sum(v) / len(v)
    return v[int(.025 * len(v))], v[int(.975 * len(v)) - 1], (sum((a - m) ** 2 for a in v) / (len(v) - 1)) ** .5


def perm(cs, key, side, B=1000, seed=31):
    rnd = random.Random(seed)
    obs = mh(cs, key)
    blk = defaultdict(list)
    for i, c in enumerate(cs):
        blk[(c["s"], c["date"])].append(i)
    cnt = 0
    for _ in range(B):
        lab = [c["C"] for c in cs]
        for k in sorted(blk):
            sub = [lab[i] for i in blk[k]]; rnd.shuffle(sub)
            for i, l in zip(blk[k], sub):
                lab[i] = l
        v = mh([dict(c, C=l) for c, l in zip(cs, lab)], key)
        cnt += (v <= obs) if side == "less" else (abs(v) >= abs(obs))
    return obs, (cnt + 1) / (B + 1)


def run(cs, P, label, bins=None):
    P("\n== %s ==" % label)
    sc, sp = sum(c["C"] for c in cs), sum(c["ph"] for c in cs)
    lo, hi, _ = boot(cs, lambda z: sum(c["C"] for c in z) / sum(c["ph"] for c in z))
    a1 = lo <= 1 <= hi
    P("cases %d C=1 %d sum_p %.2f R %.3f CI %.3f %.3f A1 %s" % (len(cs), sc, sp, sc / sp, lo, hi, a1))
    if bins:
        P("bins obs", bins[0], "exp", [round(x, 1) for x in bins[1]])
    pmin = 1
    for key in ("n", "dur", "prior", "ofirst", "ltp", "later"):
        sub = [c for c in cs if c[key] is not None]
        o, p = perm(sub, key, "two")
        P("A2 %s n=%d diff %+.4f p %.4f" % (key, len(sub), o, p)); pmin = min(pmin, p)
    a2 = pmin >= 0.01
    lo2, hi2, _ = boot(cs, lambda z: mh(z, "prior"))
    P("A2 pass %s ; date-clustered prior gap %+.4f CI %+.4f %+.4f" % (a2, mh(cs, "prior"), lo2, hi2))
    el = [dict(c, Y=int(c["ntyp"] == c["otyp"])) for c in cs if c["prior"] == 0 and c["ntyp"] is not None]
    rd = mh(el, "Y"); lo, hi, se = boot(el, lambda z: mh(z, "Y")); _, p1 = perm(el, "Y", "less")
    ed = [c for c in el if c["dec"] is not None]
    ef = lambda z: sum(c["Y"] for c in z) / len(z) - sum(c["dec"] for c in z) / len(z)
    elo, ehi, _ = boot(ed, ef)
    pl = [c for c in cs if c["ofirst"] == 0]
    plo, phi, _ = boot(pl, lambda z: mh(z, "prior"))
    P("eligible %d RD %+.4f CI %+.4f %+.4f p1 %.4f | E %+.4f CI %+.4f %+.4f | MDE %.4f %s | placebo %+.4f CI %+.4f %+.4f"
      % (len(el), rd, lo, hi, p1, ef(ed), elo, ehi, 2.8 * se, "too weak" if ef(ed) < 2.8 * se else "room",
         mh(pl, "prior"), plo, phi))
    P("found passes: %s" % (a1 and a2 and hi < 0 and p1 <= 0.05 and plo <= 0 <= phi))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--csv", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = load(a.csv)
    out = ["POST HOC AFTER REVIEW: widened independent recount (1,000 draws each; seeds differ from score.py)"]
    P = lambda *x: out.append(" ".join(str(v) for v in x))
    cs, bo, be = cases(rows)
    run(cs, P, "primary 20 ms", (bo, be))
    run([c for c in cs if c["later"] == 0], P, "development dates")
    run([c for c in cs if c["later"] == 1], P, "later dates")
    run([c for c in cs if c["date"] != "2015-03-02"], P, "without 2015-03-02")
    run([c for c in cs if c["sub1"] == 0], P, "drop cases with a mark under 1 ms")
    run(cases(rows, mode="1-20")[0], P, "C counts only 1-20 ms")
    run(cases(rows, win=0.010)[0], P, "window 10 ms")
    run(cases(rows, win=0.030)[0], P, "window 30 ms")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
