"""Independently replay W04 forecasts using exact count ratios."""

import csv
import hashlib
import random
import runpy
import subprocess
from fractions import Fraction
from math import isclose
from pathlib import Path

RAW = subprocess.check_output([
    "git", "show",
    "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/fourth-by-day.csv",
])
assert hashlib.sha256(RAW).hexdigest() == (
    "3de3ff597dc7d3962c66cfab909993a2fbf16572fb127cbcf119f39296637843"
)
TABLE = {}
for item in list(csv.reader(RAW.decode().splitlines()))[1:]:
    source, day = item[:2]
    if source in ("Dominica", "historical", "May", "birth") and day != "2014-04-16":
        assert day not in TABLE
        TABLE[day] = (source, list(map(int, item[2:6])))


def replay(removed):
    records = {day: values for day, values in TABLE.items() if day not in removed}
    by_source = {
        source: [sum(values[index] for tag, values in records.values() if tag == source)
                 for index in range(4)]
        for source in {tag for tag, _ in records.values()}
    }
    combined = [sum(column) for column in zip(*by_source.values())]
    scores = {}
    for day, (source, (n, y, m, z)) in sorted(records.items()):
        if source == "birth" or n == 0:
            continue
        source_n, source_y, source_m, source_z = by_source[source]
        external_n = combined[0] - source_n
        external_y = combined[1] - source_y
        external_m = combined[2] - source_m
        external_z = combined[3] - source_z
        assert min(external_n, external_m, source_m - m) > 0
        # Success and failure counts are doubled to represent half-count smoothing.
        sharp_y, sharp_no = 2 * external_y + 1, 2 * (external_n - external_y) + 1
        mild_y, mild_no = 2 * external_z + 1, 2 * (external_m - external_z) + 1
        local_y, local_no = 2 * (source_z - z) + 1, 2 * (source_m - m - source_z + z) + 1
        adjusted_y = local_y * sharp_y * mild_no
        adjusted_no = local_no * sharp_no * mild_y
        p = {
            "absolute": Fraction(sharp_y, sharp_y + sharp_no),
            "adjusted": Fraction(adjusted_y, adjusted_y + adjusted_no),
            "local": Fraction(local_y, local_y + local_no),
        }
        k = Fraction(y, n)
        loss = {name: k - 2 * k * value + value ** 2 for name, value in p.items()}
        scores[day] = (n, y, p, loss)
    return scores


def average(scores):
    return {name: sum(value[3][name] for value in scores.values()) / len(scores)
            for name in ("absolute", "adjusted", "local")}


def close(expected, actual):
    assert isclose(expected, actual, rel_tol=0, abs_tol=1e-12), (expected, actual)


module = runpy.run_path(str(Path(__file__).with_name("run.py")))
report = module["analyze"](module["read_counts"]())
main = replay(set())
assert set(main) == {row["date"] for row in report["dates"]}
for row in report["dates"]:
    n, y, p, loss = main[row["date"]]
    assert (n, y) == (row["n"], row["y"])
    for name in p:
        close(p[name], row["p"][name])
        close(loss[name], row["loss"][name])

largest = max(sorted(main), key=lambda day: main[day][0])
assert largest == report["largest"]
birth_dates = {day for day, (source, _) in TABLE.items() if source == "birth"}
for key, scores in (("mean", main), ("without_birth", replay(birth_dates)),
                    ("without_largest", replay({largest}))):
    for name, expected in average(scores).items():
        close(expected, report[key][name])

n, y = (sum(column) for column in zip(*(row[:2] for row in main.values())))
winner = min(average(main), key=average(main).__getitem__)
assert winner == report["best"]
passes = n >= 30 and len(main) >= 5
for rival in set(average(main)) - {winner}:
    # Draw positions independently and accumulate the paired loss difference.
    differences = [float(loss[rival] - loss[winner]) for _, _, _, loss in main.values()]
    rng = random.Random(261229)
    size = len(differences)
    draws = sorted(sum(differences[int(rng.random() * size)] for _ in differences) / size
                   for _ in range(10_000))
    for index, bound in zip((249, 9749), report["limits"][rival]):
        close(draws[index], bound)
    passes = passes and draws[249] > 0 and all(
        report[key][winner] < report[key][rival]
        for key in ("mean", "without_birth", "without_largest"))
assert report["verdict"] == (winner if passes else "unresolved")
losses = " ".join(f"{key}={value:.6f}" for key, value in report["mean"].items())
print(f"W04 independent check: {y}/{n} on {len(main)} dates; {losses}; {report['verdict']}")
