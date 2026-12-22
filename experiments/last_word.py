"""Does the whale that opens an exchange also have the last word? Plan: experiments/last-word-plan.md.

    python3 -I experiments/last_word.py --self-check
    python3 -I experiments/last_word.py "$D/S14/dswp-2014-2016-retagged-maor-2025.csv"
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exchange_core import *


def events(data, tags, gap=30.0, least=4, inner=False, rank=0):
    """y = closes minus its share of codas 2..n. rank 0 is the opener, rank 1 the second voice (mirror)."""
    by = {}
    for t in tags:
        by[t] = []
        for st in data.get(t, []):
            ex = exchanges(st, gap)
            for i, e in enumerate(ex):
                order = list(dict.fromkeys(c["role"] for c in e))
                if len(order) < 2 or len(e) < least or (inner and i in (0, len(ex) - 1)): continue
                if twin(e[0], next(c for c in e if c["role"] == order[1])): continue
                last, r = max(e, key=lambda c: (c["e"], c["row"])), order[rank]
                rest = e[1:]; p = sum(c["role"] == r for c in rest) / len(rest)
                y = float(last["role"] == r)
                by[t].append(dict(y=y - p, close=y, p=p, n=len(e), row=e[0]["row"]))
    return by


def mean(evs): return sum(e["y"] for e in evs) / len(evs) if evs else None


def forecast_shift(by):
    """Leave one date out: probability p against p plus the training excess, clipped to 0..1."""
    out = {}
    for d in by:
        m = mean([e for o in by if o != d for e in by[o]])
        if by[d] and m is not None:
            out[d] = (sum((e["close"] - e["p"]) ** 2 for e in by[d]) / len(by[d]),
                      sum((e["close"] - min(1, max(0, e["p"] + m))) ** 2 for e in by[d]) / len(by[d]))
    if not out: return math.nan, math.nan        # one date left: no forecast possible
    return tuple(sum(v[k] for v in out.values()) / len(out) for k in (0, 1))


def run(data, tags, label, full=False, **kw):
    by, mb = events(data, tags, **kw), events(data, tags, rank=1, **kw)
    ev, me = ([e for v in x.values() for e in v] for x in (by, mb))
    est, mir, ci, f = mean(ev), mean(me), interval(by, mean), forecast_shift(by)
    print("%-22s exchanges %d  opener closed %d, expected %.1f  excess %+.3f [%+.3f, %+.3f]  second voice %d, expected %.1f, excess %+.3f  Brier %.4f -> %.4f" % (
        label, len(ev), sum(e["close"] for e in ev), sum(e["p"] for e in ev), est, *ci[:2], sum(e["close"] for e in me), sum(e["p"] for e in me), mir, *f))
    if full:
        for t in tags: print("   ", t, len(by[t]), "closed %d expected %.1f" % (sum(e["close"] for e in by[t]), sum(e["p"] for e in by[t])))
        print("VERDICT:", verdict(est, ci, mir, f[0] - f[1], len(ev) >= 50))


if __name__ == "__main__":
    if "--self-check" in sys.argv: self_check(events, "close", mean); sys.exit()
    data = load(sys.argv[1])
    run(data, DEV, "PRIMARY development", True); run(data, LATER, "LATER dates", True)
    for name, kw in (("silence 20 s", dict(gap=20.)), ("silence 60 s", dict(gap=60.)), ("at least 6 codas", dict(least=6)), ("not at file edges", dict(inner=True))):
        run(data, DEV, name, **kw)
    run(data, [t for t in DEV if t != "sw061b"], "without sw061b")
