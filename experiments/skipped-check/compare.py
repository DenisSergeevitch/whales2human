"""Compare a separate recount with the main timing screen and check six unmarked pulses."""
import csv
from pathlib import Path
import sys

out = Path(sys.argv[1])


def load(name):
    with (out / name).open() as f:
        return list(csv.DictReader(f))


main = {(r["rec"], r["b"]): r for r in load("primary/forecast.csv") if r["status"] == "score"}
other = {(r["rec"], r["b2"]): r for r in load("recount/retained.csv")}
assert main.keys() == other.keys() and len(main) == 247
for key, r in main.items():
    q = other[key]
    assert (r["exposure"], r["response"]) == (q["A"], q["B"]), key
    assert (r["na"], r["nb"]) == (q["a3"], q["b3"]), key
    assert abs(float(r["ra"]) - float(q["a_ratio"])) < 1.3e-9, key
    assert abs(float(r["rb"]) - float(q["b_ratio"])) < 1.3e-9, key
cases = [r for r in main.values() if r["exposure"] == "skip"]
assert len(cases) == 9
assert sum(float(r["end_slot"]) < float(r["nextB"]) < float(r["nextA"]) for r in cases) == 7
assert sum(r["response"] == "on" for r in cases) == 5
assert all(float(r["dueB"]) < float(r["nextA"]) for r in cases)
print("Same 247 forecasts and next marks. Nine gaps, seven B first after slot close, five on time.")

hits = [float(r["t"]) for r in load("overlap/power.csv") if r["selected"] == "1"]
matches = [float(r["t"]) for r in load("primary/pulse-search.csv")
           if r["band"] == "3000" and float(r["ms"]) == 5 and r["unmarked"] == "1"
           and 29.5795 < float(r["t"]) < 30.502]
assert len(hits) == len(matches) == 6
assert max(abs(u-v) for u, v in zip(sorted(hits), sorted(matches))) < 1.01 / 60000
print("Six peaks from both searches agree within one 60 kHz sample (rounded).")
