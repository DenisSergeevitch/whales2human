#!/usr/bin/env python3
"""After two quick calls from directions close together off Hawaii, does the third call come back towards the first one? If two neighbours take turns there, it should.

    python3 third.py known-voices.csv       without sound, needs the tables of T-1539 in ../ (work.py copies them)

The question and its rules are those of @abarsegov (pull request 3086, 26 December 2026). This program is our own, written from the words there. Written after the count, no vote.
A pair: two clear calls one after the other (direction.py), both with a voice, their delays more than .05 and up to .3 ms apart. The third call: the next clear call, if it begins within 10 s after the end of the second and does not overlap it. The forecast knows only the two voices: the third call comes from nearer the first if they are alike by less than .5, from nearer the second otherwise.
"""
import sys
import numpy as np
from collections import defaultdict
import direction as d, next as nx, voice

WAIT, NEAR, ALIKE = 10., .05, .5          # s, ms, likeness


def main(voices):
    R, _ = d.tables(); _, clear = d.rules(R); V = [(r["encounter"], r["start"], r) for r in nx.tables(voices)]; at = {(e, s): i for i, (e, s, _) in enumerate(V)}; O, Q = (voice.read([r[k] for _, _, r in V]) for k in ("odd", "even")); by = defaultdict(list)
    for r in R:
        if clear(r): by[r["encounter"]].append(r)
    for name, (lo, hi) in ((".6 to 2.5 s", d.SHORT), ("2.5 to 10 s", d.LONG)):
        n = dict.fromkeys(("pairs", "none in time", "overlapped", "no direction", "nearer the first", "nearer the second", "as near to both", "forecast right"), 0)
        for e, v in by.items():
            v.sort(key=lambda r: float(r["start"])); a, b, m = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms")); u = [at.get((e, r["start"])) for r in v]
            for i in range(len(v) - 1):
                if not lo <= a[i + 1] - b[i] < hi or None in (u[i], u[i + 1]) or not NEAR < round(abs(m[i] - m[i + 1]), 6) <= d.SAME: continue
                n["pairs"] += 1; j = i + 2
                if j == len(v) or a[j] - b[i + 1] > WAIT: n["none in time"] += 1
                elif a[j] < b[i + 1]: n["overlapped"] += 1
                elif {"endfire", "turning"} & set(v[j]["flags"].split()): n["no direction"] += 1
                else:
                    x, y = abs(m[j] - m[i]), abs(m[j] - m[i + 1]); where = "nearer the first" if x < y else "nearer the second" if y < x else "as near to both"; n[where] += 1
                    n["forecast right"] += where == ("nearer the first" if (O[u[i]] @ Q[u[i + 1]] + Q[u[i]] @ O[u[i + 1]]) / 2 < ALIKE else "nearer the second")
        k = sum(n[q] for q in ("nearer the first", "nearer the second", "as near to both"))
        print(f"Two calls {name} apart, from neighbouring directions: {n['pairs']} pairs. No clear call within {WAIT:.0f} s after {n['none in time']}, overlapped {n['overlapped']}, direction of no use {n['no direction']}\n   the third call after the other {k}: nearer the first {n['nearer the first']}, nearer the second {n['nearer the second']}, as near to both {n['as near to both']}. Forecast from the two voices right: {n['forecast right']}")


if __name__ == "__main__": main(sys.argv[1])
