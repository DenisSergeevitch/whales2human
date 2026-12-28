#!/usr/bin/env python3
"""Does a call still stand twice among the forecasts, as itself and as its echo?

    python3 twice.py calls.csv > twice.txt

count.py leaves out a call that repeats a louder one of the same stretch at one delay. Here the same is asked of the calls with a sure forecast, whichever of the two is louder: five clicks or more, and six of ten of those that fall together, at one delay up to .45 s. The fainter one of such a pair goes. Written on 26 December 2026, after all counts.
"""
import collections, csv, sys
import numpy as np

FAR, TOGETHER, NEAR, FEW, SHARE = 1.5, .45, .0015, 5, .6      # s between two starts; s of delay; s; clicks; share of the clicks that fall together


def delay(x, y):
    """The delay at which most clicks of y repeat those of x, in ms, None if it is no repetition."""
    d = (y[None] - x[:, None]).ravel(); d = d[np.abs(d) < TOGETHER]
    if len(d) < FEW: return None
    n = np.array([(np.abs(d - v) <= NEAR).sum() for v in d]); D = float(np.median(d[np.abs(d - d[n.argmax()]) <= NEAR])); inside = lambda a, b, s: ((a + s >= b[0] - .002) & (a + s <= b[-1] + .002)).sum()
    return 1e3 * D if n.max() >= FEW and n.max() >= SHARE * min(inside(y, x, -D), inside(x, y, D)) else None


def main(table):
    R = [r for r in csv.DictReader(open(table)) if r["place"] in ("right", "wrong")]
    for r in R: r["t"] = float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps_ms"].split()])] / 1e3
    for sea, name in (("gulf", "Gulf of Mexico"), ("pacific", "Pacific Islands")):
        S = [r for r in R if r["sea"] == sea]; F = collections.defaultdict(list); gone, found = set(), []
        for r in S: F[r["file"]].append(r)
        for L in F.values():
            L.sort(key=lambda r: r["t"][0])
            for i, a in enumerate(L):
                for b in L[i + 1:]:
                    if b["t"][0] - a["t"][0] > FAR: break
                    D = delay(a["t"], b["t"])
                    if D is not None: found.append(abs(D)); gone.add(id(b if float(b["level"]) <= float(a["level"]) else a))
        say = lambda Q: f"{sum(r['place'] == 'right' for r in Q)} of {len(Q)} right, {100 * np.mean([r['place'] == 'right' for r in Q]):.1f} of 100"
        print(f"{name}: {len(found)} pairs that may be one call twice, delays in ms {' '.join(f'{v:.1f}' for v in sorted(found))}\n   every sure forecast        {say(S)}\n   without the fainter call   {say([r for r in S if id(r) not in gone])}")


if __name__ == "__main__": main(*sys.argv[1:2])
