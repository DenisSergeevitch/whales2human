"""Bounds on the number of deleted rows needed to admit a rival at 1 ms."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import grid, inputs
from matching import ordered


def losses(edges, t, e):
    original = ordered(edges, t)
    assert original.forced == original.possible and e not in original.possible

    def before(x, y):
        return t[x[0]] < t[y[0]] and t[x[1]] < t[y[1]]

    left = {r for r in edges if before(r, e)}
    right = {r for r in edges if before(e, r)}
    through = 1 + ordered(left, t).size + ordered(right, t).size
    assert through == 1 + grid(left, t)[0] + grid(right, t)[0]
    gap = original.size - through
    conflicts = original.forced - left - right
    separate = sum(not set(r).intersection(e) for r in conflicts)
    witness = {"possible": [], "forced": []}
    for side in (0, 1):
        for keep in [None, *sorted(conflicts)]:
            deleted = {r[side] if r[side] not in e else r[1-side]
                       for r in conflicts if r != keep}
            assert deleted.isdisjoint(e)
            remaining = {r for r in edges if deleted.isdisjoint(r)}
            best = ordered(remaining, t)
            assert best == grid(remaining, t)
            for key in witness:
                if e in getattr(best, key):
                    witness[key].append(len(deleted))
    low = (gap, gap + 1)
    high = tuple(min(witness[k], default=None) for k in ("possible", "forced"))
    assert all(h is None or h >= l for h, l in zip(high, low))
    return original.size, through, len(conflicts), separate, *low, *high


if __name__ == "__main__":
    print("date rival_ms K L incompatible nonincident lower_possible lower_forced",
          "witness_possible witness_forced")
    for day, ref, time, weights in inputs(Path(sys.argv[1])):
        graph = {e for e, d in weights.items() if d <= 1}
        assert ordered(graph, time).forced == graph & ref
        for e in sorted(graph - ref, key=weights.get):
            print(day, f"{float(weights[e]):.5f}", *losses(graph, time, e))
