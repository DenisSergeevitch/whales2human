#!/usr/bin/env python3
"""When whales at the surface leave after a call, and the line of the first six minutes without one tag. Looked at after the count of plan.md, so no test.

    python3 when.py S19A.csv S06

S06: the folder with the prh files. Uses turns.py beside it: its calls, its alike moments, its rules. Prints sums only.
"""
import pathlib, sys
if "--help" in sys.argv or len(sys.argv) != 3: raise SystemExit(__doc__)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, turns


def leaves(a, b): return lambda r, t: float(((r.gone > t + 60 * a) & (r.gone <= t + 60 * b)).any())


T = turns.load(*sys.argv[1:]); C = turns.calls(T); twin = turns.linked(T, C); WINDOWS = (0, 6), (6, 12), (12, 18), (0, 18)
for name, who in turns.QUESTIONS:
    seen, foretold, place = [], [], []
    for i, (tag, m, w, _) in enumerate(C):
        if w != who or T[tag].state[m] != turns.REST: continue
        A = turns.alike(T, tag, m)
        if len(A) < 10: continue
        place.append(i); seen.append([leaves(*x)(T[tag], m) for x in WINDOWS]); foretold.append([np.mean([np.mean([leaves(*x)(T[g], int(t)) for t in j]) for g, j in A]) for x in WINDOWS])
    once = [k for k, i in enumerate(place) if twin.get(i) not in place[:k]]; s, f = np.array(seen), np.array(foretold)
    print(f"{name}: {len(s)} calls while the whale is at the surface, on {len({T[C[i][0]].day for i in place})} days")
    for k, (a, b) in enumerate(WINDOWS): print(f"  leave the surface {a:2d} to {b} minutes later: {s[:, k].sum():.0f}, foretold {f[:, k].sum():.1f}   (one coda on two tags counted once: {s[once, k].sum():.0f}, foretold {f[once, k].sum():.1f})")
print("\nnet way in the first six minutes, one moment from every cycle"); early = lambda r, t: r.net(t, 0, 360)
for name, who in turns.QUESTIONS:
    turns.line(name, turns.cases(T, C, (who,), early), np.random.default_rng(turns.SEED))
    if who == "other": turns.line("   without 133b", turns.cases(T, C, (who,), early, keep=lambda T, tag, m: tag != "sw16_133b"), np.random.default_rng(turns.SEED))
