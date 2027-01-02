"""Construct two timing witnesses for the pressure summaries in #3693."""

import json
import subprocess
import sys
from fractions import Fraction as F
from hashlib import sha256


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
PINS = {
    "plan.md": "581efc13778fc6178fee54217bcd5328b8a92bb5402dbfbf9bee808e94c0c093",
    "output.txt": "7f2c2f796df6e9cc3df5951f6ad2038bbee3b72c76aa39c5d7fde86a8e1bceac",
}
ROUNDING = F(1, 2_000_000)
CAPS = (F(".02"), F(".05"), F(".10"))
BLOCKS = {1, 3, 5, 6, 7}


def read_inputs():
    inputs = {}
    for name, digest in PINS.items():
        data = subprocess.check_output(
            ["git", "show", f"{BASE}:experiments/which-side/{name}"]
        )
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Digest mismatch: {name}")
        inputs[name] = data.decode("utf-8")
    return inputs["output.txt"]


def interval(value):
    return F(value) - ROUNDING, F(value) + ROUNDING


def overlap(left, right):
    start, end = max(left[0], right[0]), min(left[1], right[1])
    if start > end:
        raise ValueError("The rounded rates cannot describe one event")
    return start, end


def midpoint(bounds):
    return sum(bounds) / 2


def fit_rates(reported_a, reported_b, reported_pre, reported_post):
    a_bounds, b_bounds, p_bounds, q_bounds = map(
        interval, (reported_a, reported_b, reported_pre, reported_post)
    )
    low = q_bounds[0] - p_bounds[1]
    high = q_bounds[1] - p_bounds[0]
    b_range = overlap(b_bounds, (low - a_bounds[1], high - a_bounds[0]))
    b = midpoint(b_range)
    a = midpoint(overlap(a_bounds, (low - b, high - b)))
    p = midpoint(overlap(p_bounds, (q_bounds[0] - a - b, q_bounds[1] - a - b)))
    q = p + a + b
    for value, bounds in zip((a, b, p, q), (a_bounds, b_bounds, p_bounds, q_bounds)):
        assert bounds[0] <= value <= bounds[1]
    return a, b, p, q, b_range


def early_ramp_integral(t):
    # The lower extension at -5.9 has no effect on these pressure samples.
    return min(t + 1, F(0)) ** 2 / 2


def late_ramp_integral(t):
    # The upper extension at +7 has no effect on these pressure samples.
    return max(t - 1, F(0)) ** 2 / 2


def mean_endpoint(position, t):
    return sum(position(t - F(i, 10)) for i in range(10)) / 10


def speeds(position):
    earlier = (mean_endpoint(position, 0) - mean_endpoint(position, -5)) / 5
    later = (mean_endpoint(position, 7) - mean_endpoint(position, 2)) / 5
    return earlier, later


def witness(ramp_integral, a, b, p, q, gap, b_range):
    ramp_pre, ramp_post = speeds(ramp_integral)
    gain = ramp_post - ramp_pre
    assert gain > 0

    def trajectory(change, issue_position):
        slope = change / gain
        intercept = p / 2 - slope * ramp_pre

        def untranslated(t):
            return intercept * t + slope * ramp_integral(t)

        shift = issue_position - mean_endpoint(untranslated, 2)
        return lambda t: untranslated(t) + shift

    # Signed positions are negative half-gap on each tag's own axis.
    a_position = trajectory(a, -gap / 2)
    b_position = trajectory(b, -gap / 2)
    a_pre, a_post = speeds(a_position)
    b_pre, b_post = speeds(b_position)
    assert (a_post - a_pre, b_post - b_pre, a_pre + b_pre, a_post + b_post) == (
        a, b, p, q
    )
    assert -mean_endpoint(a_position, 2) - mean_endpoint(b_position, 2) == gap
    b_low, b_high = b_range
    lower_b = 0 if b_low <= 0 <= b_high else min(abs(b_low), abs(b_high))
    return {
        "gain": gain,
        "a_cap": abs(a) / gain,
        "b_cap": abs(b) / gain,
        "b_min": lower_b / gain,
        "b_max": max(abs(b_low), abs(b_high)) / gain,
    }


def score():
    lines = read_inputs().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("block lines(a/b)"))
    end = next(i for i, line in enumerate(lines) if line.startswith("scores n B A history early"))
    rows = []
    for line in lines[start + 1 : end]:
        block, locator, caller, gap, a, b, pre, post, history, result, _, _, _ = line.split()
        try:
            a, b, pre, post, b_range = fit_rates(a, b, pre, post)
        except ValueError as error:
            raise ValueError(locator) from error
        gap = F(gap)
        assert gap > 0
        rows.append({
            "block": int(block), "locator": locator, "caller": caller,
            "history": history, "result": result,
            "early": witness(early_ramp_integral, a, b, pre, post, gap, b_range),
            "late": witness(late_ramp_integral, a, b, pre, post, gap, b_range),
        })
    assert len(rows) == len({row["locator"] for row in rows}) == 9
    assert {row["block"] for row in rows} == BLOCKS
    assert {row["caller"] for row in rows} == {"a", "b"}
    totals = lines[end + 1].split()
    assert totals[:5] == [
        "all", str(len(rows)), str(sum(row["result"] == "B" for row in rows)),
        str(sum(row["result"] == "A" for row in rows)),
        str(sum(row["result"] == row["history"] for row in rows)),
    ]
    return rows


def show_summary(rows, label):
    b_wins = sum(row["result"] == "B" for row in rows)
    print(f"{label}: paired timing witnesses {len(rows)}/{len(rows)}, B wins {b_wins}/{b_wins}")
    for cap in CAPS:
        for path in ("early", "late"):
            cases = [row[path] for row in rows]
            qualified = [
                row for row in rows if max(row[path]["a_cap"], row[path]["b_cap"]) <= cap
            ]
            b_range = [sum(case[field] <= cap for case in cases) for field in ("b_max", "b_min")]
            print(
                f"{float(cap):.2f} {path}: joint {len(qualified)}/{len(rows)}, "
                f"B wins {sum(row['result'] == 'B' for row in qualified)}/{b_wins}, "
                f"B cap rounding count {b_range[0]}..{b_range[1]}/{len(rows)}"
            )


def main():
    rows = score()
    if sys.argv[1:] == ["--json"]:
        print(json.dumps(rows, default=str))
        return
    if sys.argv[1:]:
        raise SystemExit("Use no arguments or --json")
    print(f"Gains early {rows[0]['early']['gain']} s, late {rows[0]['late']['gain']} s")
    for row in rows:
        print(
            row["locator"], row["block"], row["caller"], row["history"], row["result"],
            *(f"{float(row[path][field]):.9f}" for path in ("early", "late")
              for field in ("a_cap", "b_cap", "b_min", "b_max"))
        )
    show_summary(rows, "All cases")
    block = min(BLOCKS, key=lambda block: (
        -sum(row["block"] == block and row["result"] == "B" for row in rows), block
    ))
    show_summary([row for row in rows if row["block"] != block], f"Omit block {block}")


if __name__ == "__main__":
    main()
