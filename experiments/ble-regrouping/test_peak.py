"""Offline equivalence check on repeated differences, close peaks and ties."""

import importlib.util
import random
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("regroup", Path(__file__).with_name("regroup.py"))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
p = g.original(Path(sys.argv[1]))
rng = random.Random(3063)
for j in range(250):
    x = sorted(rng.sample(range(0, 60_000_000, 1000), rng.randrange(1, 101)))
    shift = rng.choice([-2_000_000, -1_999_999, 30_000, 0, 100_000, 100_001, 1_999_999, 2_000_000])
    y = sorted({v + shift + rng.choice([0, 0, 0, 0, 1, 29999, 30000, 100000, 100001]) for v in x})
    for n in (1, 6, 12):
        assert g.fast_peak(x, y, n, p) == p.detect(x, y, n)
print("750 matched peak checks")
