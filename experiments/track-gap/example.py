"""Post hoc existence check for a single pair. See example-note.md."""
import csv
from hashlib import sha256
from math import atan2, cos, degrees, dist, hypot, radians, sin
from pathlib import Path
from statistics import median

TABLE = Path(__file__).resolve().parent.parent / "depth-ahead" / "whales.csv"


def point(r, inward=0):
    a, rho = radians(float(r["bearing"])), float(r["range"])-inward
    return rho*cos(a), rho*sin(a), float(r["depth"])


def position(segment, s):
    (a, x), (b, y) = segment
    return tuple(u+(v-u)*(s-a)/(b-a) for u, v in zip(x, y))


def main():
    if sha256(TABLE.read_bytes()).hexdigest() != "4c17c14a7f835bb3008052a7bd0ced765f260ff8ef76554c88cd5bb428d6ecd2":
        raise ValueError("Unexpected source")
    with TABLE.open(newline="") as f:
        first, last = [r for i, r in enumerate(csv.DictReader(f), 1) if i in (2344, 2346)]
    # Time parameter is acoustic ARRIVAL time in seconds from file start.
    # First 120 s at rest, 111 s outward, 108 s between tracks,
    # 86 s outward, 92 s at rest. No observations assumed during the gap.
    path = [(1, point(first)), (121, point(first)), (232, point(first, -270)),
            (340, point(last, 209)), (426, point(last)), (518, point(last))]
    segments = list(zip(path, path[1:]))
    print("Post hoc construction using data rows 2344 and 2346.")
    for (a, x), (b, y) in segments:
        # The emission interval corresponding to any arrival subinterval h
        # is at least h(1-w/c), by the triangle inequality in 3D.
        w = dist(x, y)/(b-a)
        speed = w/(1-w/1500)
        if w >= 1500 or speed > 2.5:
            raise ArithmeticError("Exceeds the stipulated cap")
        print(f"  {a} to {b} s, path {dist(x,y):.3f} m, speed at emission at most {speed:.6f} m/s")
    for r, (lo, hi) in zip((first, last), ((1, 232), (340, 518))):
        if (r["deployment"], r["file"], float(r["first"]), float(r["last"])) != ("ble508", "20180625T112934", lo, hi):
            raise ValueError("Different timing or file")
        samples = []
        for t in range(lo, hi+1):
            segment = next(q for q in segments if q[0][0] <= t <= q[1][0])
            samples.append(position(segment, t))
        angles = [atan2(y, x) for x, y, z in samples]
        bearing = degrees(atan2(sum(map(sin, angles)), sum(map(cos, angles))))
        radius = median(hypot(x, y) for x, y, z in samples)
        depths = {z for x, y, z in samples}
        if (f"{radius:.0f}", f"{bearing:.1f}", depths) != (r["range"], r["bearing"], {float(r["depth"])}):
            raise ArithmeticError("Position mismatch")
        print(f"  {len(samples)} samples at {lo} to {hi} s, median radius {radius:.0f} m, "
              f"mean bearing {bearing:.1f} deg, depth {samples[0][2]:.0f} m")
    print("Timing, reported summaries and speed cap compatible with one path.")


if __name__ == "__main__":
    main()
