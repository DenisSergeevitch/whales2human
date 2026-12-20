"""Exercise cutoffs and information boundaries using invented records only."""
import runpy
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
Mark, Prefix = s["Mark"], s["Prefix"]
base = 55_000_000  # ms after midnight, leaves room for the oldest eligible donor
b = Mark("B", "199b", base, 10000)
a = Mark("A", "199a", base-65000, 7000)
p = Prefix(0., (0.,), 70, 0)
valid = {"A": p, "B": p}


def get(donor=a, recipient=b, shift=0):
    return s["select"]([donor, recipient], valid, "199", shift, False)


r = get()[0]
assert r.lag == 60000 and s["targets"]([r]).item() == 1
assert not get(shift=1) and not get(replace(a, width=5000))
assert not get(recipient=replace(b, width=5000))
assert get(replace(a, start=base-605000)) and not get(replace(a, start=base-605001))
last = replace(b, start=94_395_000-10000)
final_donor = replace(a, start=last.start-80000)
assert get(final_donor, last) and not get(final_donor, replace(last, start=last.start+1))
later = get(replace(a, width=20000), replace(b, width=10001))[0]
assert s["targets"]([later]).item() == 0
for kind in ("own", "without_B_x", "context"):
    assert later.features(kind) == r.features(kind)  # A censored at 5, B unknown
previous = replace(a, key="previous", start=a.start-30000)
tie = replace(a, tag="199c", key="tie")
assert not s["select"]([a, tie, b], {**valid, "tie": p}, "199", verbose=False)
bad = {**valid, "A": "few_gaps", "previous": p}
assert not s["select"]([previous, a, b], bad, "199", verbose=False)
times = np.array([0, 60, 120, 180])*1000
m = np.arange(24, dtype=float).reshape((4, 6))
before = s["movement"]((times, m), 121000)
m[2, 1:] = np.nan
m[3, :] = np.nan
assert s["movement"]((times, m), 121000) == before
assert s["movement"]((times, m), 119999) is None
t = np.r_[np.arange(1000, 3000, 20), np.arange(3000, 5000, 40)] * 10**6
flags = np.zeros(len(t))
x, _ = s["opening"](t, flags, Counter())
assert x == 1.0 and s["opening"](t[:-10], flags[:-10], Counter()) == "stale"
assert s["opening"](t[:105], flags[:105], Counter()) == "few_gaps"
assert s["opening"](t[:106], flags[:106], Counter()) == "stale"
print("Synthetic timing, censoring, tie, gap and history checks passed")
