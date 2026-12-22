"""Do exchanges that begin with matching codas last longer? Plan: experiments/matched-start-plan.md.

    python3 -I experiments/matched_start.py --self-check
    python3 -I experiments/matched_start.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange_core import *


def events(data, tags, gap=30.0, mirror=False, secs=False, inner=False):
    """First codas of the first two voices, then what remains. Mirror reads each exchange backwards."""
    by = {}
    for t in tags:
        by[t] = []
        for st in data.get(t, []):
            ex = exchanges(st, gap)
            for i, e in enumerate(ex):
                if inner and i in (0, len(ex) - 1): continue
                e = sorted(e, key=lambda c: (-c["e"], -c["row"])) if mirror else e
                j = next((k for k, c in enumerate(e) if c["role"] != e[0]["role"]), None)
                if j is None: continue
                a, b = e[0], e[j]
                if not a["type"] or not b["type"] or twin(a, b): continue
                left = (b["s"] - min(c["s"] for c in e) if mirror else max(c["e"] for c in e) - b["e"]) if secs else len(e) - j - 1
                y, c = math.log(1 + left), float(a["type"] == b["type"])
                z = [float(a["type"] == "1+1+3"), float(b["type"] == "1+1+3")]
                by[t].append(dict(y=y, yr=y, c=c, cr=c, z=z, zr=z, left=left, row=a["row"]))
    return by


def run(data, tags, label, full=False, **kw):
    by, mb = events(data, tags, **kw), events(data, tags, mirror=True, **kw)
    ev, me = ([e for v in x.values() for e in v] for x in (by, mb))
    est, mir, ci, f = coef(ev), coef(me), interval(by, coef), forecast(by)
    g = [sorted(e["left"] for e in ev if e["c"] == k) for k in (1, 0)]
    print("%-22s matched %d (median left %.0f)  different %d (median left %.0f)  cue %+.3f [%+.3f, %+.3f]  mirror %+.3f  MSE %.4f -> %.4f" % (
        label, len(g[0]), g[0][len(g[0]) // 2], len(g[1]), g[1][len(g[1]) // 2], est or 0, *ci[:2], mir or 0, *(f[:2] if f else (math.nan,) * 2)))
    if full:
        for t in tags: print("   ", t, "matched", [e["left"] for e in by[t] if e["c"]], "different", [e["left"] for e in by[t] if not e["c"]])
        print("VERDICT:", verdict(est, ci, mir, f[0] - f[1], min(map(len, g)) >= 25))


if __name__ == "__main__":
    if "--self-check" in sys.argv: self_check(events, "match", coef); sys.exit()
    data = load(sys.argv[1])
    run(data, DEV, "PRIMARY development", True); run(data, LATER, "LATER dates", True)
    for name, kw in (("silence 20 s", dict(gap=20.)), ("silence 60 s", dict(gap=60.)), ("seconds left", dict(secs=True)), ("not at file edges", dict(inner=True))):
        run(data, DEV, name, **kw)
    run(data, [t for t in DEV if t != "sw061b"], "without sw061b")
