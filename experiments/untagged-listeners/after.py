"""Looked at after the score. How firm is the no, and what about the calls that are missing after a departure?

python3 -I after.py PHOTOGRAPHS S19A DIVES DEPLOYMENTS      (leave.py beside it)"""
import importlib.util, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location("leave", os.path.join(os.path.dirname(os.path.abspath(__file__)), "leave.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W, rng = m.World(*sys.argv[1:5]), np.random.default_rng(2); E = W.events; T = W.table(E); seen = sum(v for _, v, *_ in T)
print("How likely are %g or more departures with a call, if whales leave less often after one?" % seen)
for w in (.115, .017, .28, .457, .7):
    print(f"  {w:5.3f} times as often: {(m.null(T, rng, weight=w) >= seen - 1e-9).mean():.3f}")
print("\nIf the clocks of tags and camera were off by some seconds")
for x in (-90, -60, -30, 30, 60, 90):
    keep = dict(W.call); W.call = {k: c + x for k, c in keep.items()}; m.row(f"calls {x:+d} s", W.table(E), rng); W.call = keep
print("\nCalls in the minutes AFTER a departure")
for w in (60, 120, 300, 600):
    m.row(f"{w // 60} min", W.table(E, win=w, after=True), rng)
m.row("5 min, any whale's calls", W.table(E, after=True, own=False), rng); m.row("5 min, state not alike", W.table(E, after=True, state=False), rng); m.row("5 min, one known time", W.table([e for e in E if len(e["t"]) == 1], after=True), rng)
d = sorted({e["day"] for e in E}); p = []
for x in d:
    A = W.table([e for e in E if e["day"] != x], after=True); p.append(m.low(m.null(A, rng), sum(v for _, v, *_ in A)))
print(f"  5 min, without any one day: p {min(p):.3f} to {max(p):.3f}, largest without {d[int(np.argmax(p))]}")
A = W.table(E, after=True); q = np.array([h.mean() for _, _, h, _ in A]); by = {}
for (e, *_), v in zip(A, q):
    by[e["day"]] = by.get(e["day"], 0) + v
print("  expected calls after a departure, by day:", ", ".join(f"{k} {v:.1f}" for k, v in by.items() if v > .05))
