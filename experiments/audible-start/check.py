"""Recount opportunities, targets, exposure and proper scores without importing the study."""

from collections import defaultdict
import csv
from decimal import Decimal
import json
from math import fsum, log, log1p
from pathlib import Path
import subprocess
import sys

import xlrd


def check_gain(date, value):
    # Allow for differences in optimizer stopping points across BLAS builds.
    reference = {"sw140": -0.44133, "sw143": 0.12279}[date]
    assert abs(value - reference) <= 0.00005, (date, value, reference)


def check(root, path):
    supplied = {}
    with open(path, newline="") as stream:
        for r in csv.DictReader(stream):
            key = r["file"], int(r["tick"])
            assert key not in supplied
            supplied[key] = r
    results = defaultdict(list)
    for book in sorted(root.glob("sw*_Coda_*.xls")):
        if book.stem in {
            "sw140b_Coda_" + str(i) for i in [7, 8, 19, 21, 26, 27, 28, 30, 31, 33, 36, 38]
        }:
            continue
        if book.stem == "sw143a_Coda_8":
            continue
        sheet = xlrd.open_workbook(str(book)).sheets()[0]
        owners = sheet.col_values(1)[1:]
        times = [Decimal.from_float(t) * 100 for t in sheet.col_values(4)[1:]]
        assert set(owners) <= {0, 1}
        wear = [t for t, w in zip(times, owners) if w == 1]
        other = [t for t, w in zip(times, owners) if w == 0]
        # Build opportunities forwards from each preceding start.
        probe = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=duration_ts,sample_rate,channels",
                "-of",
                "json",
                str(book.with_suffix(".flac")),
            ]
        )
        (audio,) = json.loads(probe)["streams"]
        assert audio["channels"] == 1 and int(audio["sample_rate"]) == 60000
        expected = set()
        for start in wear:
            for tick in range(
                max(300, int(start // 20) * 20 + 100), int(start // 20) * 20 + 801, 20
            ):
                if tick - start < 100 or any(start < t < tick for t in wear):
                    continue
                if (tick + 20) * 600 <= audio["duration_ts"]:
                    expected.add(tick)
        for t in sorted(expected):
            row = supplied.pop((book.stem, t))
            y = int(any(0 <= a - t < 20 for a in wear))
            assert y == int(row["start"])
            marked = any(20 < t - a <= 80 for a in other)

            def value(k):
                p = float(row[k])
                return log(p) if y else log1p(-p)

            results[book.stem[:5]].append(
                (
                    y,
                    marked,
                    value("audio") - value("base"),
                    value("marked") - value("base"),
                    float(row["cue"]),
                )
            )
    assert not supplied and len(results) == 2
    for date, rows in results.items():
        n = len(rows)
        gain = [1000 * fsum(r[j] for r in rows) / n for j in (2, 3)]
        flagged = [r for r in rows if r[1]]
        # Diagnostic only. Rank the same number of clocks as have marked openings.
        top = sorted(rows, key=lambda r: -r[-1])[: len(flagged)]
        print(
            date,
            n,
            sum(r[0] for r in rows),
            len(flagged),
            sum(r[0] for r in flagged),
            "gains %.6f %.6f" % tuple(gain),
            "top clocks marked, starts",
            sum(r[1] for r in top),
            sum(r[0] for r in top),
        )
        check_gain(date, gain[0])


if __name__ == "__main__":
    check(Path(sys.argv[1]) / "S04", sys.argv[2])
