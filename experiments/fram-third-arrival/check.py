"""Independently reproduce the row-level and aggregate FRAM timing results."""
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


D = Decimal


def parse_windows(data):
    windows = {}
    for raw in data.decode("ascii").splitlines():
        fields = raw.split()
        if fields[:1] in (["W1"], ["W2"]):
            wave, row = fields[:2]
            label = f"{wave} {row}"
            assert label not in windows
            windows[label] = []
        elif fields[:1] == ["images"]:
            _, first, second, _, distance, depth = fields
            windows[label].append(({int(first), int(second)}, D(distance), D(depth)))
    return windows


def disjoint(center, blockers, halfwidth):
    lower, upper = center - halfwidth, center + halfwidth
    return all(upper < point - halfwidth or lower > point + halfwidth for point in blockers)


def check():
    pin = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/fram-path/result.txt"
    data = subprocess.check_output(["git", "show", pin])
    assert sha256(data).hexdigest() == "4797b87d15ae5d28d5f9ce2f26903a72c7c1876f6450a4179a428104502852c5"
    reported = json.loads(subprocess.check_output([
        sys.executable, "-I", str(Path(__file__).with_name("score.py"))
    ]))
    saved = json.loads(Path(__file__).with_name("result.json").read_text(encoding="utf-8"))
    assert saved["waves"] == reported["waves"]
    assert set(saved["rows"]) == set(reported["rows"])
    windows = parse_windows(data)
    images = {-808, 3392, -3392, 5008}
    excluded = {"W1": [], "W2": []}
    checked = {"W1": 0, "W2": 0}
    seen = set()
    tallies = {(wave, metres): Counter() for wave in checked for metres in ("7.5", "15", "30")}
    for label, witnesses in windows.items():
        wave = label.split()[0]
        anchor_lags = {D(0)}
        extras = (set(), set())
        for route, r, z in witnesses:
            direct2 = r*r + (z - 808)**2
            family = int(route != {-808, 3392})
            for image in images:
                echo2 = r*r + (z - image)**2
                excess = (echo2 - direct2) / (echo2.sqrt() + direct2.sqrt())
                lag = excess / D("1.475")
                (anchor_lags if image in route else extras[family]).add(lag)
        if not all(extras):
            excluded[wave].append(label)
            continue
        checked[wave] += 1
        seen.add(label)
        row = reported["rows"][label]
        saved_row = saved["rows"][label]
        assert saved_row["passes"] == row["passes"], label
        for family, centers in enumerate(extras):
            blockers = anchor_lags | extras[1 - family]
            margin = max(min(abs(center - point) for point in blockers) for center in centers)
            for result in (row, saved_row):
                assert abs(margin - D(str(result["margin_ms"][family]))) <= D("0.000002"), label
            for metres in ("7.5", "15", "30"):
                halfwidth = D(metres) / D("1.475") + D("0.000002")
                passed = any(disjoint(center, blockers, halfwidth) for center in centers)
                assert row["passes"][metres][family] == passed, (label, family, metres)
        for metres, (single, double) in row["passes"].items():
            tallies[wave, metres][single, double] += 1
    assert seen == set(reported["rows"])
    for wave, count in checked.items():
        recorded = reported["waves"][wave]
        assert recorded["selected"] == count + len(excluded[wave])
        assert recorded["both_families"] == count
        assert recorded["excluded"] == excluded[wave]
        for metres, observed in recorded["counts"].items():
            cases = tallies[wave, metres]
            neither, double, single, both = (cases[a, b] for a in (False, True) for b in (False, True))
            assert observed == {
                "single_only_family": single + both,
                "double_including_family": double + both,
                "both": both,
                "either": single + double + both,
                "neither": neither,
            }
    print("Independent FRAM check passed")
    for wave, recorded in reported["waves"].items():
        primary = recorded["counts"]["15"]
        print(f"{wave} at 15 m: either {primary['either']}/{recorded['both_families']}, "
              f"single {primary['single_only_family']}, double {primary['double_including_family']}, "
              f"both {primary['both']}")


if __name__ == "__main__":
    check()
