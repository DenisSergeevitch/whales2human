"""Post hoc timer diagnostic on the frozen T-684 second-click sample."""
import runpy
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

original = runpy.run_path(str(Path(__file__).with_name("opening_memory.py")))
marks = {i: list(accumulate([Decimal(r["TsTo"])] + [
    Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]))
    for i, r in original["rows"].items()}

for ms in (400, 200, 600):
    wait = Decimal(ms)/1000
    kept = []
    for tag, cases in original["cases"].items():
        for old, b, a, y in cases:
            times = marks[a.line]
            stop = next(t+wait for t in times[1:] if not any(t < s <= t+wait for s in times))
            if y.t-stop < Decimal("0.1"):
                continue
            rec = original["rows"][a.line]["REC"]
            if any(a.t <= t <= stop for c in original["groups"][rec]
                   if c.line != a.line for t in marks[c.line]):
                continue
            p = min([b, old], key=lambda c: abs(a.gap-c.gap)).n
            result = tag, abs(p-y.n), abs(b.n-y.n), int(times[-1] > stop)
            kept.append(result)
            print("return", ms, a.line, *result)
    for skip in ("none", "061b"):
        sample = [r[1:] for r in kept if r[0] != skip]
        print("timer", ms, "omit", skip, len(sample), *map(sum, zip(*sample)))
