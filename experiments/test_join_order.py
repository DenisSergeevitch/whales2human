"""Synthetic boundary checks. No whale files required."""

import math
import runpy
from pathlib import Path

code = runpy.run_path(str(Path(__file__).with_name("join_order.py")))
S, MS, Q, Call, Wait, label, weights, loss = (
    code[x] for x in ("S", "MS", "STEP", "Call", "Wait", "label", "weights", "loss")
)
at = 5 * S


def point(*times):
    return label(at, [(t, False) for t in sorted(times)], 0, 10 * S, 2 * MS, 0)


assert point(at - S) == S and point(at + S) == -S
assert point(at + 2 * MS) == "ambiguous" and point(at - 2 * MS - 1) == 2 * MS + 1
assert point(at - S - 1) == "none" and point(at - S, at + S) == "multiple"
assert label(at, [(at - S, True)], 0, 10 * S, 2 * MS, 0) == "disputed"
assert label(at, [(at - S, False)], 0, at + S - 1, 2 * MS, 0) == "edge"
b = Call(1, "tag", ("rec", "2"), False, (Q,), 2, (0, Q), None)
v = Wait(b, 10 * S, None, None)


def history(start, second):
    a = Call(2, "tag", ("rec", "1"), True, (second - start,), 2, (start, second), None)
    return weights([b, a], v, at - Q)


assert history(at, at + Q) == (1,) * 6
assert history(at - Q, at - 100 * MS) == (1, 1, 1, 1, 1, 2)
assert history(at - Q, at - 100 * MS - 1) == (1, 1, 1, 2, 1, 2)
assert history(at - 3 * S, at - 2 * S) == (1, 1, 1, 1, 2, 1)
assert math.isclose(
    loss([2.0, 3.0, 5.0], [True, False, True]), math.log((6 + 10 + 15) / 10)
)
assert loss([1, 100], [True, True]) == 0
print("Clock edges, recognition delay and tied returns passed")
