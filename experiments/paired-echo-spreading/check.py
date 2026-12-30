"""Independent recount using depth and hypotenuse geometry and covariances."""

import csv
import gzip
import hashlib
import io
import json
import math
import statistics
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"
DIRECT_DIGEST = "b633c151f38b63cd65b36496192fd3a3a274d0b5503014d676f3319004d507b4"
ECHO_DIGEST = "36c48f937f15e628e1c7a316abd239b1a5c5fc96eac9b05d657bfbf039c4e300"


def read(filename, digest):
    path = f"experiments/softer-when-faster/{filename}.csv.gz"
    body = subprocess.check_output(["git", "show", f"{REVISION}:{path}"])
    assert hashlib.sha256(body).hexdigest() == digest
    return csv.DictReader(io.StringIO(gzip.decompress(body).decode("utf-8")))


def index(row):
    return row["recorder"], row["recording"], row["whale"], row["half"]


def lengths(tan_direct, tan_echo):
    tangent_sum = tan_direct + tan_echo
    depth = (tan_echo - tan_direct) / tangent_sum
    range_ = 2 / tangent_sum
    return math.hypot(range_, 1 - depth), math.hypot(range_, 1 + depth)


def adjusted(first, second, time):
    cov = statistics.covariance
    n = len(time)
    return (n - 1) * (cov(first, second)
                     - cov(first, time) * cov(second, time) / statistics.variance(time))


def recount():
    direct = {index(row): row for row in read("blocks", DIRECT_DIGEST)}
    series = defaultdict(list)
    for row in read("echoes", ECHO_DIGEST):
        locator = index(row)
        block = direct[locator]
        recorder, recording, whale, half = locator
        day = date.fromisoformat(f"{recording[:4]}-{recording[4:6]}-{recording[6:8]}")
        if (recorder in ("2022", "HAT2018-381")
                or recorder == "VAC2018-510" and day >= date(2019, 7, 11)
                or recorder == "VAC2019-510" and day >= date(2020, 6, 30)):
            continue
        gap = float(block["gap"] or "nan")
        if not 0.35 <= gap <= 2 or int(row["pairs"]) < 8:
            continue
        if not 0.50 <= int(block["clicks"]) * gap / 30 <= 1.10:
            continue
        down, up, l_direct, l_echo = (float(row[name] or "nan")
                                      for name in ("down", "up", "click", "echo"))
        if not all(math.isfinite(value) for value in (down, up, l_direct, l_echo)):
            continue
        series[recorder, recording, whale, day].append(
            (int(half), math.log2(gap), down, up, l_direct, l_echo)
        )

    totals = []
    dates = set()
    row_count = 0
    for (*_, day), track in series.items():
        if statistics.median(abs(row[2]) for row in track) > 10:
            continue
        kept = []
        for half, log_gap, down, up, l_direct, l_echo in track:
            if not abs(down) <= 20 or not abs(down) < up <= 60:
                continue
            tangents = [math.tan(math.radians(angle)) for angle in (down, up)]
            if sum(tangents) < 0.20:
                continue
            length_direct, length_echo = lengths(*tangents)
            kept.append((half, log_gap, l_direct, l_echo,
                         l_direct + 20 * math.log10(length_direct),
                         l_echo + 20 * math.log10(length_echo)))
        if len(kept) < 5:
            continue
        time, pace, *levels = zip(*kept)
        denominator = adjusted(pace, pace, time)
        if denominator <= 1e-12:
            continue
        totals.append([denominator, *(adjusted(pace, y, time) for y in levels)])
        dates.add(day)
        row_count += len(kept)
    denominator, *numerators = map(math.fsum, zip(*totals))
    return row_count, len(totals), len(dates), [value / denominator for value in numerators]


if __name__ == "__main__":
    test = lengths(0.5 / 3, 1.5 / 3)
    assert all(math.isclose(a, b, rel_tol=1e-14)
               for a, b in zip(test, (math.sqrt(9.25), math.sqrt(11.25))))
    path = Path(__file__).with_name("score.py")
    report = json.loads(subprocess.check_output([sys.executable, "-I", str(path)]))["primary"]
    n, tracks, days, independent = recount()
    assert (n, tracks, days) == (report["rows"], report["tracks"], report["dates"])
    errors = []
    for key, offset in (("raw", 0), ("corrected", 2)):
        direct, echo = independent[offset:offset + 2]
        for first, second in zip((direct, echo, (direct + echo) / 2), report["point"][key]):
            errors.append(abs(first - second))
    assert max(errors) <= 1e-9
    print(f"CHECK_PASS rows={n} tracks={tracks} dates={days} max_diff={max(errors):.3g}")
