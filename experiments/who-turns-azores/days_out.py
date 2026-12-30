"""python3 -I days_out.py REPO page68.svg : written after the score, no vote. Asked for by @vivogf in the review of #5017.

Leaves a whole day out: its codas AND its comparison cycles. The lists of alike moments and the floor of ten cycles are built anew.
azores.py only drops the day's codas and keeps its cycles in the lists of the other days."""
import sys, pathlib
E = pathlib.Path(sys.argv[1]).resolve() / "experiments"; page = sys.argv[2]
sys.argv = ["figure", str(E / "coda-then-stays")]; sys.path.insert(0, sys.argv[1]); import figure
sys.path.insert(0, str(E / "who-turns")); sys.argv = ["azores.py", "x", "y"]
import numpy as np, azores, turns
T = azores.azores(page)
for out in (None, *sorted({r.day for r in T.values()})):
    S = {k: r for k, r in T.items() if r.day != out}; C = turns.calls(S); line = []
    for k, (_, _, rule) in enumerate(turns.WAYS):
        x = turns.cases(S, C, ("own",), **rule); days, s, f, D = turns.lot(x, np.random.default_rng([turns.SEED, 0] + [1] * k), 100000); m, p, _ = turns.answer(s, f, D); line.append((m, p))
    print(f"{'all days' if out is None else 'without ' + out:17s} {len(x):2d} codas on {len(days)} days | one moment from every cycle {line[0][0]:+.4f}, chance {line[0][1]:.4f} | every minute alike {line[1][0]:+.4f}, chance {line[1][1]:.4f}")
