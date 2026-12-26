"""Synthetic checks for the future-mark and exact-boundary rules."""
from decimal import Decimal as D
from pathlib import Path
import runpy
from unittest.mock import patch

import numpy as np

api = runpy.run_path(str(Path(__file__).with_name("score.py")))
Row = api["Row"]
build = api["build"]
design = api["design"]


def row(line, role, points):
    clicks = list(map(D, points.split()))
    return Row(line, "sw114b", "test", role, len(clicks), clicks,
               [y-x for x, y in zip(clicks, clicks[1:])])


history = [row(1, "B", "95 95.1 95.2"), row(2, "B", "97 97.1 97.2")]
a = row(3, "A", "99.8 99.9 100 100.16")
later_a = row(3, "A", "99.8 99.9 100 100.13")
b = row(4, "B", "100.125 100.138 100.148")
followup = row(5, "?", "101")

with patch.dict(build.__globals__, {"get_pressure": lambda *_: np.repeat(10., 1200)}):
    regular, _ = build(history + [a, b, followup], None)
    revised, _ = build(history + [later_a, followup], None)
    tied, _ = build(history + [a, row(6, "B", "100.16 100.17"), followup], None)
    exact = row(3, "A", "99.8 99.9 100 100.127")
    boundary, _ = build(history + [exact, b, followup], None)
    shifted = row(3, "A", "99.8 99.9 100 100.1269")
    within, _ = build(history + [shifted, b, followup], None)

assert len(regular) == len(revised) == len(tied) == 1
keys = ("t", "p", "prev", "end", "cycle", "others", "own")
assert [regular[0][key] for key in keys] == [revised[0][key] for key in keys]
_, original_features, original_events, original_exp = design(regular)
_, revised_features, _, revised_exp = design(revised)
assert np.array_equal(original_features, revised_features[:len(original_features)])
assert np.array_equal(original_exp[:-1], revised_exp[:len(original_exp)-1])
assert original_exp[-1] == 0 and original_events[-1] and original_features[-1, 11] == 1
assert regular[0]["witness"] == [True, True]
assert revised[0]["reason"] == "A click" and revised[0]["witness"] == [False, False]
assert tied[0]["reason"] == "stop tie"
# Exactly 2 ms passes order but fails the inclusive shared-click veto.
assert boundary[0]["order_margin"] == D(".002") and not boundary[0]["witness"][0]
assert within[0]["order_margin"] < D(".002") and not within[0]["witness"][0]
print("Future marks, deadline boundary, simultaneous stops and witness margins checked.")
