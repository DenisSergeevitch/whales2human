#!/usr/bin/env python3
"""A fault of our call finder, and what it changes in job 1. @GusevV1987 saw it in the sound: in one of the 34 pairs the second call is far too faint to be one.

    python3 faint.py pacific_calls.csv faint.csv mended-calls.csv

The finder adds up the energy of the sound in a running sum of 32 bits. After a very loud moment an error of rounding can stay in that sum until the piece of four minutes ends. If it is as large as the noise, the noise is read as nothing, and every click passes for a loud one. So six of the 1,260 calls have a level that no recording can hold (over 100 dB).
faint.csv has these six read again: the loudest moment within 1 ms of each click of the list, over the noise of the second before and after, and of these the middle one. A call needs 24 dB.
mended-calls.csv: all 449 stretches of four minutes with one of the 1,260 calls were read once more with a sum of 64 bits (mend.py of the test who-calls-next). out: a call that only the faulty sum gives. in: a call that only the right one gives.
"""
import csv, sys
import numpy as np
import days, who

LEAST = 24.


def say(name, P):
    k, n, m, lo, hi = who.share(P, lambda p: p[4] == "copy"); d = np.array([days.date(p[0][1]) for p in P]); v = np.array([p[4] == "copy" for p in P], float); u, q = np.unique(d, return_inverse=True); N, H = np.bincount(q), np.bincount(q, v); B = np.random.default_rng(0).integers(len(u), size=(10000, len(u))); a, b = np.quantile(H[B].sum(1) / N[B].sum(1), (.025, .975))
    print(f"{name}: one call heard twice in {k} of {n} = {k / n:.2f}, 95% limits by {m} recordings {lo:.2f} to {hi:.2f}, by {len(u)} days {a:.2f} to {b:.2f}")


def main(calls, again, mended):
    R = who.load(calls); F = list(csv.DictReader(open(again))); wrong = {(r["deployment"], r["file"], round(float(r["start"]), 3)) for r in F if float(r["level_again"]) < LEAST}
    high = sum(c["s"] > 100 for v in R.values() for c in v); print(f"{high} calls with a level over 100 dB, {len(F)} read again, {len(wrong)} of them fainter than {LEAST:.0f} dB")
    pairs = lambda R: [p for p in who.pairs(R) if p[4] != "row"]; P = pairs(R); say("As counted", P)
    Q = pairs({k: [c for c in v if (*k, round(float(c["t"][0]), 3)) not in wrong] for k, v in R.items()}); say("Without the calls that are too faint", Q); say("Also without the call that the finder had listed twice", [p for p in Q if abs(p[6]) > .001])
    M = list(csv.DictReader(open(mended))); near = lambda k, c, w: any(r["what"] == w and (r["deployment"], r["file"]) == k and abs(float(r["start"]) - c["t"][0]) < .003 for r in M); N = {k: [c for c in v if not near(k, c, "out")] for k, v in R.items()}; a, b = sum(map(len, R.values())), sum(map(len, N.values()))
    for r in M:
        if r["what"] == "in": g = np.array(r["gaps"].split(), float); N[r["deployment"], r["file"]].append(dict(t=float(r["start"]) + np.r_[0, np.cumsum(g)] / 1e3, g=g, s=float(r["level"])))
    for v in N.values(): v.sort(key=lambda c: c["t"][0])
    print(f"\nRead again with the right sum: {a - b} of {a} calls fall out, {sum(map(len, N.values())) - b} come in"); Q = pairs(N); say("With these calls out and in", Q); say("Also without the call that the finder had listed twice", [p for p in Q if abs(p[6]) > .001]); C = [p for p in who.pairs(N, *who.LATER)]; print(f"Control, starts 1 to 3 s apart: one call heard twice in {sum(p[4] == 'copy' for p in C)} of {len(C)}")


if __name__ == "__main__": main(*sys.argv[1:4]) if len(sys.argv) > 3 else sys.exit(__doc__)
