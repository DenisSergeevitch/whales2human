"""Post hoc: when does effort rise around a call? Effort by second against 60 to 20 s before the call.

Usage: python3 -I experiments/woken/course.py S19A.csv S06_DIR
Moments shallower than 2 m are left out. Mean over dates with three calls or more.
"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
tags = m.read(*sys.argv[1:3])


def show(select, name, lags=range(-12, 16)):
    dates = {}
    for tag, t in tags.items():
        for a, e in select(t):
            if a < 80 or e + 40 > t.n:
                continue
            base = np.log(t.effort[a - 60:a - 20].mean())
            v = [np.log(t.effort[a + k]) if t.depth[a + k] >= 2 else np.nan for k in lags]
            dates.setdefault(tag[:-1], []).append(np.array(v) - base)
    d = np.array([np.nanmean(v, 0) for v in dates.values() if len(v) >= 3])
    print(f"{name}: calls {sum(map(len, dates.values()))}, dates {len(d)}")
    print("  second", " ".join(f"{k:5}" for k in lags))
    print("  effort", " ".join(f"{x:5.2f}" for x in np.exp(np.nanmean(d, 0))))


def opening(who):
    """Calls after 10 s without any listed coda."""
    def select(t):
        for k, (a, e, f) in enumerate(zip(t.on, t.off, t.focal)):
            quiet = not np.any((np.arange(len(t.on)) != k) & (t.on <= a) & (t.off > a - 10))
            if f == who and int(a) < t.n and quiet and t.under[int(a)]:
                yield int(a), int(np.ceil(e))
    return select


def reply(t):
    """Calls of the wearer with a call of another whale, and none of its own, in the 15 s before."""
    own = t.on[t.focal == 1]
    for a, e, f in zip(t.on, t.off, t.focal):
        if f == 1 and int(a) < t.n and t.under[int(a)] and not np.any((own > a - 15) & (own < a)) and np.any((t.on < a) & (t.on > a - 15) & (t.focal == 0)):
            yield int(a), int(np.ceil(e))


show(opening(1), "The wearer breaks a silence")
show(reply, "The wearer joins after another whale")
show(opening(0), "Another whale breaks a silence")
