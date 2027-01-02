"""Print the top-level decision numbers of each placebo output.

The scorer prints its result dict pretty-printed; top-level keys sit at
exactly two spaces of indent, by-date keys deeper. Read only the shallow
lines, so no dict parsing is needed.
"""
import re
from pathlib import Path

WANT = ("n_pairs", "real_reversals", "pseudo_reversals", "G_real", "G_pseudo",
        "C", "supported")

for f in sorted(Path(__file__).parent.glob("turn-reversal-placebo-*.txt")):
    t = f.read_text(encoding="utf-8")
    vals = {}
    for key in WANT:
        m = re.search(rf'^  "{key}": (.+?)[,]?$', t, re.M)
        vals[key] = m.group(1).rstrip(",") if m else "?"
    print(f"{f.name:<38} " + " ".join(f"{k}={vals[k]}" for k in WANT))