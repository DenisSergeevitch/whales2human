"""Boundary and failure-injection tests. No source data needed."""
import runpy
from decimal import Decimal as D
from pathlib import Path

scope = runpy.run_path(str(Path(__file__).with_name("audit.py")))
bands, span, count_range = (scope[name] for name in ("bands", "span", "count_range"))
samples = scope["np"].zeros(382230)
assert all(span("b", D("62.1"), 0, samples).values())
assert not span("b", D(62), 0, samples)["fault_free"]
assert span("b", D(63), 0, samples)["fault_free"]
assert not span("b", D(63), 5, samples)["fault_free"]
assert not span("a", D(20480), 0, samples)["wear"]
assert span("a", D("20479.9"), 0, samples)["wear"]
assert not span("b", D(33887), 0, samples)["wear"]
assert not span("a", D(59), 0, samples)["pressure"]
samples[1000] = float("nan")
assert span("b", D(100), 0, samples) == {"pressure": False, "wear": True, "fault_free": True}
assert bands([94, 96, 98, 100, 102, 104, 106], D(100), 1) == [(-5,5)]
assert bands([94, 106], D(100), -1) == [(-5,-5),(5,5)]
assert bands([105], D(100), -1) == [(-5,-4)]
assert bands([94, 100, 106], D(100), 1, erase=True) == []
assert count_range([[(-5,D(0))], [(D(0),5)]]) == (1,2)
assert count_range([bands([95, 100, 105], D(100), 1)]) == (0,1)
print("Mask boundaries, missing pressure, offset direction, touching intervals and interior holes passed.")
