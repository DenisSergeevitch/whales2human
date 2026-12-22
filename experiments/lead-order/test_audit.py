"""Small, deterministic regression checks. No field data needed."""

import runpy
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pandas as pd

if not __debug__:
    raise RuntimeError("Run tests without -O")

M = runpy.run_path(str(Path(__file__).with_name("audit.py")))
W = 60000
f, b, zero = M["LAWS"]
law = M["law"]
assert law(f, 25000) == law(b, 25000) == law(zero, 25000)
assert law(f, 0) == law(b, 0) != law(zero, 0)
assert law(f, 1000) != law(b, 1000)
assert law(f, 57000) != law(b, 57000)
for rule, p in [(f, Fraction(4, 5)), (b, Fraction(1, 5)), (zero, 0)]:
    assert M["recover"](rule) == p
print("model tests passed")

for delta in (6200, 25000, 35000, 53800):
    example = [0, W, 3 * W]
    second = [delta, delta + W, delta + 2 * W]
    result = M["witness"](example, second)
    assert result[:2] == (4, 2), result
    assert result[-3:] == ((2, 0), (0, 2), (0, 0))
assert M["witness"]([0], [W]) is None
print("world tests passed")

minutes = pd.DataFrame(
    {
        "ind": ["sw19_a", "sw19_a", "sw19_b"],
        "datetime": [0, 60, 60],
        "BUZZ_pres": [0, 1, 0],
        "use": [1, 1, 1],
    }
)
assert M["shared"](minutes, "a", "b", True) == [[(W, 1, 0)], [(W, 0, 0)]]
for invalid in (
    minutes.assign(datetime=[0, 60, 61]),  # Only a partial minute overlaps.
    minutes.assign(datetime=[0, 60, 30]),  # No full A minute inside B's span.
    minutes.assign(use=[1, 1, 0]),  # No eligible B entries.
):
    try:
        M["shared"](invalid, "a", "b", True)
    except ValueError as exc:
        assert str(exc) == "no shared coverage"
    else:
        raise AssertionError("expected no shared coverage")

assert M["bounds"]([0], [0], W) == (0, 1)
assert M["bounds"]([0], [1000], 1000) == (1, 1)
assert M["bounds"]([0], [10000], 1000) == (0, 1)
assert M["bounds"]([0], [11000], 1000) == (0, 0)
assert M["bounds"]([0], [-1000], 1000) == (0, 0)
assert M["ordered"]([0], [0, 1, 10000, 10001]) == 2
print("boundary tests passed")

if __name__ == "__main__" and len(sys.argv) > 1:
    text = subprocess.check_output(
        [
            sys.executable,
            "-I",
            str(Path(__file__).with_name("audit.py")),
            *sys.argv[1:],
        ],
        text=True,
    )
    print(text)
    assert text.count("world ") == 4 and text.count("fine ") == 5 and "pooled " in text
    assert "construction totals 4 4034 1200 462 235" in text
    assert (
        "pooled 30 [(60000, 0, 424), (10000, 0, 97), (1000, 28, 30), (100, 30, 30)]"
        in text
    )
    assert "stress agreement [27, 0, 0, 25, 27] True" in text.splitlines()
    assert "stress omit199 [5, 0, 0, 5, 5] too few" in text.splitlines()
    assert "one-second miss" in text
