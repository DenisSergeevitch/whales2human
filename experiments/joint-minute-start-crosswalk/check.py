"""Separate join and integer-offset enumeration for the crosswalk."""
from collections import defaultdict
from itertools import combinations
import argparse
import math
from pathlib import Path
import runpy

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
GROUPS = score["GROUPS"]
MINUTE = 60_000
GAP = 5_000


def linear(starts, lo, hi):
    return [stamp for stamp in starts if lo <= stamp < hi]


def indexed(minutes):
    for date, tags in GROUPS.items():
        for a, b in combinations(tags, 2):
            indices = tuple(defaultdict(list) for _ in (a, b))
            for tag, index in zip((a, b), indices):
                for row in minutes[tag]:
                    index[row[0] // MINUTE].append(row)

            def around(index, time, radius):
                bucket = time // MINUTE
                return [
                    row for key in (bucket - 1, bucket, bucket + 1) for row in index[key]
                    if abs(row[0] - time) <= radius
                ]

            def qualifies(index, row):
                for step in range(-5, 1):
                    nearby = around(index, row[0] + step * MINUTE, 500)
                    if len(nearby) != 1:
                        return False
                    _, baseline, depth, count = nearby[0]
                    if not baseline or not math.isfinite(depth) or depth < (100 if step == -1 else 0):
                        return False
                    if step != -1 and (not math.isfinite(count) or count < 0):
                        return False
                return True

            for x in minutes[a]:
                others = around(indices[1], x[0], 15_000)
                if len(others) != 1:
                    continue
                y = others[0]
                if qualifies(indices[0], x) and qualifies(indices[1], y):
                    yield date, a, b, x[0], y[0], x[3], y[3]


def enumerate_phase(a, b, t, s, shift):
    start = max(t, s + shift)
    end = min(t + MINUTE, s + shift + MINUTE)
    length = end - start
    x = [stamp - start for stamp in a if start <= stamp < end]
    y = [stamp + shift - start for stamp in b if start <= stamp + shift < end]
    if not x or not y:
        return False, False, 0, length
    good = bytearray(length)
    for other in y:
        for offset in range(length):
            rotated = (other + offset) % length
            if any(abs(stamp - rotated) <= GAP for stamp in x):
                good[offset] = 1
    return True, bool(good[0]), sum(good), length


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("minute", type=Path)
    parser.add_argument("buzz", type=Path)
    paths = parser.parse_args()
    minutes, starts, _ = score["load"](paths.minute, paths.buzz)
    main_rows = list(score["paired"](minutes))
    checked_rows = list(indexed(minutes))
    if main_rows != checked_rows:
        raise ValueError("Paired window keys or counts disagree")

    audit = score["audit"]
    main_result = audit(main_rows, starts)

    checks = 0

    def verify_case(a, b, t, s, shift):
        nonlocal checks
        checked = enumerate_phase(a, b, t, s, shift)
        if checked != score["measure"](a, b, t, s, shift):
            raise ValueError("Common interval or phase hit count disagrees")
        checks += 1
        return checked

    checked_result = audit(checked_rows, starts, verify_case, linear)
    if main_result != checked_result:
        raise ValueError("Result counts disagree")

    # Lower endpoint is included, upper endpoint excluded, and 5 seconds counts.
    assert verify_case([2_000, 60_000], [7_000], 0, 2_000, 0)[:2] == (True, True)
    assert verify_case([60_000], [7_000], 0, 2_000, 0)[:2] == (False, False)
    # A at the lower edge and B at the upper edge. Good shifts begin at 1 ms.
    assert verify_case([0], [59_999], 0, 0, 0) == (True, False, 5_001, 60_000)
    print(f"CHECK PASS: {len(main_rows)} paired windows, {checks - 3} resolved shift cases, 3 edge cases")


if __name__ == "__main__":
    main()
