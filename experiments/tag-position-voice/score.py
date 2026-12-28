"""Pulse spacing against turn order, with the caller's place from two tags.

Rules: plan.md in this folder. Usage:
    python3 -I score.py S19A.csv [--same 2.0 --other 6.0 --own-win 30 --other-win 60 --agree 0.15]
Reads only Tag, Date, TsTo, nClicks, ICI1..40, IPI1..40 (and REC, Focal for the post hoc report).
"""
import argparse
import csv
import random
from collections import defaultdict
from itertools import combinations
from statistics import median


HEB = {"מרץ": "03", "אפריל": "04", "מאי": "05"}


def norm_date(s):
    """Note 1 (2026-12-25, before any score): some Date cells carry Hebrew month names."""
    d, m, y = s.split("-")
    return f"{d}-{HEB.get(m, m)}-{y}"


def load(path):
    rows = []
    with open(path, newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
            ici = [x for x in ici[: n - 1]]
            ipi = [float(r[f"IPI{k}"] or 0) for k in range(1, 41)]
            ipi = [x for x in ipi if x > 0]
            t = float(r["TsTo"])
            rows.append(dict(id=i, tag=r["Tag"], date=norm_date(r["Date"]), t=t, n=n, ici=ici,
                             dur=sum(x for x in ici if x > 0),
                             ipi=median(ipi) if ipi else None,
                             focal=r["Focal"], rec=r["REC"]))
    return rows


def links_for_pair(A, B):
    """Rules 2-3. A, B: lists of rows of two tags on one date."""
    byn = defaultdict(list)
    for b in B:
        byn[b["n"]].append(b)
    cand = []
    for a in A:
        if a["n"] < 3 or len(a["ici"]) != a["n"] - 1:
            continue
        for b in byn[a["n"]]:
            if len(b["ici"]) != b["n"] - 1:
                continue
            if all(abs(x - y) <= 0.002 for x, y in zip(a["ici"], b["ici"])):
                cand.append((a, b, a["t"] - b["t"]))
    if not cand:
        return None, []
    bins = defaultdict(int)
    for _, _, d in cand:
        bins[int((d // 0.5))] += 1
    best = max(bins.values())
    kbin = min(k for k, v in bins.items() if v == best)
    O = kbin * 0.5 + 0.25
    cand = [c for c in cand if abs(c[2] - O) <= 1.0]
    ca, cb = defaultdict(int), defaultdict(int)
    for a, b, _ in cand:
        ca[a["id"]] += 1
        cb[b["id"]] += 1
    links = [(a, b, d) for a, b, d in cand if ca[a["id"]] == 1 and cb[b["id"]] == 1]
    return O, links


def build(rows, agree):
    bytagdate = defaultdict(list)
    for r in rows:
        bytagdate[(r["date"], r["tag"])].append(r)
    dates = defaultdict(list)
    for (d, tg) in bytagdate:
        dates[d].append(tg)
    pairs = {}
    for d, tags in dates.items():
        best = None
        for ta, tb in combinations(sorted(tags), 2):
            O, L = links_for_pair(bytagdate[(d, ta)], bytagdate[(d, tb)])
            if len(L) < 10:
                continue
            if best is None or len(L) > len(best[2]):  # rule 6; ties keep the first
                best = (ta, tb, L, O)
        if best:
            pairs[d] = best
    out = {}
    for d, (ta, tb, L, O) in pairs.items():
        L = sorted(L, key=lambda x: x[0]["t"])
        recs = []
        for a, b, raw in L:
            near = [x[2] for x in L if abs(x[0]["t"] - a["t"]) <= 600]
            m = median(near)
            delta = (raw - m) * 1000.0
            readable = (a["ipi"] is not None and b["ipi"] is not None
                        and abs(a["ipi"] - b["ipi"]) <= agree)
            p = (a["ipi"] + b["ipi"]) / 2 if readable else None
            recs.append(dict(key=(a["id"], b["id"]), t=a["t"], delta=delta, p=p,
                             dur=(a["dur"] + b["dur"]) / 2, fa=a["focal"], fb=b["focal"],
                             rec=a["rec"]))
        out[d] = (ta, tb, O, recs)
    return out


def cases(pairs, same, other, own_win, other_win, too_alike=0.10):
    res = []
    for d, (ta, tb, O, recs) in pairs.items():
        for i, c in enumerate(recs):
            if c["p"] is None:
                continue
            own = oth = last_any = None
            for e in reversed(recs[:i]):
                dt = c["t"] - e["t"]
                if dt <= 0:
                    continue
                if dt > max(own_win, other_win):
                    break
                dd = abs(e["delta"] - c["delta"])
                cls = "same" if dd <= same else ("other" if dd >= other else None)
                if cls and last_any is None and dt <= other_win:
                    last_any = cls
                if e["p"] is None:
                    continue
                if cls == "same" and own is None and dt <= own_win:
                    own = e
                if cls == "other" and oth is None and dt <= other_win:
                    oth = e
            if own is None or oth is None:
                continue
            if abs(own["p"] - oth["p"]) < too_alike:
                continue
            sp = abs(c["p"] - own["p"]) < abs(c["p"] - oth["p"])
            r1 = own["t"] > oth["t"]
            pace = abs(c["dur"] - own["dur"]) < abs(c["dur"] - oth["dur"])
            res.append(dict(date=d, t=c["t"], sp=sp, r1=r1, r2=(last_any == "same"), pace=pace,
                            ids={c["key"], own["key"], oth["key"]}, c=c, own=own, oth=oth))
    return res


def groups(res):
    parent = list(range(len(res)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    owner = {}
    for i, r in enumerate(res):
        for k in r["ids"]:
            k = (r["date"], k)
            if k in owner:
                parent[find(i)] = find(owner[k])
            else:
                owner[k] = i
    g = defaultdict(list)
    for i in range(len(res)):
        g[find(i)].append(i)
    return list(g.values())


def boot(res, grp, stat, draws=10000, seed=2026):
    rnd = random.Random(seed)
    vals = []
    for _ in range(draws):
        pick = [i for _ in grp for i in rnd.choice(grp)]
        vals.append(stat([res[i] for i in pick]))
    vals.sort()
    return vals[int(0.025 * draws)], vals[int(0.975 * draws) - 1]


def binom_p(k, n):
    from math import comb
    return sum(comb(n, j) for j in range(k, n + 1)) / 2 ** n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--same", type=float, default=2.0)
    ap.add_argument("--other", type=float, default=6.0)
    ap.add_argument("--own-win", type=float, default=30.0)
    ap.add_argument("--other-win", type=float, default=60.0)
    ap.add_argument("--agree", type=float, default=0.15)
    ap.add_argument("--detail", action="store_true")
    a = ap.parse_args()
    rows = load(a.csv)
    pairs = build(rows, a.agree)
    print(f"rules: same<={a.same} ms other>={a.other} ms own<={a.own_win} s other<={a.other_win} s agree<={a.agree} ms")
    nl = nr = 0
    for d, (ta, tb, O, recs) in sorted(pairs.items()):
        r = sum(1 for x in recs if x["p"] is not None)
        nl += len(recs)
        nr += r
        print(f"pair {d} {ta}-{tb} offset {O:.2f} s links {len(recs)} readable {r}")
    print(f"links {nl} readable {nr}")
    res = cases(pairs, a.same, a.other, a.own_win, a.other_win)
    n = len(res)
    if n == 0:
        print("no cases")
        return
    grp = groups(res)
    sp = sum(r["sp"] for r in res)
    r1 = sum(r["r1"] for r in res)
    r2 = sum(r["r2"] for r in res)
    pc = sum(r["pace"] for r in res)
    dates = sorted({r["date"] for r in res})
    print(f"cases {n} on {len(dates)} pairs, connected groups {len(grp)}")
    for d in dates:
        s = [r for r in res if r["date"] == d]
        print(f"  {d}: n {len(s)} spacing {sum(r['sp'] for r in s)} R1 {sum(r['r1'] for r in s)}"
              f" R2 {sum(r['r2'] for r in s)} pace {sum(r['pace'] for r in s)}")
    lo, hi = boot(res, grp, lambda s: sum(r["sp"] for r in s) / len(s))
    print(f"spacing right {sp}/{n} = {sp/n:.3f}  95% group bootstrap {lo:.3f} to {hi:.3f}")
    print(f"R1 last readable caller {r1}/{n} = {r1/n:.3f}")
    print(f"R2 last caller any {r2}/{n} = {r2/n:.3f} (report only)")
    print(f"pace {pc}/{n} = {pc/n:.3f} (report only)")
    dlo, dhi = boot(res, grp, lambda s: (sum(r["sp"] for r in s) - sum(r["r1"] for r in s)) / len(s))
    print(f"spacing - R1 = {(sp-r1)/n:+.3f}  95% group bootstrap {dlo:+.3f} to {dhi:+.3f}")
    w = [r for r in res if not r["r1"]]
    kw = sum(r["sp"] for r in w)
    pw = binom_p(kw, len(w)) if w else 1.0
    print(f"other place called later (R1 wrong): spacing {kw}/{len(w)}"
          + (f" = {kw/len(w):.3f}, one-sided binomial p = {pw:.4g}" if w else ""))
    both = [r for r in res if r["r1"]]
    print(f"own place called later: spacing {sum(r['sp'] for r in both)}/{len(both)}")
    big = max(dates, key=lambda d: sum(1 for r in res if r["date"] == d))
    rest = [r for r in res if r["date"] != big]
    drest = (sum(r["sp"] for r in rest) - sum(r["r1"] for r in rest)) / len(rest) if rest else float("nan")
    print(f"without {big}: n {len(rest)} spacing {sum(r['sp'] for r in rest)} R1 {sum(r['r1'] for r in rest)} diff {drest:+.3f}")
    # 5-minute block bootstrap, reported
    blocks = defaultdict(list)
    for i, r in enumerate(res):
        blocks[(r["date"], int(r["t"] // 300))].append(i)
    blo, bhi = boot(res, list(blocks.values()), lambda s: (sum(r["sp"] for r in s) - sum(r["r1"] for r in s)) / len(s))
    print(f"5-min blocks {len(blocks)}: spacing - R1 95% {blo:+.3f} to {bhi:+.3f}")
    # chance (rule 12)
    rnd = random.Random(7)
    pool = defaultdict(list)
    for d, (_, _, _, recs) in pairs.items():
        pool[d] = [x["p"] for x in recs if x["p"] is not None]
    hits = tot = 0
    for _ in range(200):
        for r in res:
            others = [p for d, ps in pool.items() if d != r["date"] for p in ps]
            q = rnd.choice(others)
            hits += abs(q - r["own"]["p"]) < abs(q - r["oth"]["p"])
            tot += 1
    print(f"chance (other-date spacing): {hits/tot:.3f}")
    P1 = n >= 30 and len(dates) >= 3
    P2 = sp / n >= 0.75 and lo > 0.60
    P3 = dlo > 0
    P4 = len(w) >= 10 and kw / len(w) >= 0.70 and pw <= 0.05
    P5 = drest > 0
    print(f"P1 {P1} P2 {P2} P3 {P3} P4 {P4} P5 {P5}")
    if not P1:
        print("verdict: UNDECIDED (too few cases)")
    else:
        print("verdict: " + ("SETTLED check PASSES" if all([P2, P3, P4, P5]) else "settled check FAILS"))
    if a.detail:
        for r in res:
            c, o, x = r["c"], r["own"], r["oth"]
            print(f"  {r['date']} t={c['t']:.2f} d={c['delta']:+.1f} p={c['p']:.3f} | own t-{c['t']-o['t']:.1f} d={o['delta']:+.1f} p={o['p']:.3f}"
                  f" | other t-{c['t']-x['t']:.1f} d={x['delta']:+.1f} p={x['p']:.3f} | sp={int(r['sp'])} r1={int(r['r1'])}")


if __name__ == "__main__":
    main()
