#!/usr/bin/env python3
"""Beside the verdicts, without a vote: who clicks at each place?

    python3 who_clicks.py FOLDER        the same tables as for count_steps.py

The programs take every clicker for a sperm whale. A sperm whale that hunts clicks once or twice a second, and its clicks are loudest below 25 kHz. Dolphins and beaked whales are brighter, machines are faster.
So a line *sounds like a sperm whale* if it has at most FAST clicks a minute and the loudest of the six bands of tones lies below 25 kHz. This is a rough sieve and no proof.

Written on 27 December 2026, while the new sound was still being read, and tried on the tables of the rehearsal alone.
"""
import sys
from collections import defaultdict
import numpy as np
import count_steps as c

FAST, EDGE = 130, "3 to 6,6 to 10,10 to 16,16 to 25,25 to 40,40 to 60".split(",")


def main():
    R = [r for r in c.table("recordings") if not r["error"]]; place = {r["recording"]: r["place"] for r in R}; L = c.group(c.table("lines"), "recording"); n = lambda v, s: sum(q["sense"] == s for q in v)
    clean = {k for k, v in L.items() if n(v, "1") >= c.LINES and n(v, "-1") <= c.TURNED * n(v, "1")}; M = defaultdict(list); [M[r["recording"], r["whale"]].append(r) for r in c.table("minutes")]
    W = [dict(rec=k, place=place[k], clean=k in clean, pace=float(np.median([float(m["clicks"]) for m in v])), band=int(np.argmax(np.mean([[float(m[f"band{i}"]) for i in range(6)] for m in v], 0)))) for (k, _), v in M.items()]
    for w in W: w["whale"] = w["pace"] <= FAST and w["band"] < 4
    print(f"Lines of three minutes or more, by place. Like a sperm whale: at most {FAST} clicks a minute, the loudest tones below 25 kHz\n\nColumns: recordings, lines | clicks a minute: a tenth of the lines has fewer, half, a tenth has more | loudest band in kHz, of 100 lines | like a sperm whale: of all, of those in clean recordings")
    for p in [p for p in c.ORDER if any(w["place"] == p for w in W)]:
        q = [w for w in W if w["place"] == p]; k = [w for w in q if w["clean"]]; a = np.percentile([w["pace"] for w in q], (10, 50, 90)); b = np.bincount([w["band"] for w in q], minlength=6) / len(q) * 100
        print(f"   {p:13s} {len({w['rec'] for w in q}):6d} {len(q):8d} | {a[0]:6.0f} {a[1]:6.0f} {a[2]:6.0f} | " + ", ".join(f"{e}: {v:.0f}" for e, v in zip(EDGE, b)) + f" | {sum(w['whale'] for w in q)} of {len(q)}, {sum(w['whale'] for w in k)} of {len(k)}")
    o = c.whales_away(clean, place); k = [w for w in W if w["clean"]]; assert [x[0] for x in o] == [w["rec"] for w in k]; d, y = (np.array([x[i] for x in o]) for i in (2, 3)); like = np.array([w["whale"] for w in k]); g = np.unique([w["place"] for w in k], return_inverse=True)[1]; at = np.array([w["place"] for w in k])
    print("\nStep 3 with these lines only (clean recordings): rank correlation of distance and high tones")
    for name, i in (("all", np.ones(len(k), bool)), ("like a sperm whale", like), ("not like one", ~like)): print(f"   {name:20s} {i.sum():4d} lines {c.tie(d[i], y[i], g[i]) if i.sum() > 5 else np.nan:+.2f}")
    for p in [p for p in c.ORDER if p in at]: i, j = at == p, (at == p) & like; print(f"   {p:20s} all {i.sum():4d} {c.tie(d[i], y[i], g[i]) if i.sum() > 3 else np.nan:+.2f}   like a sperm whale {j.sum():4d} {c.tie(d[j], y[j], g[j]) if j.sum() > 3 else np.nan:+.2f}")


if __name__ == "__main__": main()
