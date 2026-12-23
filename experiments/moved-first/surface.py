"""Post hoc: does the link survive when moments at the surface, where a tag hears badly, are left out?

Usage: python3 -I experiments/moved-first/surface.py S19A.csv S06_DIR
"""
import contextlib
import importlib.util
import io
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("phase", pathlib.Path(__file__).with_name("phase.py"))
ph = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(ph)
tags, line = ph.tags, ph.line
speed = lambda t, q, back: (t.depth[np.clip(q - back + 8, 0, t.n)] - t.depth[np.clip(q - back, 0, t.n)]) / 8


def top(t, q):
    """Shallowest depth in the 10 s before each moment."""
    return np.min([t.depth[np.clip(np.asarray(q) - k, 0, t.n)] for k in range(11)], 0)


for who, label in ((0, "another whale"), (1, "the wearer")):
    ev = [(n, t, a) for n, t in tags.items() for a in t.starts(who)[0] if t.ranks(a)]
    print("Calls of", label)
    print("  at the surface (shallower than 2 m within 10 s):", f"starts {np.mean([top(t, a) < 2 for _, t, a in ev]):.2f}", f"quiet moments {np.mean([np.mean(top(t, t.matched(a)) < 2) for _, t, a in ev]):.2f}")
    for floor in (0, 2, 5, 10):
        for near in (None, 1.5):
            rows, days = [], {}
            for n, t, a in ev:
                m = t.matched(a)
                m = m[top(t, m) >= floor] if floor else m
                if near:
                    m = m[np.abs(np.log(np.maximum(t.depth[m], .5) / max(t.depth[a], .5))) <= np.log(near)]
                if (floor and top(t, a) < floor) or len(m) < 15:
                    continue
                rows.append((abs(speed(t, a, 9)), np.abs(speed(t, m, 9))))
                days.setdefault(n[:-1], []).append(ph.rank(*rows[-1]))
            up = [np.mean(v) for v in days.values()]
            print(f"  never above {floor:2} m, {'depth within a factor of 1.5' if near else 'depth within 100 m':28}", line(rows), f"dates above zero {sum(x > 0 for x in up)}/{len(up)}")

print("All three measures of the plan with starts and quiet moments never above 2 m")
for who, label in ((0, "another whale"), (1, "the wearer")):
    for when in ("before", "after"):
        rows = [[], [], []]
        for t in tags.values():
            for a, end in zip(*t.starts(who)):
                if not t.ranks(a) or top(t, a) < 2:
                    continue
                m = t.matched(a)
                m = m[top(t, m) >= 2]
                here = t.window([a - 9 if when == "before" else end + 1])
                there = t.window(m + (-9 if when == "before" else 1))
                there = there[:, np.isfinite(there).all(0)]
                if there.shape[1] >= 15 and np.isfinite(here).all():
                    for i in range(3):
                        rows[i].append((here[i, 0], there[i]))
        print(f"  {when:6} the call of {label:13}", " | ".join(f"{n} {line(r)}" for n, r in zip(ph.s.NAMES, rows)))
