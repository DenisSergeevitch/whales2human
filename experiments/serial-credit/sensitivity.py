"""Post hoc interpolation. See sensitivity.md."""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


def net(groups, base, extreme=None, w=0):
    total = 0.
    for (p, n, m), count in groups.items():
        def blend(k):
            a = score.joint(p, k, *base)
            b = score.joint(p, k, *(extreme or base))
            return {key: (1-w)*a[key] + w*b[key] for key in a}

        left, right = blend(n), blend(m)
        total -= count * sum((x-u)*(y-v)*a*b for (x, y), a in left.items()
                             for (u, v), b in right.items())
    return total


_, rows = score.matches(score.read())
sizes = Counter(row[0] for row in rows)
for omit in (None, min(sizes, key=lambda a: (-sizes[a], a))):
    groups = Counter(row[1:4] for row in rows if row[0] != omit)
    for name, low, high, ref in [
        ("error", ("break", 0, False), ("run", 0, False), ("clean", .25, False)),
        ("selection", ("checkX", 0, False), ("checkX", 0, True), ("checkX", .25, False)),
    ]:
        assert abs(net(groups, low)) < 1e-10
        target, full = net(groups, ref), net(groups, high)
        w = target/full
        print(name, "omit", omit, f"target {target:.6f}, extreme {full:.6f}", end=" ")
        if 0 <= w <= 1:
            assert abs(net(groups, low, high, w) - target) < 1e-10
            print(f"w {w:.6f}")
        else:
            print("no solution")
