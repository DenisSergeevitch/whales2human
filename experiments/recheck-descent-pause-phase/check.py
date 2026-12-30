"""Check the phase and persistence limits of the T-3214 pressure detector."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from hashlib import sha1
from itertools import combinations, product
from math import floor
from pathlib import Path
from subprocess import check_output


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
PARENT = "experiments/recheck-descent-pause-resumption"
PINS = {
    "plan.md": "ac5b609c360b9d2299cb73d906bde0afff9e0272",
    "score.py": "ff75401406f17a4f954e498eae58b36e331dd45d",
}
RATES = (F(10), F(25, 2))
SPEEDS = (F(0), F(1, 4), F(1, 2))
SHIFTS = (-1, 0, 1)
WINDOWS = ((-1, 0), (1, 2), (2, 3), (3, 5))
FLOAT_TOLERANCE = 1e-10


def verify_sources():
    root = Path(__file__).resolve().parents[2]
    for filename, expected in PINS.items():
        name = f"{PARENT}/{filename}"
        path = root / name
        if path.is_file():
            contents = path.read_bytes().replace(b"\r\n", b"\n")
        else:
            contents = check_output(["git", "cat-file", "blob", f"{BASE}:{name}"], cwd=root)
        header = f"blob {len(contents)}\0".encode("ascii")
        if sha1(header + contents).hexdigest() != expected:
            raise ValueError(f"Input version mismatch: {name}")


def paths():
    yield "steady", F(0), 0, F(1), ()
    for start_index, speed in product(range(1, 13), SPEEDS):
        start = F(start_index, 4)
        for duration in (1, 2, 3):
            if start + duration <= 4:
                yield "finite", start, duration, speed, ((start, start + duration, speed),)
        yield "persistent", start, 0, speed, ((start, None, speed),)
    for speed in SPEEDS:
        yield "relapse", F(1), 2, speed, ((F(1), F(3), speed), (F(9, 2), None, F(1, 4)))


def pressure(relative_time, intervals):
    value = 20 + relative_time
    for start, end, speed in intervals:
        right = relative_time if end is None else min(relative_time, end)
        value += (speed - 1) * max(0, right - start)
    return value


def integrated_pressure(relative_time, intervals):
    if relative_time < 0:
        return 20 + relative_time
    depth = F(20)
    previous_end = F(0)
    for start, end, speed in intervals:
        if relative_time <= start:
            return depth + relative_time - previous_end
        depth += start - previous_end
        if end is None or relative_time <= end:
            return depth + speed * (relative_time - start)
        depth += speed * (end - start)
        previous_end = end
    return depth + relative_time - previous_end


def covariance_slope(times, depths):
    center = sum(times) / len(times)
    return sum((t - center) * (p - depths[0]) for t, p in zip(times, depths)) / sum(
        (t - center) ** 2 for t in times
    )


def pairwise_slope(times, depths):
    numerator = F(0)
    denominator = F(0)
    for (time_i, pressure_i), (time_j, pressure_j) in combinations(zip(times, depths), 2):
        delta = time_j - time_i
        numerator += delta * (pressure_j - pressure_i)
        denominator += delta ** 2
    return numerator / denominator


def float_slope(depths, rate):
    center = (len(depths) - 1) / 2
    offsets = [i - center for i in range(len(depths))]
    values = [float(depth) for depth in depths]
    return (
        sum(offset * (value - values[0]) for offset, value in zip(offsets, values))
        / sum(offset ** 2 for offset in offsets)
        * float(rate)
    )


def evaluate(issue, rate, shift, intervals):
    primary, independent, binary = [], [], []
    for start, end in WINDOWS:
        lo = floor((issue + start) * rate) + shift
        hi = floor((issue + end) * rate) + shift
        relative_times = [F(i) / rate - issue for i in range(lo, hi + 1)]
        a = [pressure(t, intervals) for t in relative_times]
        b = [integrated_pressure(t, intervals) for t in relative_times]
        primary.append(covariance_slope(relative_times, a))
        independent.append(pairwise_slope(relative_times, b))
        binary.append(float_slope(a, rate))
    v, m1, m2, recovery = primary
    base, first, second, last = independent
    v_float, first_float, second_float, recovery_float = binary
    score = min(v / 2 - max(m1, m2), recovery - F(4, 5) * v)
    independent_score = min(base / 2 - first, base / 2 - second, last - 4 * base / 5)
    score_float = min(
        0.5 * v_float - max(first_float, second_float), recovery_float - 0.8 * v_float
    )
    if primary != independent or score != independent_score or v != 1:
        raise AssertionError((issue, rate, shift, intervals, primary, independent))
    if shift == 0:
        lo = floor((issue - 1) * rate)
        hi = floor(issue * rate)
        for i in range(lo, hi + 1):
            relative = F(i) / rate - issue
            if pressure(relative, intervals) != pressure(relative, ()):
                raise AssertionError("Synthetic paths differ before decision")
    error = abs(float(score) - score_float)
    if error > FLOAT_TOLERANCE or (score != 0 and (score >= 0) != (score_float >= 0)):
        raise AssertionError((issue, rate, shift, intervals, score, score_float))
    return score, score_float, error


def calculate(show_cells):
    totals, hits, shift_flips, onset_total, onset_hits = (Counter() for _ in range(5))
    zero_flips = 0
    max_error = 0.0
    for family, start, duration, speed, intervals in paths():
        for rate, phase in product(RATES, range(4)):
            issue = 20 + F(phase) / (4 * rate)
            scores = {}
            for shift in SHIFTS:
                score, binary, error = evaluate(issue, rate, shift, intervals)
                passed = score >= 0
                scores[shift] = passed
                max_error = max(max_error, error)
                zero_flips += score == 0 and binary < 0
                key = (family, duration, rate, speed, shift)
                totals[key] += 1
                hits[key] += int(passed)
                if family == "finite" and duration == 2 and shift == 0:
                    onset_total[start] += 1
                    onset_hits[start] += int(passed)
                if (family, start, duration, speed, rate, phase, shift) == (
                    "finite", F(1), 2, F(0), F(10), 0, 0
                ) and not passed:
                    raise AssertionError("Canonical detector positive failed")
                if show_cells and (
                    (family == "finite" and duration == 2 and not passed)
                    or (family == "relapse" and passed)
                    or (family in ("steady", "persistent") and passed)
                ):
                    print(
                        f"cell {family} start={start} duration={duration} speed={speed} "
                        f"rate={rate} phase={phase} shift={shift:+d} score={score}"
                    )
            for shift in (-1, 1):
                shift_flips[(family, duration, rate, shift)] += scores[shift] != scores[0]
    if any(hits[key] for key in totals if key[0] in ("steady", "persistent")):
        raise AssertionError("No-recovery comparator detected as a recovery")

    def tally(family, duration, rate=None, shift=None):
        keys = [
            key for key in totals
            if key[:2] == (family, duration)
            and (rate is None or key[2] == rate)
            and (shift is None or key[4] == shift)
        ]
        return sum(hits[key] for key in keys), sum(totals[key] for key in keys)

    print(f"Exact slope/score agreement for {sum(totals.values())} cells")
    print(f"Float max absolute score error {max_error:.3g} m/s; exact-zero sign flips {zero_flips}")
    categories = (
        ("finite", 1), ("finite", 2), ("finite", 3),
        ("steady", 0), ("persistent", 0), ("relapse", 2)
    )
    for family, duration in categories:
        count, total = tally(family, duration)
        print(f"{family} d={duration}: {count}/{total} hits")
        clock_rows = [tally(family, duration, rate, shift) for rate, shift in product(RATES, SHIFTS)]
        print(f"  clock range {min(F(h, n) for h, n in clock_rows)} to {max(F(h, n) for h, n in clock_rows)}")
        for rate in RATES:
            count, total = tally(family, duration, rate)
            earlier = shift_flips[(family, duration, rate, -1)]
            later = shift_flips[(family, duration, rate, 1)]
            print(f"  rate {rate} Hz: {count}/{total}; shifts break {earlier}/{later} nominal labels")
    for start in sorted(onset_total):
        print(f"nominal d=2 onset {start}: {onset_hits[start]}/{onset_total[start]} hits")
    if show_cells:
        for key, total in sorted(totals.items()):
            print(f"stratum {key}: {hits[key]}/{total}")
    count, total = tally("finite", 2)
    print(f"Phase-independent capture: {'holds on grid' if count == total else 'falsified'}")
    count, _ = tally("relapse", 2)
    print(f"Sustained recovery interpretation: {'no counterexample on grid' if not count else 'falsified'}")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true", help="Print counterexamples and all strata")
    args = parser.parse_args()
    verify_sources()
    calculate(args.details)


if __name__ == "__main__":
    main()
