"""Use joint support of the two training means. See refinement-plan.md."""
from functools import lru_cache
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import links, read
from audit import down, interval, up
from enclose import enclose, extreme_mean, overall


@lru_cache(maxsize=4096)
def transforms(fixed, extra, b, s):
    results = []
    for k in range(-8, 9):
        # z = (t-s)y + sbx, t = k/8. Keep row operations integral.
        scale = 8*b.denominator
        u, v = 8*s*b.numerator, (k-8*s)*b.denominator
        mean = extreme_mean([u*r.x+v*r.y for r in fixed],
                            [u*r.x+v*r.y for r in extra], 2, upper=True)
        results.append((u, v, mean, scale))
    return results


def lower(row, fixed, extra, beta):
    def support(b, s):
        return max((u*row.x+v*row.y-mean)/scale
                   for u, v, mean, scale in transforms(fixed, extra, b, s))
    return min(support(b, s) for b in beta for s in (-1, 1))


def main(path):
    rows = read(path, "S19A")
    _, optional, *_ = links(rows, "S19A")
    _, initial, original = enclose(rows, optional)
    _, final, revised = enclose(rows, optional, lower)
    for d, f in revised.items():
        if f.gain:
            print(d, "original", interval(original[d].gain), "joint", interval(f.gain))
    print("equal-date original", interval(initial), "joint", interval(final))
    omit = [overall(f for d, f in revised.items() if d != date)
            for date, original in revised.items() if original.possible]
    print("omit one scored date, fits fixed", down(min(o[0] for o in omit)),
          up(max(o[1] for o in omit)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
