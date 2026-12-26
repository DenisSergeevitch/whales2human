"""Re-check of Hear . transferred on Mediterranean coda types (S782M).

Plan: experiments/hear-med/plan.md. Rule copied from experiments/hear-catalogue/plan.md.
Usage: python3 -I experiments/hear_med.py --codas PATH/mediterranean_codas.csv
"""
import argparse
import csv
import math
import random
from collections import Counter, defaultdict

MIN_TRAIN = 20
NBOOT = 9999


def load(path):
    rows, invalid, dups = [], [], 0
    seen = set()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            n = int(r["nclicks"])
            icis = []
            ok = True
            for k in range(1, n):
                v = r.get("ICI%d" % k, "")
                try:
                    x = float(v)
                except ValueError:
                    ok = False
                    break
                if not x > 0:
                    ok = False
                    break
                icis.append(x)
            if not ok:
                invalid.append(i)
                continue
            key = (r["loc"], r["date"], r["file"], n, tuple(r["ICI%d" % k] for k in range(1, n)))
            if key in seen:
                dups += 1
                continue
            seen.add(key)
            rows.append(dict(line=i, loc=r["loc"], year=int(r["year"]), date=r["date"],
                             visit=r["grpvar"], n=n, icis=icis, dur_col=float(r["duration"]),
                             label=r["codatype"], clean=r["codacontam"] == "clean",
                             cmax=float(r["codamax"])))
    return rows, invalid, dups


def feats(r, mode, use_col=False):
    d = r["dur_col"] if use_col else sum(r["icis"])
    rh = [x / d for x in r["icis"]]
    if mode == "full":
        return rh + [math.log(d)]
    if mode == "rhythm":
        return rh
    return [math.log(d)]


def fit(train, mode, use_col=False):
    cnt = Counter(r["label"] for r in train)
    lib = {t for t, c in cnt.items() if c >= MIN_TRAIN}
    nof = {}
    for t in lib:
        nof[t] = Counter(r["n"] for r in train if r["label"] == t).most_common(1)[0][0]
    by = defaultdict(list)
    for r in train:
        if r["label"] in lib and r["n"] == nof[r["label"]]:
            by[r["label"]].append(feats(r, mode, use_col))
    tmpl = {t: [sum(c) / len(c) for c in zip(*v)] for t, v in by.items()}
    scale = {}
    for n in set(nof.values()):
        ts = [t for t in tmpl if nof[t] == n]
        k = len(tmpl[ts[0]])
        ss, df = [0.0] * k, 0
        for t in ts:
            for v in by[t]:
                for j in range(k):
                    ss[j] += (v[j] - tmpl[t][j]) ** 2
            df += len(by[t]) - 1
        scale[n] = [math.sqrt(s / df) if df > 0 and s > 0 else 1.0 for s in ss]
    base = {}
    for n in set(nof.values()):
        c = Counter(r["label"] for r in train if r["label"] in lib and nof[r["label"]] == n)
        base[n] = c.most_common(1)[0][0]
    return dict(lib=lib, nof=nof, tmpl=tmpl, scale=scale, base=base, mode=mode, col=use_col)


def assign(m, r):
    cands = [t for t in m["tmpl"] if m["nof"][t] == r["n"]]
    if not cands:
        return None, None
    x = feats(r, m["mode"], m["col"])
    sc = m["scale"][r["n"]]
    ds = sorted((sum(((a - b) / s) ** 2 for a, b, s in zip(x, m["tmpl"][t], sc)), t) for t in cands)
    ratio = ds[0][0] / ds[1][0] if len(ds) > 1 and ds[1][0] > 0 else None
    return ds[0][1], ratio


def boot(test, hits, seed=1):
    cl = defaultdict(list)
    for r, h in zip(test, hits):
        cl[(r["loc"], r["date"])].append(h)
    keys = sorted(cl)
    rnd = random.Random(seed)
    sums = [(sum(cl[k]), len(cl[k])) for k in keys]
    out = []
    for _ in range(NBOOT):
        s = n = 0
        for _ in keys:
            a, b = sums[rnd.randrange(len(keys))]
            s += a
            n += b
        out.append(s / n)
    out.sort()
    return out[int(0.025 * (NBOOT + 1)) - 1], out[int(0.975 * (NBOOT + 1)) - 1]


def boot_diff(test, h1, h2, seed=1):
    return boot(test, [a - b for a, b in zip(h1, h2)], seed)


def run(train, test, name, use_col=False, detail=True):
    m = {k: fit(train, k, use_col) for k in ("full", "rhythm", "tempo")}
    full, ratios = [], []
    for r in test:
        t, q = assign(m["full"], r)
        full.append(t)
        ratios.append(q)
    rh = [assign(m["rhythm"], r)[0] for r in test]
    te = [assign(m["tempo"], r)[0] for r in test]
    cb = [m["full"]["base"].get(r["n"]) if r["n"] in m["full"]["base"] else None for r in test]
    lab = [r["label"] for r in test]
    hf = [int(a == b) for a, b in zip(full, lab)]
    hr = [int(a == b) for a, b in zip(rh, lab)]
    ht = [int(a == b) for a, b in zip(te, lab)]
    hc = [int(a == b) for a, b in zip(cb, lab)]
    N = len(test)
    acc = sum(hf) / N
    print("== %s ==" % name)
    print("train codas %d, test codas %d, library types %d, abstained %d" % (
        len(train), N, len(m["full"]["lib"]), sum(a is None for a in full)))
    notlib = sum(1 for r in test if r["label"] not in m["full"]["lib"])
    print("test codas whose label is not in the library: %d" % notlib)
    print("date clusters %d, visits %d" % (len({(r['loc'], r['date']) for r in test}),
                                          len({(r['loc'], r['visit']) for r in test})))
    lo, hi = boot(test, hf)
    print("full rule   %d/%d = %.4f  [%.4f, %.4f]" % (sum(hf), N, acc, lo, hi))
    print("rhythm only %d/%d = %.4f" % (sum(hr), N, sum(hr) / N))
    print("tempo only  %d/%d = %.4f" % (sum(ht), N, sum(ht) / N))
    print("count only  %d/%d = %.4f" % (sum(hc), N, sum(hc) / N))
    d2 = (sum(hf) - sum(hc)) / N
    l2, u2 = boot_diff(test, hf, hc)
    print("P2 full-count %.4f  [%.4f, %.4f]" % (d2, l2, u2))
    d3 = (sum(hf) - sum(hr)) / N
    l3, u3 = boot_diff(test, hf, hr)
    print("P3 full-rhythm %.4f  [%.4f, %.4f]" % (d3, l3, u3))
    # P3 applicability: a same-n pair whose rhythm templates differ < 0.02 in every rhythm feature
    tr = m["rhythm"]["tmpl"]
    nof = m["rhythm"]["nof"]
    close = []
    ts = sorted(tr)
    for i, a in enumerate(ts):
        for b in ts[i + 1:]:
            if nof[a] == nof[b] and all(abs(x - y) < 0.02 for x, y in zip(tr[a], tr[b])):
                close.append((a, b))
    print("P3 rhythm-close library pairs: %s" % (close if close else "none -> not applicable"))
    q = [x for x in ratios if x is not None]
    print("S5 share of nearest/second ratio > 0.8: %.4f (of %d with >=2 candidates)" % (
        sum(x > 0.8 for x in q) / len(q), len(q)))
    per = defaultdict(lambda: [0, 0])
    for r, h in zip(test, hf):
        per[(r["loc"], r["date"])][0] += h
        per[(r["loc"], r["date"])][1] += 1
    big = {k: v for k, v in per.items() if v[1] >= 30}
    low = {k: v for k, v in big.items() if v[0] / v[1] < 0.80}
    print("P4 clusters with >=30 codas: %d; below 0.80: %d %s" % (
        len(big), len(low), sorted((k, "%d/%d" % tuple(v)) for k, v in low.items())))
    if detail:
        byarea = defaultdict(lambda: [0, 0])
        for r, h in zip(test, hf):
            byarea[r["loc"]][0] += h
            byarea[r["loc"]][1] += 1
        print("by area: " + ", ".join("%s %d/%d" % (k, *v) for k, v in sorted(byarea.items())))
        byn = defaultdict(lambda: [0, 0, 0])
        for r, h, c in zip(test, hf, hc):
            byn[r["n"]][0] += h
            byn[r["n"]][1] += c
            byn[r["n"]][2] += 1
        print("by clicks (full / count / n): " + ", ".join(
            "%d: %d/%d/%d" % (k, *v) for k, v in sorted(byn.items())))
        conf = Counter((a, b) for a, b in zip(lab, full) if a != b)
        print("largest confusions (label -> assigned): " + ", ".join(
            "%s->%s %d" % (a, b, c) for (a, b), c in conf.most_common(8)))
        for k in sorted(per):
            v = per[k]
            print("  cluster %s %s: %d/%d" % (k[0], k[1], v[0], v[1]))
    p1 = acc >= 0.90 and lo >= 0.85
    p2 = d2 >= 0.10 and l2 > 0
    p3na = not close
    p3 = p3na or (d3 >= 0.02 and l3 > 0)
    p4 = not low
    if acc < 0.80 or l2 <= 0:
        v = "BROKEN"
    elif p1 and p2 and p3 and p4:
        v = "CONFIRMED"
    else:
        v = "QUALIFIED"
    print("P1 %s  P2 %s  P3 %s%s  P4 %s  -> %s" % (p1, p2, p3, " (n/a)" if p3na else "", p4, v))
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--codas", required=True)
    a = ap.parse_args()
    rows, invalid, dups = load(a.codas)
    print("rows kept %d; invalid %d (lines %s); duplicate copies dropped %d" % (
        len(rows), len(invalid), invalid, dups))
    train = [r for r in rows if r["year"] <= 2009]
    test = [r for r in rows if r["year"] >= 2013]
    print("left out (2010-2012): %d" % sum(1 for r in rows if 2009 < r["year"] < 2013))
    run(train, test, "PRIMARY time split: <=2009 -> >=2013")
    print()
    tc = [r for r in train if r["clean"]]
    run(tc, [r for r in test if r["clean"]], "S1 clean only", detail=False)
    print()
    run(train, [r for r in test if r["cmax"] >= 0.90], "S2 test codamax>=0.90", detail=False)
    print()
    run(train, test, "S3 published duration column", use_col=True, detail=False)
    print()
    run([r for r in rows if r["loc"] == "BAL"], [r for r in rows if r["loc"] == "HEL"],
        "S4a area BAL -> HEL", detail=False)
    print()
    run([r for r in rows if r["loc"] == "HEL"], [r for r in rows if r["loc"] == "BAL"],
        "S4b area HEL -> BAL", detail=False)


if __name__ == "__main__":
    main()
