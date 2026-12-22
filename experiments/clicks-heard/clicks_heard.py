"""Does a joining whale's coda type match the other call better the more of it had arrived?

python3 -I clicks_heard.py retag.csv --frame   eligibility only, no outcomes
python3 -I clicks_heard.py retag.csv --power   planted outcomes on the real frame
python3 -I clicks_heard.py retag.csv --score   the frozen test and its checks
"""
import csv
import hashlib
import random
import re
import sys
from collections import Counter, defaultdict

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTH = {"מרץ": "03", "מאי": "05"}
SEED = 20261222


def load(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
        sys.exit("input checksum differs")
    rows = []
    for i, x in enumerate(csv.DictReader(open(path, encoding="utf-8"))):
        n = int(float(x["nClicks"]))
        if not 3 <= n <= 41 or not x["guy_coda_type"]:
            continue
        gaps = [float(x[f"ICI{j}"] or 0) for j in range(1, n)]
        if min(gaps) <= 0:
            continue
        c = [float(x["TsTo"])]
        for g in gaps:
            c.append(c[-1] + g)
        d, m, y = x["Date"].split("-")
        rows.append(dict(line=i + 2, tag=x["Tag"], rec=x["REC"], who=x["Whale"], c=c, gaps=gaps,
                         wearer=x["Focal"] in ("1", "1.0"), type=x["guy_coda_type"],
                         count=str(n), date=f"{y}-{MONTH.get(m, m)}-{d}"))
    # one tag per date: the one with most codas
    size = Counter((r["date"], r["tag"]) for r in rows)
    keep = {}
    for (d, t), n in sorted(size.items()):
        if d not in keep or n > size[d, keep[d]]:
            keep[d] = t
    recs = defaultdict(list)
    for r in rows:
        if keep[r["date"]] == r["tag"]:
            recs[r["tag"], r["rec"]].append(r)
    for v in recs.values():
        v.sort(key=lambda r: (r["c"][0], r["line"]))
    return recs


def same_marks(a, b, tol=0.005):
    return len(a["c"]) == len(b["c"]) and all(abs(x - y) <= tol for x, y in zip(a["gaps"], b["gaps"]))


def frame(recs, margin=0.1, label="type", window=2.0):
    """Joins with an informative cue, and lone codas used as a reference."""
    joins, lone, drop = [], [], Counter()
    for key, L in sorted(recs.items()):
        for b in L:
            t = b["c"][0]
            prev = [z for z in L if z["who"] == b["who"] and z["c"][-1] < t and t - z["c"][0] < 60]
            near = [a for a in L if a["who"] != b["who"] and a["c"][0] < t and t - a["c"][-1] < window]
            if not prev:
                drop["no own coda in 60 s"] += bool(near)
                continue
            p = prev[-1]
            if not near:
                lone.append(dict(b=b, tag=b["tag"], P=p[label], y=b[label]))
                continue
            a = near[-1]
            if same_marks(a, b):
                drop["same marks within 5 ms"] += 1
                continue
            if a[label] == p[label]:
                drop["cue equals own previous type"] += 1
                continue
            k = sum(x <= t - margin for x in a["c"])
            joins.append(dict(a=a, b=b, p=p, tag=b["tag"], date=b["date"], rec=key, X=a[label], P=p[label],
                              k=k, full=k == len(a["c"]), y=int(b[label] == a[label]),
                              arm=0 if k <= 1 else 1 if k >= 3 else None,
                              s=(b["tag"], a[label], p[label])))
    return joins, lone, drop


def rd(cases):
    """Mantel-Haenszel difference in match rate, informed minus blind."""
    S = defaultdict(lambda: [0, 0, 0, 0])
    for j in cases:
        if j["arm"] is not None:
            S[j["s"]][j["arm"]] += 1
            S[j["s"]][2 + j["arm"]] += j["y"]
    num = den = 0
    for n0, n1, m0, m1 in S.values():
        if n0 and n1:
            w = n0 * n1 / (n0 + n1)
            num += w * (m1 / n1 - m0 / n0)
            den += w
    return num / den if den else None


def usable(cases):
    S = defaultdict(set)
    for j in cases:
        S[j["s"]].add(j["arm"])
    return [j for j in cases if j["arm"] is not None and {0, 1} <= S[j["s"]]]


def boot(cases, stat, n, rng):
    G = defaultdict(list)
    for j in cases:
        G[j["rec"]].append(j)
    G = list(G.values())
    out = []
    for _ in range(n):
        v = stat([j for g in rng.choices(G, k=len(G)) for j in g])
        if v is not None:
            out.append(v)
    out.sort()
    return out[int(.025 * len(out))], out[int(.975 * len(out)) - 1]


def permute(cases, n, rng):
    """Shuffle how much was heard inside each stratum."""
    real, S, hits = rd(cases), defaultdict(list), 0
    for j in cases:
        S[j["s"]].append(j)
    for _ in range(n):
        new = []
        for g in S.values():
            arms = [j["arm"] for j in g]
            rng.shuffle(arms)
            new += [dict(j, arm=a) for j, a in zip(g, arms)]
        hits += rd(new) >= real - 1e-12
    return (hits + 1) / (n + 1)


def verdict(cases, rng, nperm=1999, nboot=1999):
    est, p, (lo, hi) = rd(cases), permute(cases, nperm, rng), boot(cases, rd, nboot, rng)
    big = Counter(j["date"] for j in cases).most_common(1)[0][0]
    rest = rd([j for j in cases if j["date"] != big])
    if est >= .15 and p <= .025 and lo > 0 and rest is not None and rest > 0:
        v = "SUPPORTED"
    elif hi < .15:
        v = "FAILED"
    else:
        v = "INCONCLUSIVE"
    return v, est, p, lo, hi, big, rest


def excess(cases, lone):
    """Match rate minus how often the same voices use the cue's type when nobody is near."""
    ref = defaultdict(Counter)
    for z in lone:
        ref[z["tag"], z["P"]][z["y"]] += 1
    got = [(j["y"], ref[j["tag"], j["P"]][j["X"]] / sum(ref[j["tag"], j["P"]].values()))
           for j in cases if sum(ref[j["tag"], j["P"]].values()) >= 5]
    if not got:
        return None
    n = len(got)
    return n, sum(y for y, _ in got), sum(q for _, q in got)


def show_frame(joins, lone, drop):
    u = usable(joins)
    print("joins with a cue unlike B's previous coda", len(joins), "| lone codas", len(lone), "| set aside", dict(drop))
    print("usable strata", len({j['s'] for j in u}), "| blind", sum(j["arm"] == 0 for j in u),
          "| informed", sum(j["arm"] == 1 for j in u), "| recordings", len({j['rec'] for j in u}))
    print("by date", dict(sorted(Counter(j["date"] for j in u).items())))
    print("wearer is B", sum(j["b"]["wearer"] for j in u))
    return u


def main():
    recs, mode = load(sys.argv[1]), sys.argv[2]
    joins, lone, drop = frame(recs)
    if mode in ("--frame", "--power"):
        u = show_frame(joins, lone, drop)
    if mode == "--power":
        rng = random.Random(SEED)
        for base in (.15, .4):
            for effect in (0, .15, .3):
                got = Counter()
                for _ in range(100):
                    shift = defaultdict(lambda: rng.gauss(0, .15))
                    sim = [dict(j, y=int(rng.random() < min(1, max(0, base + shift[j["rec"]] + effect * j["arm"])))) for j in u]
                    got[verdict(sim, rng, 199, 199)[0]] += 1
                print("base", base, "effect", effect, dict(got), flush=True)
    if mode == "--score":
        rng = random.Random(SEED)
        u = show_frame(joins, lone, drop)
        v, est, p, lo, hi, big, rest = verdict(u, rng)
        print(f"PRIMARY informed-blind {est:+.3f} [{lo:+.3f}, {hi:+.3f}] p {p:.4f} without {big} {rest:+.3f} -> {v}")
        for a in (0, 1):
            g = [j for j in u if j["arm"] == a]
            print("arm", ("blind", "informed")[a], "matches", sum(j["y"] for j in g), "of", len(g))
        print("\nDOSE: clicks arrived, matches/joins, expected from lone codas (where >=5 references)")
        names = {0: "0", 1: "1", 2: "2", 3: "3+, unfinished", 4: "whole coda"}
        for d in names:
            g = [j for j in joins if (4 if j["full"] else min(j["k"], 3)) == d]
            e = excess(g, lone)
            line = f"  {names[d]:15} {sum(j['y'] for j in g)}/{len(g)}"
            if e:
                b = boot(g, lambda c: (lambda q: (q[1] - q[2]) / q[0] if q else None)(excess(c, lone)), 999, rng)
                line += f" | {e[1]} vs {e[2]:.1f} expected of {e[0]}, excess {(e[1] - e[2]) / e[0]:+.3f} [{b[0]:+.3f}, {b[1]:+.3f}]"
            print(line)
        print("\nCHECKS")
        def line(name, cases):
            c = usable(cases)
            r = rd(c)
            if r is None:
                return print(f"  {name}: no usable stratum")
            b = boot(c, rd, 999, rng)
            print(f"  {name}: {r:+.3f} [{b[0]:+.3f}, {b[1]:+.3f}] blind {sum(j['arm'] == 0 for j in c)} informed {sum(j['arm'] == 1 for j in c)}")
        line("B is the tag wearer", [j for j in joins if j["b"]["wearer"]])
        line("informed only while A still clicking", [j for j in joins if not (j["full"] and j["arm"] == 1)])
        line("informed only after A finished", [j for j in joins if j["full"] or j["arm"] == 0])
        line("0.3 s allowance for travel", frame(recs, margin=.3)[0])
        line("type = click count", frame(recs, label="count")[0])
        print("\nWITHOUT EACH DATE")
        for d in sorted({j["date"] for j in u}):
            r = rd([j for j in u if j["date"] != d])
            print(f"  {d} n {sum(j['date'] == d for j in u):3} rest {r:+.3f}")
        print("\nLOCATORS source line of B:A, clicks arrived, match")
        print(" ".join(f"{j['b']['line']}:{j['a']['line']}:{j['k']}:{j['y']}" for j in u))


if __name__ == "__main__":
    main()
