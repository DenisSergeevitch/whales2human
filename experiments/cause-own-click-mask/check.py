"""Independent recount of the verdict numbers of score.py, written separately from plan.md (csv module, no shared code).

python3 -I experiments/cause-own-click-mask/check.py --csv PATH --out experiments/cause-own-click-mask/check.txt
"""
import argparse, csv, bisect, random
from collections import defaultdict

MON = {"מרץ": 3, "מאי": 5}


def day(s):
    a, b, c = s.split("-")
    m = MON[b] if b in MON else int(b)
    return "%s-%02d-%s" % (c, m, a)


def near(x, arr):
    j = bisect.bisect_left(arr, x)
    best = 9.0
    if j < len(arr):
        best = min(best, abs(arr[j] - x))
    if j > 0:
        best = min(best, abs(arr[j - 1] - x))
    return best


def hit(clk, arr, sh=0.0, w=0.020):
    return any(near(t + sh, arr) <= w for t in clk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = []
    with open(a.csv, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Focal"] == "":
                continue
            n = min(int(float(r["nClicks"])), 41)
            t = [float(r["TsTo"])]
            for i in range(1, n):
                t.append(t[-1] + float(r["ICI%d" % i]))
            rows.append(dict(rec=r["REC"], tag=r["Tag"], date=day(r["Date"]), focal=float(r["Focal"]),
                             typ=r["guy_coda_type"], t=t, start=float(r["TsTo"])))
    byrec = defaultdict(list)
    for r in rows:
        byrec[r["rec"]].append(r)
    shifts = [s / 1000 for s in range(-100, 101) if abs(s) >= 25]
    cases = []
    for rec in sorted(byrec):
        L = byrec[rec]
        W = [r for r in L if r["focal"] == 1]
        O = [r for r in L if r["focal"] == 0]
        allw = sorted(x for r in W for x in r["t"])
        for o in O:
            ov = [w for w in W if o["t"][0] < w["t"][-1] and o["t"][-1] > w["t"][0]]
            if not ov:
                continue
            w = max(ov, key=lambda z: z["t"][0])
            C = hit(o["t"], allw)
            ph = sum(hit(o["t"], allw, s) for s in shifts) / len(shifts)
            end = max(o["t"][-1], w["t"][-1])
            nx = sorted((z for z in W if z["start"] > end and z["start"] <= o["t"][-1] + 10), key=lambda z: z["start"])
            ntyp = nx[0]["typ"] if nx else None
            pool = [z["typ"] for z in rows if z["tag"] == o["tag"] and z["focal"] == 0 and z["typ"] != w["typ"]
                    and (z["rec"] != rec or abs(z["start"] - o["start"]) > 600)]
            dec = (sum(p == ntyp for p in pool) / len(pool)) if (ntyp is not None and pool) else None
            cases.append(dict(date=o["date"], C=int(C), ph=ph, s=min(int(ph / 0.2), 4), n=len(o["t"]),
                              prior=int(o["typ"] == w["typ"]), ntyp=ntyp, otyp=o["typ"], dec=dec,
                              ofirst=int(o["t"][0] < w["t"][0])))
    out = []
    P = lambda *x: out.append(" ".join(str(v) for v in x))
    P("cases", len(cases), "C=1", sum(c["C"] for c in cases), "sum p_hat %.2f" % sum(c["ph"] for c in cases))
    P("R %.3f" % (sum(c["C"] for c in cases) / sum(c["ph"] for c in cases)))

    def mh(cs, key):
        num = den = 0.0
        for k in range(5):
            g1 = [c[key] for c in cs if c["s"] == k and c["C"] == 1]
            g0 = [c[key] for c in cs if c["s"] == k and c["C"] == 0]
            if g1 and g0:
                wt = len(g1) * len(g0) / (len(g1) + len(g0))
                num += wt * (sum(g1) / len(g1) - sum(g0) / len(g0))
                den += wt
        return num / den

    def permp(cs, key, B=2000, seed=11):
        rnd = random.Random(seed)
        obs = mh(cs, key)
        blocks = defaultdict(list)
        for i, c in enumerate(cs):
            blocks[(c["s"], c["date"])].append(i)
        cnt = 0
        for _ in range(B):
            cc = [dict(c) for c in cs]
            for k in sorted(blocks):
                idx = blocks[k]
                lab = [cs[i]["C"] for i in idx]
                rnd.shuffle(lab)
                for i, l in zip(idx, lab):
                    cc[i]["C"] = l
            cnt += abs(mh(cc, key)) >= abs(obs)
        return obs, (cnt + 1) / (B + 1)

    for key in ("n", "prior"):
        obs, p = permp(cases, key)
        P("A2 %s stratified diff %+.4f perm p %.4f" % (key, obs, p))
    el = [dict(c, Y=int(c["ntyp"] == c["otyp"])) for c in cases if c["prior"] == 0 and c["ntyp"] is not None]
    P("eligible with next", len(el), "abstain", sum(1 for c in cases if c["prior"] == 0 and c["ntyp"] is None))
    y1 = [c["Y"] for c in el if c["C"] == 1]; y0 = [c["Y"] for c in el if c["C"] == 0]
    P("Y C=1 %d/%d C=0 %d/%d" % (sum(y1), len(y1), sum(y0), len(y0)))
    P("RD %+.4f" % mh(el, "Y"))
    ed = [c for c in el if c["dec"] is not None]
    E = sum(c["Y"] for c in ed) / len(ed) - sum(c["dec"] for c in ed) / len(ed)
    P("E %+.4f n %d" % (E, len(ed)))
    # date bootstrap SE of RD
    rnd = random.Random(5)
    dates = sorted({c["date"] for c in el})
    byd = defaultdict(list)
    for c in el:
        byd[c["date"]].append(c)
    vals = []
    for _ in range(2000):
        samp = [c for d in (rnd.choice(dates) for _ in dates) for c in byd[d]]
        try:
            vals.append(mh(samp, "Y"))
        except ZeroDivisionError:
            pass
    m = sum(vals) / len(vals)
    se = (sum((v - m) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
    P("SE %.4f MDE %.4f -> %s" % (se, 2.8 * se, "too weak" if E < 2.8 * se else "room"))
    pl = [c for c in cases if c["ofirst"] == 0]
    P("placebo n %d RD %+.4f" % (len(pl), mh(pl, "prior")))
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
