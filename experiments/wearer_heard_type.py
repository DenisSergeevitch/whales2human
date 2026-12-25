#!/usr/bin/env python3
"""Wearer-grouped test of whether a heard coda type predicts the wearer's next type.

Plan: experiments/wearer-heard-type-plan.md. Standard library only.
Usage: python3 -I experiments/wearer_heard_type.py retagged.csv [--counts]
"""
import csv, hashlib, sys

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CLASSES = ["1+1+3", "5R1", "4R2", "10i", "5R2", "other"]
EXCLUDE_TAGS = {"sw133b", "sw114a"}


MONTHS = {"מרץ": "03", "מאי": "05"}


def norm_date(d):
    """The table mixes numeric and Hebrew month names for one date."""
    dd, mm, yy = d.split("-")
    return "-".join((dd, MONTHS.get(mm, mm), yy))


def cls(t):
    if not t:
        return None
    return t if t in CLASSES[:-1] else "other"


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("input checksum mismatch")
    rows = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["Tag"] in EXCLUDE_TAGS or r["Focal"] not in ("0.0", "1.0"):
            continue
        rows.append(dict(tag=r["Tag"], t0=float(r["TsTo"]), dur=float(r["Duration"]),
                         typ=cls(r["guy_coda_type"]), wear=r["Focal"] == "1.0",
                         idn=r["IDN"], date=norm_date(r["Date"]), n=int(r["nClicks"]),
                         ici=[float(r["ICI%d" % i]) for i in range(1, min(int(r["nClicks"]), 41))]))
    return rows


def shared_with_other_wearer(rows, X):
    """Post hoc screen: X also credited to a wearer on another tag, same date, every interval within 2 ms."""
    for r in rows:
        if r["wear"] and r["tag"] != X["tag"] and r["date"] == X["date"] and r["n"] == X["n"] \
                and all(abs(a - b) <= 0.002 for a, b in zip(r["ici"], X["ici"])):
            return True
    return False


def groups(rows):
    """Union tags that share a wearer IDN or a date."""
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        parent[find(a)] = find(b)
    for r in rows:
        find(r["tag"])
        union(r["tag"], "D" + r["date"])
        if r["wear"] and r["idn"] not in ("", "0", "9999"):
            union(r["tag"], "I" + r["idn"])
    return {r["tag"]: find(r["tag"]) for r in rows}


def opportunities(rows):
    gmap = groups(rows)
    out = []
    for tag in sorted({r["tag"] for r in rows}):
        rs = sorted((r for r in rows if r["tag"] == tag), key=lambda r: r["t0"])
        W = [r for r in rs if r["wear"]]
        O = [r for r in rs if not r["wear"]]
        for P, X in zip(W, W[1:]):
            endP, sX = P["t0"] + P["dur"], X["t0"]
            if not (1 <= sX - endP <= 20):
                continue
            heard = [o for o in O if o["t0"] > endP and o["t0"] + o["dur"] <= sX - 0.5]
            if not heard:
                continue
            if any(o["t0"] < sX and o["t0"] + o["dur"] > sX - 0.5 for o in O):
                continue
            H = heard[-1]
            plc = [o for o in O if sX < o["t0"] <= sX + 10]
            Pl = plc[0] if plc else None
            if None in (P["typ"], H["typ"], X["typ"]):
                continue
            out.append(dict(tag=tag, grp=gmap[tag], P=P["typ"], H=H["typ"], X=X["typ"],
                            shared=shared_with_other_wearer(rows, X), t=X["t0"],
                            PL=Pl["typ"] if Pl and Pl["typ"] else None))
    return out


import math, random

ALPHA = 5.0


def fit(train, cue):
    n0, n1 = {}, {}
    for o in train:
        if o[cue] is None:
            continue
        n0.setdefault(o["P"], {}).setdefault(o["X"], 0)
        n0[o["P"]][o["X"]] += 1
        k = (o["P"], o[cue])
        n1.setdefault(k, {}).setdefault(o["X"], 0)
        n1[k][o["X"]] += 1
    return n0, n1


def m0(n0, P, c):
    d = n0.get(P, {})
    return (d.get(c, 0) + 1.0) / (sum(d.values()) + len(CLASSES))


def m1(n0, n1, P, H, c):
    d = n1.get((P, H), {})
    return (d.get(c, 0) + ALPHA * m0(n0, P, c)) / (sum(d.values()) + ALPHA)


def gains(opp, cue, per_group=False):
    """Held-out log-loss gain (bits) of M1 over M0, leaving one group out."""
    by = {}
    for o in opp:
        by.setdefault(o["grp"], []).append(o)
    tot, n, per = 0.0, 0, {}
    for g, test in by.items():
        train = [o for o in opp if o["grp"] != g]
        n0, n1 = fit(train, cue)
        gg, m = 0.0, 0
        for o in test:
            if o[cue] is None:
                continue
            gg += math.log2(m1(n0, n1, o["P"], o[cue], o["X"])) - math.log2(m0(n0, o["P"], o["X"]))
            m += 1
        per[g] = (gg, m)
        tot += gg
        n += m
    pooled = tot / n if n else 0.0
    eq = [a / b for a, b in per.values() if b]
    return pooled, (sum(eq) / len(eq) if eq else 0.0), per


def shuffled(opp, cue, rng):
    out = [dict(o) for o in opp]
    by = {}
    for o in out:
        by.setdefault(o["tag"], []).append(o)
    for v in by.values():
        vals = [o[cue] for o in v]
        rng.shuffle(vals)
        for o, x in zip(v, vals):
            o[cue] = x
    return out


def shuffle_p(opp, cue, obs, n, seed):
    rng = random.Random(seed)
    ge = 0
    dist = []
    for _ in range(n):
        g = gains(shuffled(opp, cue, rng), cue)[0]
        dist.append(g)
        ge += g >= obs
    return (1 + ge) / (1 + n), dist


def report(opp, cue, n, seed):
    pooled, eq, per = gains(opp, cue)
    p, dist = shuffle_p(opp, cue, pooled, n, seed)
    pos = [g for g, (a, b) in per.items() if b >= 20 and a > 0]
    big = [g for g, (a, b) in per.items() if b >= 20]
    print(f"[{cue}] pooled gain {pooled:+.5f} bits, equal-group {eq:+.5f}, shuffle p {p:.4f}")
    for g, (a, b) in sorted(per.items(), key=lambda kv: -kv[1][1]):
        print(f"   group {g}: n {b}, gain/opp {a / b if b else 0:+.5f}")
    print(f"   groups >=20 opportunities positive: {len(pos)}/{len(big)}")
    drops = []
    for g in {o["grp"] for o in opp}:
        sub = [o for o in opp if o["grp"] != g]
        drops.append(gains(sub, cue)[0])
    print(f"   drop-each-group pooled gain range {min(drops):+.5f} to {max(drops):+.5f}")
    return pooled, p, len(pos), len(big)


def power(opp, q, runs, nshuf, seed):
    rng = random.Random(seed)
    hit = 0
    for _ in range(runs):
        sim = [dict(o) for o in opp]
        for o in sim:
            if rng.random() < q:
                o["X"] = o["H"]
        pooled, _, per = gains(sim, "H")
        p, _ = shuffle_p(sim, "H", pooled, nshuf, rng.randrange(10**9))
        big = [a for a, b in per.values() if b >= 20]
        pos = [1 for a, b in per.values() if b >= 20 and a > 0]
        plc = [o for o in sim if o["PL"] is not None]
        real_on_plc = gains(plc, "H")[0]
        plc_gain = gains(plc, "PL")[0]
        # full frozen support rule, including real gain > placebo gain (plan, decision rule)
        hit += (pooled > 0 and p <= 0.05 and len(pos) * 3 >= 2 * len(big)
                and real_on_plc > plc_gain)
    return hit / runs


def main():
    rows = load(sys.argv[1])
    opp = opportunities(rows)
    print("rows used", len(rows), "opportunities", len(opp), "groups", len({o["grp"] for o in opp}))
    if "--counts" in sys.argv:
        by = {}
        for o in opp:
            by.setdefault(o["grp"], []).append(o)
        for g, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
            print("group", g, "tags", sorted({o["tag"] for o in v}), "n", len(v))
        print("placebo available", sum(o["PL"] is not None for o in opp))
        return
    for o in opp:
        o["PLC"] = o["PL"]
    pooled, p, npos, nbig = report(opp, "H", 2000, 20261222)
    plc = [o for o in opp if o["PL"] is not None]
    plp, pp, _, _ = report(plc, "PL", 2000, 20261223)
    real_on_same = gains(plc, "H")[0]
    print(f"real cue on placebo-eligible subset: {real_on_same:+.5f}; placebo {plp:+.5f}")
    if pooled <= 0 or p > 0.20:
        verdict = "FAIL"
    elif pooled > 0 and p <= 0.05 and npos * 3 >= 2 * nbig and real_on_same > plp:
        verdict = "SUPPORT"
    else:
        verdict = "INCONCLUSIVE"
    print("VERDICT", verdict)
    if "--posthoc" in sys.argv:
        sh = [o for o in opp if o["shared"]]
        print("POST HOC (not in the frozen plan): opportunities whose X is also credited to another wearer:", len(sh))
        for o in sh:
            print("   ", o["tag"], round(o["t"], 2))
        report([o for o in opp if not o["shared"]], "H", 2000, 20261222)
    if "--power" in sys.argv:
        for q in (0.05, 0.10, 0.20, 0.30, 0.40):
            runs = int(sys.argv[sys.argv.index("--runs") + 1]) if "--runs" in sys.argv else 100
            print(f"power at planted copy rate {q} ({runs} runs, full rule): {power(opp, q, runs, 200, 7):.2f}")


if __name__ == "__main__":
    main()
