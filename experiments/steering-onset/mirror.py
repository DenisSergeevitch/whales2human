"""Keep the whole drift fixed while reversing a before/after contrast."""
import argparse
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit

HALF = F(1, 200)  # half a printed angle step (degrees) or time step (seconds)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def bound(a):
    return HALF * sum(map(abs, a))


def weights(x, keep):
    """OLS slope in degrees/minute. x is in seconds."""
    centre = F(sum(x[i] for i in keep), len(keep))
    ss = sum((x[i] - centre) ** 2 for i in keep)
    return [60 * (s - centre) / ss if i in keep else 0 for i, s in enumerate(x)]


def check(row, length):
    x = [int(s) for s in row.x]
    y = [F(str(b)) for b in row.y]
    t = F(str(row.t))
    n = len(x)
    if n < 5 or any(b - a not in (30, 60) for a, b in zip(x, x[1:])):
        raise ValueError("Unexpected window grid")
    if x[0] < 30 or x[-1] + 30 > length:
        return "extent", None
    before = [i for i, s in enumerate(x) if s + 30 <= t - HALF]
    after = [i for i, s in enumerate(x) if s - 30 >= t + HALF]
    support = min(len(before), len(after))
    if support < 2:
        return "windows", None
    c = [row.side * (a - b) for a, b in zip(weights(x, after), weights(x, before))]
    delta = dot(c, y)
    margin = abs(delta) - bound(c)
    if margin <= 0:
        return "rounding", None

    w = weights(x, range(n))
    mean_x, mean_y = F(sum(x), n), sum(y) / n
    line = [mean_y + (s - mean_x) * dot(w, y) / 60 for s in x]
    mirror = [2 * fit - v for fit, v in zip(line, y)]
    assert sum(y) == sum(mirror) and dot(w, y) == dot(w, mirror)
    assert dot(c, mirror) == -delta
    assert sum((v - u)**2 for v, u in zip(y, line)) == sum(
        (v - u)**2 for v, u in zip(mirror, line))

    # Difference of adjacent rows of 2H-I. The intercept cancels.
    largest = F(0)
    for j in range(1, n):
        step = [int(i == j) - int(i == j-1) for i in range(n)]
        alt = [2 * (x[j] - x[j-1]) * a / 60 - b for a, b in zip(w, step)]
        assert dot(alt, y) == mirror[j] - mirror[j-1]
        largest = max(largest, abs(dot(step, y)) + bound(step),
                      abs(dot(alt, y)) + bound(alt))
    if largest >= 3:
        return "link", None
    return "ok", (support, delta, margin, largest)


def report(label, rows):
    count = Counter(why for _, why, _ in rows)
    good = [(r, info) for r, why, info in rows if why == "ok"]
    print(label, "pairs", len(rows), "excluded extent/windows/rounding/link",
          *(count[k] for k in ("extent", "windows", "rounding", "link")))
    if not good:
        print("  no witnesses")
        return
    weeks = Counter(r.week for r, _ in good)
    busy = max(weeks, key=lambda k: (weeks[k], -k))
    print("  witnesses/tracks/files/weeks", len(good), len({r.key for r, _ in good}),
          len({r.name for r, _ in good}), len(weeks))
    print("  positive/negative", sum(s[1] > 0 for _, s in good),
          sum(s[1] < 0 for _, s in good),
          "three each side", sum(s[0] >= 3 for _, s in good),
          "omit busiest week", len(good) - weeks[busy])
    print("  min margin deg/min, max step bound deg",
          f"{float(min(s[2] for _, s in good)):.6f}",
          f"{float(max(s[3] for _, s in good)):.6f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    data = args.data.resolve()
    audit.validate(data)
    cases, _, _, lengths, _ = audit.assemble(data)
    rows = [(r, *check(r, lengths[r.name])) for r in cases]
    for year in (2022, 2024):
        report(year, [row for row in rows if row[0].year == year])
    report("pooled", rows)
    if args.details:
        for r, why, info in rows:
            print(r.year, "bout line", r.bout, "drift line", r.drift, why,
                  *(info or ()))


if __name__ == "__main__":
    main()
