"""Do whales pause longer when two or more others are calling? Plan: experiments/crowd-pause-plan.md.

    python3 -I experiments/crowd_pause.py --self-check
    python3 -I experiments/crowd_pause.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange_core import *


def events(data, tags, back=20.0, longest=30.0, need=1, dose=False, who=None):
    by = {}
    for t in tags:
        by[t] = []
        for st in data.get(t, []):
            groups = defaultdict(list)
            for b in st:
                q = b["role"]
                if who and (q == "1") != (who == "wearer"): continue
                own = [c for c in st if c["role"] == q and c is not b]
                prev = [c for c in own if c["e"] <= b["s"]]; nxt = [c for c in own if c["s"] >= b["s"]]
                if not prev or not nxt: continue
                p, n = max(prev, key=lambda c: c["e"]), min(nxt, key=lambda c: c["s"])
                y, z = n["s"] - b["e"], b["s"] - p["e"]
                if not (0 < y <= longest and 0 < z <= longest): continue
                oth = [c for c in st if c["role"] != q and not twin(c, b) and not twin(c, n)]
                k = len({c["role"] for c in oth if b["s"] - back <= c["e"] <= b["e"]})
                m = len({c["role"] for c in oth if n["e"] <= c["s"] <= n["e"] + back})
                if k < need: continue
                f = (lambda v: float(min(v, 3))) if dose else (lambda v: float(v >= 2))
                groups[q].append(dict(yr=math.log(y), cr=f(k), zr=[math.log(z)], m=f(m), row=b["row"]))
            for g in groups.values():           # compare each role only with itself in one recording
                if len(g) < 2: continue
                a = {v: sum(e[v] for e in g) / len(g) for v in ("yr", "cr", "m")}; az = sum(e["zr"][0] for e in g) / len(g)
                for e in g: e.update(y=e["yr"] - a["yr"], c=e["cr"] - a["cr"], z=[e["zr"][0] - az, e["m"] - a["m"]])
                by[t] += g
    return by


def run(data, tags, label, full=False, **kw):
    by = events(data, tags, **kw); ev = [e for v in by.values() for e in v]
    est, mir, ci = coef(ev), coef(ev, 3), interval(by, coef)
    f = forecast(by); n2 = sum(e["cr"] >= 2 if kw.get("dose") else e["cr"] == 1 for e in ev)
    print("%-26s n %4d (crowded %3d)  cue %+.3f [%+.3f, %+.3f]  mirror %+.3f  MSE %.5f -> %.5f" % (label, len(ev), n2, est or 0, *ci[:2], mir or 0, f[0], f[1]))
    if full:
        for t in tags: print("   ", t, len(by[t]), "crowded", int(sum(e["cr"] for e in by[t])), "cue", coef(by[t]) and round(coef(by[t]), 3), "MSE", f[2].get(t))
        print("VERDICT:", verdict(est, ci, mir, f[0] - f[1], min(n2, len(ev) - n2) >= 100))


if __name__ == "__main__":
    if "--self-check" in sys.argv: self_check(events, "slow", coef); sys.exit()
    data = load(sys.argv[1])
    run(data, DEV, "PRIMARY development", True); run(data, LATER, "LATER dates", True)
    for name, kw in (("window 10 s", dict(back=10.)), ("window 30 s", dict(back=30.)), ("pauses to 15 s", dict(longest=15.)),
                     ("number of voices, 0 to 3", dict(need=0, dose=True)), ("wearer only", dict(who="wearer")), ("others only", dict(who="other"))):
        run(data, DEV, name, **kw)
    run(data, [t for t in DEV if t != "sw061b"], "without sw061b")
