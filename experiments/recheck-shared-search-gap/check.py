"""Rebuild candidate rows with scalar pace tests and a separate flank walk."""
from bisect import bisect_left, bisect_right
from itertools import pairwise
from math import floor
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FAULTS, PAIRS, SHIFTS, np, run


def covers(sensor, lo, hi):
    start, end = (value - sensor.addition for value in (lo, hi))
    if sensor.tag == "sw15_091a":
        if start > 6473.23:
            start -= 11.23
            end -= 11.23
        elif end >= 6402:
            return False
    i, j = floor(10 * start), floor(10 * end)
    if not sensor.lo <= start <= end < sensor.hi or not 0 <= i <= j < len(sensor.pressure):
        return False
    for begin, finish in FAULTS.get(sensor.tag, ()):
        if not (end < begin - 1 or start > finish + 1):
            return False
    pressure = sensor.pressure[i:j + 1]
    return bool(np.isfinite(pressure).all() and (pressure >= 20).all())


def locate(left, right, times):
    def starts(side):
        for i in range(bisect_right(times, side[0] - 3), bisect_left(times, side[0] + 3)):
            sample = times[i:i + 4]
            if len(sample) != 4:
                break
            if all(abs((y - x) - (t - s)) < .002
                   for (x, y), (s, t) in zip(pairwise(sample), pairwise(side))):
                yield i, [x - y for x, y in zip(sample, side)]

    right_options = list(starts(right))
    results = []
    for start, deltas in starts(left):
        for end, other in right_options:
            if start + 4 <= end:
                offsets = deltas + other
                if max(offsets) < 3 and min(offsets) > -3 and max(offsets) - min(offsets) < .020:
                    results.append((start, end, offsets))
    return results


def audit(clicks, sensors):
    output = {"real": [], "calibration": []}
    actual = set()
    for date, a_tag, b_tag, _ in PAIRS:
        for a_name, b_name in ((a_tag, b_tag), (b_tag, a_tag)):
            a, b = clicks[a_name].tolist(), clicks[b_name].tolist()
            for panel, width in (("real", 8), ("calibration", 9)):
                goal = output[panel]
                for i in range(len(a) - width + 1):
                    x = a[i:i + width]
                    pre, post = x[:4], x[-4:]
                    flank = [v - u for side in (pre, post) for u, v in pairwise(side)]
                    h = median(flank)
                    if not .4 <= h <= 1 or any(abs(gap - h) > .1 * h for gap in flank):
                        continue
                    low, high = pre[-1], post[0]
                    if not 1.9 * h <= high - low <= 2.1 * h:
                        continue
                    plant = width == 9
                    if plant and any(not .9 * h <= d <= 1.1 * h for d in (x[4] - low, high - x[4])):
                        continue
                    m = (low + high) / 2
                    record = {"date": date, "tag": a_name, "rank": i, "midpoint": m}
                    goal.append(record)
                    if not covers(sensors[a_name], x[0] - 5, x[-1] + 5):
                        record["status"] = "a_uncovered"
                        continue
                    if not covers(sensors[b_name], x[0] - 8, x[-1] + 8):
                        record["status"] = "b_uncovered"
                        continue
                    matches = locate(pre, post, b)
                    if len(matches) != 1:
                        record["status"] = "multiple_links" if matches else "no_link"
                        continue
                    bi, bj, delay = matches[0]
                    record["flanks"] = [bi, bj]
                    left, right = b[bi + 3], b[bj]
                    mid = b[bi + 4:bj]

                    def pace(center):
                        return .9 * h <= center - left <= 1.1 * h and .9 * h <= right - center <= 1.1 * h

                    def judge(marks):
                        if not marks:
                            return "no_middle"
                        if len(marks) > 1:
                            return "multiple_middle"
                        center = marks[0]
                        if not pace(center):
                            return "irregular_middle"
                        e = center - (max(delay) + .020)
                        l = center - (min(delay) - .020)
                        if e <= low or l >= high or e < m - .1 * h or l > m + .1 * h:
                            return "outside_envelope"
                        return "bridge"

                    if plant:
                        if len(mid) != 1 or not pace(mid[0]) or abs(x[4] - (mid[0] - median(delay))) > .1 * h:
                            record["status"] = "centre_unlabelled"
                            continue
                        edited = b[:bi + 4] + b[bi + 5:]
                        double = locate(pre, post, edited)
                        if double != [(bi, bj - 1, delay)]:
                            record["status"] = "changed_link_after_deletion"
                        else:
                            record["status"] = "centre_labelled"
                        record["one"] = judge(mid) == "bridge"
                        record["two"] = False
                    else:
                        key = tuple(sorted(((a_name, i + 3, i + 4), (b_name, bi + 3, bj))))
                        if key in actual:
                            record["status"] = "duplicate"
                            continue
                        actual.add(key)
                        record["status"] = judge(mid)
                    votes = []
                    for shift in SHIFTS:
                        start, end = left + shift, right + shift
                        if not covers(sensors[b_name], min(x[0] - 8, start), max(x[-1] + 8, end)):
                            votes.append(None)
                        else:
                            j = bisect_right(b, start)
                            k = bisect_left(b, end)
                            votes.append(judge([t - shift for t in b[j:k]]) == "bridge")
                    record["shifts"] = votes
    previous_date = None
    for row in sorted(output["real"], key=lambda v: (v["date"], v["midpoint"], v["tag"])):
        if row["status"] == "duplicate":
            continue
        if row["date"] != previous_date:
            span = 1
        elif row["midpoint"] > previous_mid + 60:
            span += 1
        row["stretch"] = span
        previous_date, previous_mid = row["date"], row["midpoint"]
    return output


if __name__ == "__main__":
    run(audit, check=True)
