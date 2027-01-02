"""Boundary checks plus an alternative decision rule on every simulated study."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy

import numpy as np
from scipy.stats import ttest_1samp

here = Path(__file__).resolve().parent
s = runpy.run_path(str(here/"study.py"))
check = s["check"]
event, rule = s["event"], s["rule"]

# Anchor at 10 s. Skip the bin that starts at the cue.
check(list(event([2,2,9,0,1,0,2],10)) == [1,1,1,0,0], "gap, return")
check(list(event([2,2,0,0,0,0,0],10)) == [0,1,1,0,0], "no return")
check(list(event([2,2,9,4,4,2,0],10)) == [0,1,0,1,1], "double and erasable")
check(not event([2,1,0,0,0,3,3],10)[0], "pre-cue rule")
check(event([3,3,2,0,0,2,2,1],14.5)[0] == 1, "half-second edge")
check(event([3,3,2,0,0,2,2,1],14.501)[0] == 0, "later edge")
check(s["groups"]([(5,7,"a"),(3,5,"b"),(7,8,"c"),(9,9,"d")]) ==
      {"a":3,"b":3,"c":3,"d":9}, "date links")
positive = np.linspace(.01,.2,18)
check(rule(positive,positive*0)[0], "possible lead")
check(not rule(positive,positive)[0], "equal placebo")
check(not rule(positive[:14],positive[:14]*0)[0], "support")
check(rule(positive*0,positive*0)[1], "ties")
print("11 boundary and decision checks passed")

seen = 0


def alternative(x, p):
    global seen
    if x.ndim == 1:
        return rule(x, p)
    seen += len(x)
    # Direct lower-tail probabilities and actually delete every column.
    failed = (x.max(axis=1) == x.min(axis=1)) | (x.shape[1] < 15)
    small = ttest_1samp(x, 0., axis=1, alternative="greater").pvalue <= .01
    better = x.mean(axis=1) > p.mean(axis=1)
    valid = ~failed & small & better
    sub = x[valid]
    if len(sub):
        ok = np.ones(len(sub), dtype=bool)
        for j in range(sub.shape[1]):
            ok &= np.delete(sub, j, axis=1).mean(axis=1) > 0
        valid[valid] = ok
    return valid, failed


s["simulate"].__globals__["rule"] = alternative
text = StringIO()
with redirect_stdout(text):
    s["pins"]()
    east, west = s["panels"]()
    days = s["acoustic"]("entrance", east)
    s["acoustic"]("interior", west)
    s["acoustic"]("interior-disjoint", west, days)
    s["gulf"]()
check(seen == 160000, "simulation size")
check(text.getvalue() == (here/"results.txt").read_text(), "decision transcript")
print("All 40 simulated counts agree across 160000 studies using the same draws.")
