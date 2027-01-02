"""Recount phase results without importing or running the scorer."""
from collections import defaultdict
from decimal import Decimal
from math import isclose
import json
from pathlib import Path
import subprocess
import sys

REVISION = "8f90e2d502a94403471a2b97830e937c86f29dc1"
SLICES = {"2017-07-16": 1, "2017-07-31": 1, "2017-09-18": 2, "2017-10-28": 3}


def reconstruct_ticks(date, pieces):
    elapsed = 0
    ticks = set()
    for i in range(1, pieces + 1):
        file = f"{REVISION}:experiments/coda-hush/clicks/{date}-{i}.txt"
        chunk = subprocess.check_output(["git", "show", file], text=True)
        lines = chunk.splitlines()
        for token in " ".join(lines[1:] if i == 1 else lines).split():
            elapsed += int(token.partition("/")[0])
            ticks.add(elapsed)
    return ticks


def distance(time, anchor, period):
    unwrapped = abs(Decimal(str(time)) - Decimal(str(anchor))) / Decimal(str(period))
    fraction = unwrapped % 1
    return min(fraction, 1 - fraction)


def average(items):
    return sum(items) / len(items)


def verify_panel(rows, result, ticks):
    counts = defaultdict(int)
    scenario_cells = defaultdict(lambda: defaultdict(list))
    for row in rows:
        real = row["real"]
        control = row["control"]
        counts["matched"] += control is not None
        for name in ("real", "control", "placebo"):
            branch = row[name]
            if branch is None:
                counts[f"{name}_unmatched"] += 1
                continue
            counts[f"{name}_{branch['state']}"] += 1
            if branch["state"] not in ("clean", "masking"):
                continue
            marks = branch["returns"]
            assert all(round(mark * 100_000) in ticks for mark in marks)
            assert branch["c"] < marks[0] < marks[1] < marks[2] <= branch["c"] + 5 * branch["period"]
            own = [distance(mark, branch["b"], branch["period"]) for mark in marks]
            reset = [distance(mark, branch["c"], branch["period"]) for mark in marks]
            for measured, expected in zip(own + reset, branch["own"] + branch["reset"], strict=True):
                assert isclose(float(measured), expected, abs_tol=1e-9)
            if name != "placebo" and control and branch["state"] == "clean":
                counts[f"{name}_interrupted"] += branch["interrupted"]
        for kind in ("all", "continued", "interrupted"):
            for match in (True, False):
                pair = [real, control] if match else [real, real]
                if any(item is None or item["state"] != "clean" for item in pair):
                    continue
                if kind != "all" and any(item["interrupted"] != (kind == "interrupted") for item in pair):
                    continue
                values = []
                for branch in pair:
                    for anchor in ("b", "c"):
                        values.append(average([
                            distance(mark, branch[anchor], branch["period"]) for mark in branch["returns"]
                        ]))
                group = kind if match else f"{kind}_real_only"
                scenario_cells[group][row["coda"]].append(values)
    for name, original in result["counts"].items():
        if name.startswith(("real_", "control_", "placebo_")):
            assert counts[name] == original, (name, original, counts[name])
    for name in ("matched", "real_interrupted", "control_interrupted"):
        assert counts[name] == result[name]
    for kind in ("all", "continued", "interrupted"):
        for group in (kind, f"{kind}_real_only"):
            cells = scenario_cells[group]
            assert result[group]["pairs"] == sum(map(len, cells.values()))
            assert result[group]["codas"] == len(cells)
            keys = ("real_own", "real_reset", "comparator_own", "comparator_reset")
            for i, key in enumerate(keys):
                if cells:
                    value = average([average([row[i] for row in cell]) for cell in cells.values()])
                    assert isclose(result[group][key], float(value), abs_tol=1e-9)


def main():
    score_path, case_path = map(Path, sys.argv[1:])
    score = json.loads(score_path.read_text(encoding="utf-8-sig"))
    cases = json.loads(case_path.read_text(encoding="utf-8"))
    for date, pieces in SLICES.items():
        ticks = reconstruct_ticks(date, pieces)
        for separation in (1, 2):
            key = f"{date} / {separation} ms"
            rows = [row for row in cases if row["date"] == date and row["separation"] == separation]
            verify_panel(rows, score[key], ticks)
        focus = score[f"{date} / 1 ms"]
        print(date, "opportunities", sum(row["date"] == date and row["separation"] == 1 for row in cases),
              "matched", focus["matched"], "interruption pairs", focus["interrupted"]["pairs"])
    print("Recounted both separation panels, raw timestamp membership, resolutions and phase arithmetic.")


if __name__ == "__main__":
    main()
