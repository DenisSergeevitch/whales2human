"""Looked at after the score. How firm is the no, and how firm is the row "together within 1 minute" that points the other way?

python3 -I after.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS      (along.py beside it)"""
import importlib.util, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location("along", os.path.join(os.path.dirname(os.path.abspath(__file__)), "along.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W = m.World(*sys.argv[1:5]); C = W.cases(); Q = lambda C, **k: [W.cue(c, **k) for c in C]; J = lambda C, tol: [W.joint(c, tol) for c in C]
print("How close is together? The planned cue, every limit")
for tol in (15, 30, 45, 60, 75, 90, 120, 180, 240, 300):
    m.row(f"within {tol} s", C, Q(C), J(C, tol))
print("\nWithin 60 s, as in T-1710")
K = W.cases(company=True); m.row("with another named whale in the 30 min before", K, Q(K), J(K, 60))
S = [c for c in C if c[0] not in m.s.GAP]; m.row("without the three days with two cameras", S, Q(S), J(S, 60))
m.row("a call of any whale", C, Q(C, own=False), J(C, 60)); m.row("a call in the 10 min before leaving", C, Q(C, span=lambda x, up: (x - 600, x)), J(C, 60))
A = W.cases(boat=900); m.row("boat there in the 15 min before", A, Q(A), J(A, 60))
for d in sorted({c[0] for c in C}):
    S = [c for c in C if c[0] != d]; B = [c for c in C if c[0] == d]
    if any(J(B, 60)) or any(Q(B)):
        m.row("without " + d, S, Q(S), J(S, 60))
print("\nThe window for the call, minutes before and after coming up, together within 1 and 2 min")
for a, b in ((5, 1), (10, 0), (10, 1), (10, 3), (15, 1), (20, 1), (30, 1)):
    for tol in (60, 120):
        m.row(f"{a} before to {b} after, within {tol} s", C, Q(C, span=lambda x, up: (up - 60 * a, min(up + 60 * b, x))), J(C, tol))
print("\nIf the odds are 8.5 or 36, how often is the planned count as low as the one seen?")
B = m.strata(C, Q(C), J(C, 120)); seen = sum(k and j for k, j in zip(Q(C), J(C, 120)))
for o in (2, 4, 8.5, 36):
    x, p = m.spread(B, o); print(f"  odds x{o}: {p[x <= seen].sum():.3f}")

# asked for in review by @DenisSergeevitch: the plan names a check "from surfacing to leaving". The row of along.py begins a minute later
print("\nA call from surfacing to leaving, the window named in the plan")
for tol in (120, 60):
    m.row(f"from surfacing, within {tol} s", C, Q(C, span=lambda x, up: (up, x)), J(C, tol))
