"""Recount thresholds from a separate, exact integration over speed windows."""

import hashlib
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
OUTPUT_SHA = "7f2c2f796df6e9cc3df5951f6ad2038bbee3b72c76aa39c5d7fde86a8e1bceac"
SCALE = 2_000_000


def integral(ramp, start, end, corner):
    samples = [start] + ([corner] if start < corner < end else []) + [end]
    return sum(
        (ramp(left) + ramp(right)) * (right - left) / 2
        for left, right in zip(samples, samples[1:])
    )


def window(ramp, start, corner):
    starts = [start - Fraction(i, 10) for i in range(10)]
    return sum(integral(ramp, edge, edge + 5, corner) for edge in starts) / 50


def gain(corner, ramp):
    return window(ramp, 2, corner) - window(ramp, -5, corner)


def integer_center(text):
    value = Fraction(text) * SCALE
    assert value.denominator == 1
    return value.numerator


def cases():
    blob = subprocess.check_output(
        ["git", "cat-file", "blob", BASE + ":experiments/which-side/output.txt"]
    )
    assert hashlib.sha256(blob).hexdigest() == OUTPUT_SHA
    pattern = (
        r"(?m)^([13567]) (\d+/\d+) ([ab]) ([\d.]+) "
        r"(-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) ([AB-]) ([AB-]) "
    )
    return re.findall(pattern, blob.decode())


def compare(record, matched, early_k, late_k):
    block, locator, caller, gap, a, b, p, q, history, result = matched
    assert Fraction(gap) > 0
    assert (record["block"], record["locator"], record["caller"]) == (int(block), locator, caller)
    assert (record["history"], record["result"]) == (history, result)
    ua, ub, up, uq = map(integer_center, (a, b, p, q))
    # With B fixed, the A + P + B interval and the Q interval intersect
    # exactly when their centres differ by at most three half-ulp units.
    b_low = max(ub - 1, uq - ua - up - 3)
    b_high = min(ub + 1, uq - ua - up + 3)
    assert b_low <= b_high
    b_mid = Fraction(b_low + b_high, 2)
    q_minus_sum = uq - up - b_mid
    a_low, a_high = max(ua - 1, q_minus_sum - 2), min(ua + 1, q_minus_sum + 2)
    assert a_low <= a_high
    a_mid = Fraction(a_low + a_high, 2)
    q_minus_changes = uq - a_mid - b_mid
    assert max(up - 1, q_minus_changes - 1) <= min(up + 1, q_minus_changes + 1)
    smallest = min(abs(b_low), abs(b_high)) if b_low * b_high > 0 else 0
    largest = max(abs(b_low), abs(b_high))
    starts = {"early": early_k, "late": late_k}
    for path, k in starts.items():
        actual = record[path]
        assert Fraction(actual["gain"]) == k
        assert Fraction(actual["a_cap"]) * SCALE * k == abs(a_mid)
        assert Fraction(actual["b_cap"]) * SCALE * k == abs(b_mid)
        assert Fraction(actual["b_min"]) * SCALE * k == smallest
        assert Fraction(actual["b_max"]) * SCALE * k == largest
        corner, ramp = (
            (-1, lambda t: min(t + 1, 0)) if path == "early"
            else (1, lambda t: max(t - 1, 0))
        )
        pre_sum = Fraction(
            max(up - 1, q_minus_changes - 1) + min(up + 1, q_minus_changes + 1), 2 * SCALE
        )
        for change in (a_mid / SCALE, b_mid / SCALE):
            slope = change / k
            intercept = pre_sum / 2 - slope * window(ramp, -5, corner)

            def velocity(t):
                return intercept + slope * ramp(t)

            pre = window(velocity, -5, corner)
            post = window(velocity, 2, corner)
            assert pre == pre_sum / 2 and post - pre == change


def main():
    early_k = gain(-1, lambda t: min(t + 1, 0))
    late_k = gain(1, lambda t: max(t - 1, 0))
    assert early_k > 0 and late_k > 0
    script = Path(__file__).with_name("score.py")
    reports = json.loads(subprocess.check_output([sys.executable, "-I", str(script), "--json"]))
    matches = cases()
    assert len(reports) == len(matches) == 9
    for record, match in zip(reports, matches):
        compare(record, match, early_k, late_k)
    b_count = sum(match[-1] == "B" for match in matches)
    history = sum(match[-1] == match[-2] for match in matches)
    assert (b_count, history) == (3, 6)
    print("Independent exact recount agrees: 9/9 paired timing witnesses, 3/3 published B wins.")


if __name__ == "__main__":
    main()
