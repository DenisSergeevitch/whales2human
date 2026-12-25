"""Does hearing a rhythm twice in a row win a whale over more often? Plan: experiments/repeat-dose-plan.md.

    python3 -I experiments/repeat_dose.py --self-check
    python3 -I experiments/repeat_dose.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange_core import *


def events(data, tags, near=15.0, own_gap=30.0, mirror=False, who=None, to=None):
    """Conflicts only: B's own last type differs from the type just heard from A. Mirror uses A's next two codas."""
    by = {}
    for t in tags:
        by[t] = []
        for st in data.get(t, []):
            for b in st:
                q = b["role"]
                if not b["type"] or (who and (q == "1") != (who == "wearer")): continue
                own = [c for c in st if c["role"] == q and c is not b and c["type"] and b["s"] - own_gap <= c["e"] <= b["s"]]
                if not own: continue
                u = max(own, key=lambda c: c["e"])
                if mirror:
                    seq = sorted((c for c in st if c["role"] != q and b["e"] + .5 <= c["s"] <= b["e"] + near), key=lambda c: c["s"])
                else:
                    seq = sorted((c for c in st if c["role"] != q and b["s"] - near <= c["e"] <= b["s"] - .5), key=lambda c: -c["e"])
                if not seq: continue
                a = seq[0]
                if not a["type"] or a["type"] == u["type"] or twin(a, b) or (to and a["type"] != to): continue
                if mirror: more = [c for c in st if c["role"] == a["role"] and c["type"] and a["e"] <= c["s"] <= a["e"] + near]
                else: more = [c for c in st if c["role"] == a["role"] and c["type"] and a["s"] - near <= c["e"] <= a["s"]]
                if not more: continue
                a2 = min(more, key=lambda c: c["s"]) if mirror else max(more, key=lambda c: c["e"])
                pa, pu = share(data[t], b, a["type"]), share(data[t], b, u["type"])
                if pa is None: continue
                y, c = float(b["type"] == a["type"]), float(a2["type"] == a["type"])
                by[t].append(dict(y=y, yr=y, c=c, cr=c, z=[pa, pu], zr=[pa, pu], row=b["row"]))
    return by


def run(data, tags, label, full=False, **kw):
    by, mb = events(data, tags, **kw), events(data, tags, mirror=True, **kw)
    ev, me = ([e for v in x.values() for e in v] for x in (by, mb))
    est, mir, ci, f = coef(ev), coef(me), interval(by, coef), forecast(by)
    two, one = [e["y"] for e in ev if e["c"]], [e["y"] for e in ev if not e["c"]]
    print("%-22s repeated %d/%d  changed %d/%d  cue %+.3f [%+.3f, %+.3f]  mirror %+.3f (n %d)  Brier %.5f -> %.5f" % (
        label, sum(two), len(two), sum(one), len(one), est or 0, *ci[:2], mir or 0, len(me), *(f[:2] if f else (math.nan,) * 2)))
    if full:
        for t in tags:
            v = by[t]; print("   ", t, "repeated %d/%d" % (sum(e["y"] for e in v if e["c"]), sum(e["c"] for e in v)),
                             "changed %d/%d" % (sum(e["y"] for e in v if not e["c"]), sum(1 - e["c"] for e in v)), "Brier", f[2].get(t))
        print("VERDICT:", verdict(est, ci, mir, f[0] - f[1], min(len(one), len(two)) >= 60))


if __name__ == "__main__":
    if "--self-check" in sys.argv: self_check(events, "dose", coef); sys.exit()
    data = load(sys.argv[1])
    run(data, DEV, "PRIMARY development", True); run(data, LATER, "LATER dates", True)
    for name, kw in (("heard within 8 s", dict(near=8.)), ("own coda within 15 s", dict(own_gap=15.)), ("heard 1+1+3 only", dict(to="1+1+3")),
                     ("wearer only", dict(who="wearer")), ("others only", dict(who="other"))):
        run(data, DEV, name, **kw)
    run(data, [t for t in DEV if t != "sw061b"], "without sw061b")
