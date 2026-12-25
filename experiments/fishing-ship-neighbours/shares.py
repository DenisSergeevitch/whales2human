"""Two statements of the result page that had no program. Added after the score, at the request of @DenisSergeevitch.

python3 -I shares.py LINES.tsv PRESENT.tsv > shares.txt

1. Share of watched lines with sperm whales, with and without killer whales at the same line.
2. After a line with sperm whales: are they noted again at the lines of the same trip in the next five hours? If observers miss single lines
   at random, a share q of them, no more than 1 - q can have them again, even if the whales never go. That holds for the share of LINES.
   The share of CASES with at least one such line, which the page first used, gives no such limit: several lines are several chances.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import load, watched

for name, path in (("all rows, as scored", sys.argv[1]), ('without "absent" rows', sys.argv[2])):
    trips = load(path)
    print("==", name)
    for kw in (True, False):
        s = [x.sperm > 0 for t in trips for i, x in enumerate(t) if watched(t, i) and (x.killer > 0) == kw]
        print(f"watched lines {'with' if kw else 'without'} killer whales {len(s)}, with sperm whales {sum(s)} = {np.mean(s):.3f}")
    for only_clear in (False, True):
        by, any_, cases = np.zeros((len(trips), 2)), 0, 0
        for n, t in enumerate(trips):
            for i, x in enumerate(t):
                again = [y.sperm > 0 for y in t[i + 1:] if y.time - x.time <= 5 and not (only_clear and y.killer)] if x.sperm else []
                if again:
                    by[n] += sum(again), len(again)
                    any_ += any(again)
                    cases += 1
        rng = np.random.default_rng(1)
        d = [np.divide(*by[rng.integers(0, len(by), len(by))].sum(0)) for _ in range(2000)]
        a, b = by.sum(0)
        print(f"lines up to 5 h after a line with sperm whales{', without killer whales' if only_clear else ''}: sperm whales again at {a:.0f} of {b:.0f} = {a / b:.3f} "
              f"(95% {np.quantile(d, .025):.3f} to {np.quantile(d, .975):.3f}, whole trips drawn); at least one such line in {any_} of {cases} cases = {any_ / cases:.3f}")
