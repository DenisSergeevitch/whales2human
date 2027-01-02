"""POST HOC AFTER THE SECOND REVIEW (26 December 2026): recount of posthoc2.py with separate code.

Cases, strata, bootstrap and planned gates come from check2.py, which shares no code with score.py. Everything else is
written here with the standard library. Covers: both A2 gaps with whole dates resampled, inside single dates and
against the centre of the shuffled values; the outcome the same way; copy excess by collision; the made-up table;
the runs with one tag per date, without disputed wearer credits and without time off the whale.

python3 -I experiments/cause-own-click-mask/check3.py --csv PATH --out experiments/cause-own-click-mask/check3.txt
"""
import argparse, csv, os, random, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check2 as K

mean = lambda x: sum(x) / len(x)


def weighted(cells):
    """cells: list of (values collided, values clean)"""
    num = den = 0.0
    for a, b in cells:
        if a and b:
            w = len(a) * len(b) / (len(a) + len(b))
            num += w * (mean(a) - mean(b)); den += w
    return num / den if den else float("nan")


def single_dates(cs, key):
    g = defaultdict(lambda: ([], []))
    for c in cs:
        g[c["s"], c["date"]][1 - c["C"]].append(c[key])
    return weighted(g.values())


def centred(cs, key, B=10000, seed=77):
    """mean of the shuffled statistic and two-sided p about that mean, labels shuffled inside band x date"""
    rnd, blk = random.Random(seed), defaultdict(list)
    for c in cs:
        blk[c["s"], c["date"]].append((c["C"], c[key]))
    vals = []
    for _ in range(B):
        band = defaultdict(lambda: ([], []))
        for (s, _d), v in sorted(blk.items()):
            y = [q[1] for q in v]
            rnd.shuffle(y)
            for (t, _), x in zip(v, y):
                band[s][1 - t].append(x)
        vals.append(weighted(band.values()))
    m, obs = mean(vals), K.mh(cs, key)
    return m, (sum(abs(v - m) >= abs(obs - m) - 1e-12 for v in vals) + 1) / (B + 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--csv", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = K.load(a.csv)
    cs, _, _ = K.cases(rows)
    out = ["POST HOC AFTER THE SECOND REVIEW: recount of posthoc2.py (own draws, so intervals differ a little)"]
    P = lambda *x: out.append(" ".join(str(v) for v in x))

    # the wearer coda W, the next wearer coda and the distances of every case, in the order of check2.cases
    byrec, info = defaultdict(list), []
    for r in rows:
        byrec[r["rec"]].append(r)
    for rec in sorted(byrec):
        W = [r for r in byrec[rec] if r["f"] == 1]
        allw = sorted(x for r in W for x in r["t"])
        for o in (r for r in byrec[rec] if r["f"] == 0):
            ov = [w for w in W if o["t"][0] < w["t"][-1] and o["t"][-1] > w["t"][0]]
            if ov:
                w = max(ov, key=lambda z: z["st"])
                nx = [z for z in W if max(o["t"][-1], w["t"][-1]) < z["st"] <= o["t"][-1] + 10]
                info.append((o, w, min(nx, key=lambda z: z["st"]) if nx else None,
                             [[K.gap(x + s, allw) for x in o["t"]] for s in [0] + K.SH]))
    assert len(info) == len(cs) and all(i[0]["tag"] == c["tag"] and len(i[0]["t"]) == c["n"] for i, c in zip(info, cs))

    P("\nA and B")
    sets = [("all dates", cs), ("development dates", [c for c in cs if not c["later"]]),
            ("later dates", [c for c in cs if c["later"]]), ("without 2015-03-02", [c for c in cs if c["date"] != "2015-03-02"])]
    for lab, z in sets:
        for key in ("n", "prior"):
            lo, hi, _ = K.boot(z, lambda q: K.mh(q, key))
            lo2, hi2, _ = K.boot(z, lambda q: single_dates(q, key))
            m, p = centred(z, key)
            P("%s: %s planned %+.4f, dates resampled %+.4f to %+.4f; inside single dates %+.4f, %+.4f to %+.4f; centre %+.4f, p about it %.4f"
              % (lab, key, K.mh(z, key), lo, hi, single_dates(z, key), lo2, hi2, m, p))
    el = [dict(c, Y=int(c["ntyp"] == c["otyp"])) for c in cs if not c["prior"] and c["ntyp"] is not None]
    for lab, z in [("all dates", el), ("later dates", [c for c in el if c["later"]]), ("without 2015-03-02", [c for c in el if c["date"] != "2015-03-02"])]:
        m, p = centred(z, "Y")
        P("%s: outcome n=%d planned %+.4f, inside single dates %+.4f, centre %+.4f, p about it %.4f"
          % (lab, len(z), K.mh(z, "Y"), single_dates(z, "Y"), m, p))

    P("\nC")
    ef = lambda z: mean([c["Y"] - c["dec"] for c in z])
    for lab, z in [("all", el), ("after a collision", [c for c in el if c["C"]]), ("after a clean overlap", [c for c in el if not c["C"]])]:
        lo, hi, _ = K.boot(z, ef)
        P("copy excess %s: n=%d %+.5f, %+.4f to %+.4f" % (lab, len(z), ef(z), lo, hi))

    P("\nD")
    lim = [(0, .001), (.001, .005), (.005, .010), (.010, .0200000001)]
    count = lambda ds: [sum(l <= x < h for x in ds) for l, h in lim]
    obs = [sum(v) for v in zip(*(count(i[3][0]) for i in info))]
    exp = [sum(v) / len(K.SH) for v in zip(*(count(d) for i in info for d in i[3][1:]))]
    rate = [0] + [max(0, 1 - o / e) for o, e in zip(obs[1:], exp[1:])]
    P("marks within 20 ms", sum(obs), "against %.1f" % sum(exp))
    rnd, res = random.Random(9), []
    e1 = [mean([any(.001 <= x <= .020 for x in d) for d in i[3][1:]]) for i in info]
    for k in range(1, len(K.SH) + 1):
        C = only = keepC = 0
        keepp = 0.0
        for i, c in zip(info, cs):
            y = []
            for x in i[3][k]:
                b = next((j for j, (l, h) in enumerate(lim) if l <= x < h), None)
                y.append(0.0 if b is not None and rnd.random() < rate[b] else x)
            hit = min(y) <= .020
            C += hit
            only += any(.001 <= x <= .020 for x in y)
            if min(y) >= .001:
                keepC += hit; keepp += c["ph"]
        res.append((C / sum(c["ph"] for c in cs), only / sum(e1), keepC / keepp))
    P("made-up table: A1 ratio %.3f, only 1 to 20 ms %.3f, mark under 1 ms dropped %.3f" % tuple(mean(v) for v in zip(*res)))

    P("\nE")
    wear, dbl = defaultdict(list), set()
    for r in rows:
        if r["f"] == 1:
            wear[r["date"], len(r["t"])].append(r)
    for v in wear.values():
        for x in v:
            for y in v:
                if x["tag"] != y["tag"] and all(abs((p1 - p0) - (q1 - q0)) <= .002 for p0, p1, q0, q1 in
                                               zip(x["t"], x["t"][1:], y["t"], y["t"][1:])):
                    dbl.add(id(x))
    with open(os.path.join(HERE, "..", "behaviour-labels", "deployments.csv"), newline="") as f:
        worn = {("20" + r["tag"][2:4], r["tag"][5:]): (float(r["on_whale_s"]), float(r["off_whale_s"])) for r in csv.DictReader(f)}
    bad = [id(i[1]) in dbl or (i[2] is not None and id(i[2]) in dbl) for i in info]
    off = []
    for o, w, nx, _ in info:
        on, of = worn[o["date"][:4], o["tag"][2:]]
        off.append(min(o["st"], w["st"]) < on or max(o["t"][-1], nx["t"][-1] if nx else 0) > of)
    P("wearer rows credited twice", len(dbl), "cases with one as W or next", sum(bad), "cases reaching into time off the whale", sum(off))
    first = {}
    for c in cs:
        first[c["date"]] = min(first.get(c["date"], c["tag"]), c["tag"])
    K.run([c for c in cs if c["tag"] == first[c["date"]]], P, "one tag per date")
    K.run([c for c, b in zip(cs, bad) if not b], P, "without disputed wearer credits")
    K.run([c for c, b, f in zip(cs, bad, off) if not (b or f)], P, "without disputed credits or time off the whale")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
