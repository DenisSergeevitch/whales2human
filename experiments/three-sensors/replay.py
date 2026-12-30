"""Run with Python -IB. Five retrospective pairs, no temporal train/test split."""
from pathlib import Path
import sys
import math

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import prepare
from boxes import allowed, boxes, cone, bounds, minimum
from lags import measure, synthetic
from outside import challenge
from examples import verify


def fixed(h):
    v = math.floor(h*1000)
    return f"{v//1000}.{v%1000:03d}" if v >= 0 else "none"


def run(root, folder, audio):
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    roster, train = prepare(root, folder, audio)
    print("Contrasts, file pairs, dates", len(train), len({p["pair"] for p in train}),
          len({p["day"] for p in train}))
    err = synthetic(roster[9]["sites"])
    print("Unit pulses 16/16 clipped. Half scale 16/16 accepted. Max abs error in samples", f"{err:.7f}")
    # t24 must equal t23+t34. Inconsistent sets, impossible norms and singletons.
    assert not list(boxes([488,490], [[(0,8)], [(17,18)], [(0,8)]]))
    assert not list(boxes([488,490], [[(70,71)], [(140,142)], [(70,71)]]))
    assert len(list(boxes([488,490], [[(1,1)], [(3,3)], [(2,2)]]))) == 1
    print("Impossible sum, impossible norm and singleton checked.")
    print("For each sensor group in A/B order the highest lags and all")
    print("qualifying lags are in sixteenths, in view order, pairs 23/24/34.")
    print("Arcs are centre and radius in millidegrees. Q is rounded down to 6 places.")
    print("Each example row gives dt, maximum plane, sphere (samples), gap,")
    print("per-mark residual (ms), smallest and largest station range (m).")
    scores = []
    for n, row in roster.items():
        print()
        print("case", n, row["day"], "possible hum", row["hum"], "reuse", row["overlap"])
        raw = measure(row, audio)
        for site, data in zip(row["sites"], raw, strict=True):
            a = site["cal"]
            print(site["device"], "axis/date count/contrasts", a["angle"], a["training_dates"],
                  a["contrasts"], "gaps in samples", data["gaps"])
            for p in data["pulses"]:
                print("shift", p["shift"], "screen", p["reason"] or "ok")
                for best, values, rs in zip(p["best"], p["all"], p["score"], strict=True):
                    print(" ", best, values, "r", rs)
        for shift in (-1600, 1600):
            shifted = measure(row, audio, shift)
            count = sum(not p["reason"] for s in shifted for p in s["pulses"])
            print("shift ms", shift//16, "peaks", count, "min gap", min(min(d["gaps"]) for d in shifted))
            if count == 4 and min(min(d["gaps"]) for d in shifted) > 64:
                raise ValueError("Check the displaced pair before interpreting this score")
        if any(min(d["gaps"]) <= 64 or any(p["reason"] for p in d["pulses"]) for d in raw):
            print("abstain on gap or signal quality")
            continue
        fits = verify(n, row, raw)
        for v in fits:
            print("example", *(f"{t:.6f}" for t in v))
        high = max(max(v[1:3]) for v in fits)
        cache = {}
        for pad, alternatives in [(8,False), (4,False), (16,False), (8,True)]:
            cc = [[cone(s, allowed(v, pad, alternatives)) for v in z["pulses"]]
                  for s,z in zip(row["sites"], raw, strict=True)]
            if any(k is None for pair in cc for k in pair):
                raise ValueError("No consistent box")
            print("grid", pad, "all peaks" if alternatives else "highest",
                  [(m,r,f"{math.floor(q*10**6)/10**6:.6f}",cells)
                   for pair in cc for m,r,q,cells in pair])
            cache[pad,alternatives] = cc
        primary = cache[8,False]
        rows = bounds(primary, raw)
        for name, side in zip(["A to B","B to A"], rows, strict=True):
            for s, t in zip(row["sites"], side, strict=True):
                print(name, s["device"], "phi mdeg", t["phi"], "gap", float(t["gap"]),
                      "range floor", fixed(t["R"]), "length floor", fixed(t["term"]),
                      "positive h floor", fixed(t["h"]))
        results = []
        for pad, alt, opts in [(8,False,{}), (4,False,{}), (16,False,{}),
                               (8,False,dict(yaw=15)), (8,False,dict(baseline=89)),
                               (8,False,dict(extra=0)), (8,True,{})]:
            b = bounds(cache[pad,alt], raw, **opts)
            if b is None or high > pad/16:
                results.append("abstain")
            else:
                results.append(fixed(minimum(b)))
        scores.append([n]+results)

    print()
    print("Two-way positive floors in ms, rounded down. none = no positive floor.")
    print("case primary quarter one yaw15 short89 extra0 any_peak")
    for row in scores:
        print(*row)
    print()
    challenge(roster, folder)


if __name__ == "__main__":
    run(*sys.argv[1:])
