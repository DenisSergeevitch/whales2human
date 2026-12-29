"""Small deterministic tests on invented marks, including a positive control."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import scan


def example(a, b):
    clicks = sorted([(t, 0, 20, .8, False) for t in a] + [(t, 80, 20, .8, False) for t in b])
    pairs, _ = scan(clicks, 100)
    return next(r for (_, x, _, u, v), (_, _, r) in pairs.items()
                if x == a[-1] and u == 0 and v == 80)


a = [33, 38.7, 44.2, 50.4]
b = [7, 14, 21, 28, 35, 42, 49]
good = example(a, b + [56, 63.75])
assert good["win"] and good["late"][1] < 1e-10
assert not example(a, b + [56, 63])["win"]
assert example(a, b + [55, 62])["outcome"] == "bridge-shift"
assert example(a, b)["outcome"] == "no-bridge"
assert example(a, [x - 1 for x in a])["lag"] is not None
print("Matched change, unchanged pace, early change, missing bridge and delayed copy passed.")
