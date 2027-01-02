"""Post hoc Student-t sensitivity for the frozen date calibration."""
import importlib.util
import json
import math
from pathlib import Path
import sys
from statistics import mean, stdev

spec = importlib.util.spec_from_file_location("frozen", Path(__file__).with_name("score.py"))
frozen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frozen)
with open(sys.argv[1], encoding="utf-8") as f:
    cases = [r for r in json.load(f).values() if r.get("composition") == "included"]
largest = frozen.largest_date(cases)
# One-sided 95% Student-t quantiles, df 17 and 16.
critical = {18: 1.73960673, 17: 1.74588368}


def reject_t(deltas):
    n = len(deltas)
    return n >= 2 and mean(deltas) - critical[n] * stdev(deltas) / math.sqrt(n) > 0


for label, subset in (("all", cases), ("without largest", [r for r in cases if r["date"] != largest])):
    for name, rule in (("frozen", frozen.reject), ("post hoc t", reject_t)):
        frozen.reject = rule
        print(label, name, frozen.calibration(subset), flush=True)
    # Restore the original normal cutoff for the next comparison.
    frozen.reject = lambda d: len(d) >= 2 and mean(d) - 1.645 * stdev(d) / math.sqrt(len(d)) > 0
