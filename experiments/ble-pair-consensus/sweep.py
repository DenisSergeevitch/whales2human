"""Independent check by sweeping intervals on every boundary, standard library."""
import csv
from collections import defaultdict
from hashlib import sha256
from math import hypot, inf, sqrt
from pathlib import Path


def compatible_on_line(groups, a, b, c, radius):
    # Coordinates on the boundary are the foot plus t times the unit tangent.
    norm = hypot(a, b)
    if not norm or abs(c) > radius*norm:
        return 0
    x, y = a*c/norm**2, b*c/norm**2
    dx, dy = -b/norm, a/norm
    limit = sqrt(max(0., radius**2 - (c/norm)**2))
    events = []
    for rows in groups.values():
        left, right = -limit, limit
        for p, q, z in rows:
            slope, r = p*dx + q*dy, z - p*x - q*y
            if abs(slope) < 1e-12:
                if abs(r) > 43 + 1e-9:
                    break
            else:
                t, w = r/slope, 43/abs(slope)
                left, right = max(left, t-w), min(right, t+w)
            if left > right + 1e-9:
                break
        else:
            events.extend([(left-1e-9, -1), (right+1e-9, 1)])
    count = best = 0
    for _, end in sorted(events):
        count -= end
        best = max(best, count)
    return best


if __name__ == "__main__":
    path = Path("experiments/two-track-minutes/audit/windows.csv")
    assert sha256(path.read_bytes()).hexdigest() == "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
    groups = defaultdict(list)
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["d_ms"]:
                groups[r["A"], r["B"]].append((float(r["local_x"]), float(r["local_y"]),
                                               1.5*float(r["d_ms"])))
    for radius in [inf, 89.037]:
        origin = sum(all(abs(z) <= 43 for _, _, z in group) for group in groups.values())
        edge = max(compatible_on_line(groups, a, b, z+s, radius)
                   for rows in groups.values() for a, b, z in rows for s in (-43, 43))
        print(radius, max(origin, edge), "of", len(groups))
