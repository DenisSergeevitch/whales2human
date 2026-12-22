"""Post hoc: is the movement before a call a step, or the phase of the dive?

Usage: python3 -I experiments/moved-first/phase.py S19A.csv S06_DIR
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
tags = s.read(*sys.argv[1:3])
rng = np.random.default_rng(2)


def rank(v, others):
    return np.mean(others < v) + np.mean(others == v) / 2 - .5


def line(rows, k=4000):
    """Mean rank of the starts and p from one random quiet moment for every start."""
    real = np.mean([rank(h, o) for h, o in rows])
    null = np.zeros(k)
    for _, o in rows:
        r = np.searchsorted(np.sort(o), o, "left") / 2 + np.searchsorted(np.sort(o), o, "right") / 2
        null += rng.choice(r / len(o) - .5, k)
    return f"{100 * real:+5.1f} (p {(1 + np.sum(np.abs(null / len(rows)) >= abs(real))) / (k + 1):.4f}, n {len(rows)})"


for who, label in ((0, "another whale"), (1, "the wearer")):
    ev = [(name, t, a) for name, t in tags.items() for a in t.starts(who)[0] if t.ranks(a)]
    speed = lambda t, q, back: (t.depth[np.clip(q - back + 8, 0, t.n)] - t.depth[np.clip(q - back, 0, t.n)]) / 8
    print(f"\nCalls of {label}: {len(ev)}")
    d = np.array([t.depth[a] for _, t, a in ev])
    v = np.array([speed(t, a, 9) for _, t, a in ev])
    print("  depth at the start, quartiles", np.round(np.quantile(d, [.25, .5, .75])), "| going down over 0.3 m/s", int(np.sum(v > .3)), "up", int(np.sum(v < -.3)), "level", int(np.sum(np.abs(v) <= .3)))
    q = [np.mean([(np.mean(speed(t, t.matched(a), 9) > .3), np.mean(speed(t, t.matched(a), 9) < -.3)) for _, t, a in ev], 0)]
    print("  share of quiet moments going down and up", np.round(q[0], 2), "share of starts", np.round([np.mean(v > .3), np.mean(v < -.3)], 2))
    print("  rank of absolute depth change, by seconds before the start")
    for back in (129, 99, 69, 39, 24, 9, -1, -16, -31, -61):
        print(f"    {-back:+4} s", line([(abs(speed(t, a, back)), np.abs(speed(t, t.matched(a), back))) for _, t, a in ev]))
    print("  depth change just before, among quiet moments alike in depth change half a minute earlier (within 0.25 m/s, same sign)")
    for early in (39, 24):
        rows = [(abs(speed(t, a, 9)), np.abs(speed(t, m, 9))) for _, t, a in ev if len(m := (q := t.matched(a))[np.abs(speed(t, q, early) - speed(t, a, early)) <= .25]) >= 10]
        print(f"    {early} s earlier", line(rows))
    for name, test in (("shallower than 20 m", d < 20), ("20 m to 200 m", (d >= 20) & (d < 200)), ("deeper", d >= 200)):
        rows = [(abs(speed(t, a, 9)), np.abs(speed(t, t.matched(a), 9))) for (_, t, a), ok in zip(ev, test) if ok]
        if len(rows) > 4:
            print(f"  {name:20}", line(rows))
