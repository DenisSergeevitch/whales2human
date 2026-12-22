"""Joining tempo: frozen plan in experiments/joiner-tempo-plan.md. Stdlib only.

    python3 -I experiments/joiner_tempo.py --self-check
    python3 -I experiments/joiner_tempo.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv" [--details]
"""
import csv, hashlib, math, random, sys
from collections import Counter, defaultdict

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]
LATER = ["sw091b", "sw097a", "sw100b", "sw115b", "sw133b", "sw134a", "sw103a"]
SEED, DRAWS = 20261222, 4000


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("S19A checksum mismatch")
    out = defaultdict(list)
    for i, x in enumerate(csv.DictReader(raw.decode().splitlines()), start=2):
        n = int(x["nClicks"])
        g = [float(x["ICI%d" % k]) for k in range(1, 41)][:max(0, n - 1)]
        d, s = sum(g), float(x["TsTo"])
        if d > 0:
            out[x["Tag"]].append(dict(row=i, role=x["Whale"], type=x["guy_coda_type"].strip(),
                                      n=n, g=g, s=s, e=s + d, L=math.log(d)))
    for v in out.values():
        v.sort(key=lambda c: (c["s"], c["row"]))
    return out


def events(cs, pause=20.0, near=10.0, types=None, who=None):
    ev, why = [], Counter()
    for b in cs:
        T = b["type"]
        if not T or "NOISE" in T.upper() or (types and T not in types):
            why["type"] += 1; continue
        if who and (b["role"] == "1") != (who == "wearer"):
            why["listener filter"] += 1; continue
        heard = [c for c in cs if c["role"] != b["role"] and c["type"] == T
                 and b["s"] - near <= c["e"] <= b["s"] - 0.5]
        if not heard:
            why["no heard coda"] += 1; continue
        a = max(heard, key=lambda c: (c["e"], c["row"]))
        if a["n"] == b["n"] and all(abs(p - q) < .002 for p, q in zip(a["g"], b["g"])):
            why["duplicate"] += 1; continue
        ref = [c["L"] for c in cs if c["type"] == T and abs(c["s"] - b["s"]) > 60]
        if len(ref) < 5:
            why["no reference"] += 1; continue
        m = sum(ref) / len(ref)
        join = not any(c["role"] == b["role"] and c["s"] < b["s"] and c["e"] > b["s"] - pause
                       for c in cs if c is not b)
        later = [c for c in cs if c["role"] == a["role"] and c["type"] == T
                 and b["s"] <= c["s"] <= b["e"] + 10]
        ev.append(dict(join=join, T=T, y=b["L"] - m, x=a["L"] - m, Lb=b["L"], La=a["L"],
                       Lf=later[0]["L"] if later else None, rows=(a["row"], b["row"])))
        why["joining" if join else "continuing"] += 1
    return ev, why


def line(ps):
    n = len(ps)
    if n < 3: return None
    mx, my = sum(p[0] for p in ps) / n, sum(p[1] for p in ps) / n
    v = sum((p[0] - mx) ** 2 for p in ps)
    if v < 1e-12: return None
    b = sum((p[0] - mx) * (p[1] - my) for p in ps) / v
    return my - b * mx, b


def slopes(evs):
    j = line([(e["x"], e["y"]) for e in evs if e["join"]])
    c = line([(e["x"], e["y"]) for e in evs if not e["join"]])
    return None if j is None or c is None else (j[1], c[1], j[1] - c[1])


def boot(by):
    rng, ds, D, J = random.Random(SEED), sorted(by), [], []
    for _ in range(DRAWS):
        s = slopes([e for d in (rng.choice(ds) for _ in ds) for e in by[d]])
        if s: J.append(s[0]); D.append(s[2])
    q = lambda v: (sorted(v)[int(.025 * len(v))], sorted(v)[int(.975 * len(v)) - 1])
    return q(D), q(J), len(D)


def forecast(codas, by):
    base, cue, per = [], [], {}
    for d in sorted(by):
        test = [e for e in by[d] if e["join"]]
        if not test: continue
        acc = defaultdict(list)
        for o in by:
            if o != d:
                for c in codas[o]: acc[c["type"]].append(c["L"])
        mu = {t: sum(v) / len(v) for t, v in acc.items()}
        tr = [(e["La"] - mu[e["T"]], e["Lb"] - mu[e["T"]]) for o in by if o != d
              for e in by[o] if e["join"] and e["T"] in mu]
        test = [e for e in test if e["T"] in mu]
        f = line(tr)
        if f is None or not test: continue
        c0 = sum(p[1] for p in tr) / len(tr)
        b = sum((e["Lb"] - mu[e["T"]] - c0) ** 2 for e in test) / len(test)
        c = sum((e["Lb"] - mu[e["T"]] - f[0] - f[1] * (e["La"] - mu[e["T"]])) ** 2 for e in test) / len(test)
        base.append(b); cue.append(c); per[d] = (len(test), b, c)
    if not base: return None
    return sum(base) / len(base), sum(cue) / len(cue), per


def evaluate(codas, tags, label, verbose=True, **kw):
    by, why = {}, Counter()
    for t in tags:
        by[t], w = events(codas[t], **kw); why.update(w)
    evs = [e for v in by.values() for e in v]
    J = [e for e in evs if e["join"]]
    s = slopes(evs)
    print("\n== %s: joining %d, continuing %d" % (label, len(J), len(evs) - len(J)))
    if s is None: print("not estimable"); return by
    cd, cj, nb = boot(by)
    print("slope joining %+.3f [%+.3f, %+.3f]  continuing %+.3f  D %+.3f [%+.3f, %+.3f]  (%d draws)"
          % (s[0], *cj, s[1], s[2], *cd, nb))
    f = forecast(codas, by)
    gain = f[0] - f[1] if f else float("nan")
    if f: print("forecast, date-mean MSE of log duration: baseline %.5f  cue %.5f  gain %+.5f" % (f[0], f[1], gain))
    m = [e for e in J if e["Lf"] is not None]
    if m: print("mirror n=%d: |b-heard| %.4f  |b-later| %.4f" % (len(m), sum(abs(e["Lb"] - e["La"]) for e in m) / len(m),
                                                              sum(abs(e["Lb"] - e["Lf"]) for e in m) / len(m)))
    if verbose:
        print("counts", dict(sorted(why.items())))
        for t in tags:
            sj = line([(e["x"], e["y"]) for e in by[t] if e["join"]]); nj = sum(e["join"] for e in by[t])
            print("  %s joining %3d continuing %3d%s%s" % (t, nj, len(by[t]) - nj,
                  "  slope joining %+.3f" % sj[1] if sj and nj >= 8 else "",
                  "  MSE %.5f -> %.5f" % f[2][t][1:] if f and t in f[2] else ""))
    v = ("inconclusive (fewer than 60 joining events)" if len(J) < 60 else "retire" if s[2] <= 0 else
         "candidate" if cd[0] > 0 and cj[0] > 0 and gain > 0 else "inconclusive")
    print("VERDICT:", v)
    return by


def synthetic(kind, seed, drift=.02, length=6000):
    rng, cs, t, w, last = random.Random(seed), [], 0.0, 0.0, {}
    talk = {"1": False, "2": True}; row = 2
    while t < length:
        step = 1.5 + 3 * rng.random(); t += step
        w = .995 * w + rng.gauss(0, drift)
        r = rng.choice("12")
        if rng.random() < .06: talk[r] = not talk[r]
        if not talk[r]: continue
        o = [c for c in cs[-12:] if c["role"] != r and t - 10 <= c["e"] <= t - .5]
        own = last.get(r); fresh = own is None or t - own[0] > 20
        L = w + rng.gauss(0, .06)
        if kind == "copy" and fresh and o: L = .3 * w + .7 * o[-1]["L"] + rng.gauss(0, .04)
        d = math.exp(L)
        cs.append(dict(row=row, role=r, type="X", n=5, g=[d / 4] * 4, s=t, e=t + d, L=L)); row += 1
        last[r] = (t + d, L)
    return cs


def self_check():
    """20 seven-tag panels per cell; about as many joining events as the real development set."""
    for drift in (.02, .005):
        for kind in ("drift", "copy"):
            ds, nj = [], 0
            for k in range(20):
                evs = [e for s in range(7) for e in events(synthetic(kind, 100 * k + s, drift, 2700))[0]]
                ds.append(slopes(evs)[2]); nj += sum(e["join"] for e in evs)
            m = sum(ds) / 20; sd = (sum((d - m) ** 2 for d in ds) / 19) ** .5
            print("shared drift %.3f %-5s mean D %+.3f, sd over panels %.3f, joining per panel %.0f" % (drift, kind, m, sd, nj / 20))


if __name__ == "__main__":
    if "--self-check" in sys.argv: self_check(); sys.exit()
    codas = load(sys.argv[1])
    dev = evaluate(codas, DEV, "PRIMARY development")
    lat = evaluate(codas, LATER, "LATER dates")
    print("\n-- listed sensitivity, development")
    for name, kw in (("pause 30 s", dict(pause=30.)), ("pause 60 s", dict(pause=60.)), ("heard within 5 s", dict(near=5.)),
                     ("1+1+3 only", dict(types={"1+1+3"})), ("wearer only", dict(who="wearer")), ("others only", dict(who="other"))):
        evaluate(codas, DEV, name, False, **kw)
    evaluate(codas, [t for t in DEV if t != "sw061b"], "without sw061b", False)
    if "--details" in sys.argv:
        print("\ntag rows(heard,target) type x y")
        for by in (dev, lat):
            for t in by:
                for e in by[t]:
                    if e["join"]: print(t, "%d,%d" % e["rows"], e["T"], "%+.4f %+.4f" % (e["x"], e["y"]))
