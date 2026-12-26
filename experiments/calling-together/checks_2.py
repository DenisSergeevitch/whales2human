"""Chosen after the second score. checks_2.py S06 retag.csv. Counts only."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import before as b  # noqa: E402
import calling_together as m  # noqa: E402

SETS = {"known": m.OLD, "new": m.NEW}
G = {}
for name, clocks in SETS.items():
    D, C = m.load(sys.argv[1], sys.argv[2], clocks)
    R = m.shared(D, clocks)
    came = []
    for r in R:
        s = [next(x[0] for x in m.rests(t, *D[t], clocks) if x[0] <= r[2] + 1e-6 and x[1] >= r[3] - 1e-6) for t in r[1]]
        came.append(abs(s[0] - s[1]))
    G[name] = D, C, R, np.array(came)

_, C, R, came = G["known"]
y = np.array([r[4] < m.TOGETHER for r in R])
k = np.array([b.cue(C, r) for r in R])
_, CN, Q, cn = G["new"]
q = np.array([b.cue(CN, r) for r in Q])
print("1. one date at a time out of the new dates: stays with a cue, chance that none ends together")
for d in m.NEW:
    i = np.array([r[0] != d for r in Q])
    print(f"   without {d}: {(q & i).sum()}, {m.fail_chance(int((q & i).sum()), int((k & y).sum()), int(k.sum())):.3f}")
print("2. new dates by window: stays with a cue of 9")
print("   " + ", ".join(f"{w} s before: {sum(b.cue(CN, r, w) for r in Q)}" for w in (120, 300, 600, 900)))
print("3. codas that both tags could share are not needed: cue only from the whale that came up later, known then new")
def later(C, D, clocks, r):
    t = max(r[1], key=lambda t: next(x[0] for x in m.rests(t, *D[t], clocks) if x[0] <= r[2] + 1e-6 and x[1] >= r[3] - 1e-6))
    return m.called(C, (t,), r[2] - b.BEFORE, r[2] + b.AFTER)
kl = np.array([later(C, G["known"][0], m.OLD, r) for r in R])
ql = np.array([later(CN, G["new"][0], m.NEW, r) for r in Q])
print(f"   known: together {(kl & y).sum()} of {y.sum()}, apart {(kl & ~y).sum()} of {(~y).sum()}; new: {ql.sum()} of {len(Q)}")
print("4. the rival on the new dates: came up within 60, 120, 300 s of each other")
print("   " + ", ".join(f"{(cn <= w).sum()} of {len(Q)}" for w in (60, 120, 300)) + ", none ended together")
print("   known dates: " + ", ".join(f"{w} s: {(y & (came <= w)).sum()} of {(came <= w).sum()} ended together" for w in (60, 120, 300)))
print("5. all nine dates: ended together after a cue %d of %d, without %d of %d" % ((k & y).sum(), k.sum() + q.sum(), (~k & y).sum(), (~k).sum() + (~q).sum()))
