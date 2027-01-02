"""Compare two finite families of unlabelled third-arrival predictions."""
import hashlib
import json
import math
import re
import subprocess


PIN = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/fram-path/result.txt"
SHA256 = "4797b87d15ae5d28d5f9ce2f26903a72c7c1876f6450a4179a428104502852c5"
IMAGES = (-808, 3392, -3392, 5008)
SINGLE = frozenset(IMAGES[:2])
ALLOWANCES_M = (7.5, 15, 30)
HEADER = re.compile(r"(W[12] row\d+) flag [01] exact counts (\d+) (\d+)\b")
WITNESS = re.compile(r"  images (-?\d+) (-?\d+) range_depth_m (\S+) (\S+)")


def input_windows():
    data = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("FRAM witness file digest mismatch")
    windows = {}
    expected = {}
    for line in data.decode("ascii").splitlines():
        head = HEADER.match(line)
        if head:
            label, single_count, double_count = head.groups()
            assert label not in windows
            windows[label] = ([], [])
            expected[label] = (int(single_count), int(double_count))
        elif line.startswith("  images "):
            first, second, distance, depth = WITNESS.fullmatch(line).groups()
            route = frozenset((int(first), int(second)))
            assert len(route) == 2 and route.issubset(IMAGES)
            windows[label][route != SINGLE].append((route, float(distance), float(depth)))
    assert {label: tuple(map(len, groups)) for label, groups in windows.items()} == expected
    return windows


def separation(groups):
    anchors = [0.0]
    extras = ([], [])
    for group, predictions in zip(groups, extras):
        for route, distance, depth in group:
            direct = math.hypot(distance, depth - 808)
            for image in IMAGES:
                lag = (math.hypot(distance, depth - image) - direct) * 1000 / 1475
                (anchors if image in route else predictions).append(lag)
    margins = [
        max(min(abs(center - blocker) for blocker in anchors + rival) for center in own)
        for own, rival in (extras, extras[::-1])
    ]
    passes = {
        str(metres): [margin > 2 * (1000 * metres / 1475 + 0.000002) for margin in margins]
        for metres in ALLOWANCES_M
    }
    return {"margin_ms": margins, "passes": passes}


def score(windows):
    rows = {label: separation(groups) for label, groups in windows.items() if all(groups)}
    waves = {}
    for wave, expected in (("W1", (6, 6)), ("W2", (15, 10))):
        selected = [label for label in windows if label.startswith(wave)]
        eligible = [label for label in selected if label in rows]
        assert (len(selected), len(eligible)) == expected
        counts = {}
        for metres in ALLOWANCES_M:
            results = [rows[label]["passes"][str(metres)] for label in eligible]
            counts[str(metres)] = {
                "single_only_family": sum(single for single, _ in results),
                "double_including_family": sum(double for _, double in results),
                "both": sum(all(pair) for pair in results),
                "either": sum(any(pair) for pair in results),
                "neither": sum(not any(pair) for pair in results),
            }
        waves[wave] = {
            "selected": len(selected),
            "both_families": len(eligible),
            "excluded": [label for label in selected if label not in rows],
            "counts": counts,
        }
    return {"waves": waves, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(score(input_windows()), indent=2))
