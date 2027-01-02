"""Opportunity-level exposure bounds using T-2655 inputs. See plan.md."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from envelope import intervals, sweep, widest, exposure

LOW, HIGH = -1_000_000, 3_000_000
SECOND = 1_000_000
PERCENT = (70, 90, 95, 99, 100)


def source(path):
    base = Path("experiments/near-collision")
    hashes = {
        base / "score.py": "bd88959485dcffa816f92fc324dac50aa6c5771f90786140eaf346b9af321efb",
        base.parent / "next_click.py": "d2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42",
    }
    for file, digest in hashes.items():
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError("T-2655 dependency changed")
    sys.path.insert(0, str(base.resolve()))
    import score as parent

    pairs, trains = parent.load(path)  # verifies S429C
    bad = parent.doubtful(pairs, trains)
    for (b, a), off in pairs.items():
        for listener, partner, dt in [(b, a, off), (a, b, -off)]:
            t = trains[listener]
            sent = trains[partner]
            sent = sent[~parent.nc.beside(sent, bad[partner])]
            gap = np.diff(t)
            anchors = t[:-1][(.25 < gap) & (gap < 1.5)]
            yield partner, listener, dt, sent, t, anchors


def ticks(values):
    # Round the binary input directly, avoiding an intermediate rounded float.
    return np.fromiter((round(Fraction.from_float(float(v)) * SECOND)
                        for v in values), dtype=np.int64)


def audit(dt, sent, listener, anchors):
    raw = ticks(sent)
    arrival = raw + round(SECOND * dt)
    b, eligible = ticks(listener), ticks(anchors)

    def windows(clicks, width):
        return intervals(arrival, clicks, width, LOW, HIGH)

    active = windows(b, 1_500_000)
    mask = windows(b, 15_000)
    trigger = windows(eligible, 15_000)
    group, at, (n, m, k) = sweep(np.zeros_like(raw), [active, mask, trigger], LOW, HIGH)
    if np.any(k > m):
        raise ArithmeticError("trigger outside mask")
    i = np.searchsorted(at, 500_000, side="right") - 1
    fixed = tuple(map(int, [len(sent), n[i], k[i], m[i]]))
    limits = [widest(group, k, n), widest(group, m, n)]
    for duration in (1200, 60):
        blocks = raw // (duration * SECOND)
        group, _, (n, m) = sweep(blocks, [active, mask], LOW, HIGH)
        limits.append(widest(group, m, n))
    group, _, (n, m) = sweep(blocks, [windows(b, 1_495_000), windows(b, 20_000)], LOW, HIGH)
    limits.append(widest(group, m, n))
    return fixed, limits


def fraction(item):
    a, b, _ = item
    return Fraction(a, b)


def print_fixed(fixed):
    print("A>B retained N K M H70required minAudibleK@70 @90 @95 @99 @100")
    for label, (count, n, k, m) in sorted(fixed.items()):
        need = n - (3*k // 10) if k else "NA"
        guaranteed = [exposure(n, k, (n*p + 99)//100)[0] for p in PERCENT]
        print(label, count, n, k, m, need, *guaranteed)
    print("descriptive sums, directions may reuse clicks", *np.sum(list(fixed.values()), axis=0))


def print_limits(bounds):
    print("A>B constantK constantM block1200M block60M stressM anyEmpty")
    for label, limits in sorted(bounds.items()):
        print(label, *(f"{a}/{b}" for a, b, _ in limits), any(l[2] for l in limits))
    print("day maxPrimary omitDayMax maxStress omitDayStress")
    for day in sorted({x[:8] for x in bounds}):
        def extreme(column, keep):
            return max(fraction(limits[column]) for label, limits in bounds.items()
                       if (label[:8] == day) == keep)
        print(day, *(f"{float(extreme(k, inside)):.8f}" for k in [3, 4] for inside in [True, False]))
    for j, label in enumerate(["constantK", "constantM", "block1200M", "block60M", "stressM"]):
        ratios = [fraction(x[j]) for x in bounds.values()]
        print(label, f"worst {float(max(ratios)):.9f}",
              "within 30%", sum(10*x <= 3 for x in ratios),
              "within 10%", sum(10*x <= 1 for x in ratios))
    if any(v[3][2] for v in bounds.values()) or len(bounds) != 22:
        print("primary unsupported")
    else:
        print("primary", "held" if all(10*fraction(v[3]) <= 3 for v in bounds.values()) else "failed")


def main(path):
    fixed, bounds = {}, {}
    for a, b, dt, sent, listener, anchors in source(path):
        label = a + ">" + b
        fixed[label], bounds[label] = audit(dt, sent, listener, anchors)
    print_fixed(fixed)
    print_limits(bounds)


if __name__ == "__main__":
    main(sys.argv[1])
