"""Rebuild warnings starting from buzzes, before comparing to check.py."""

import csv
import hashlib
import math
import runpy
import sys
from bisect import bisect_right
from datetime import datetime
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from statistics import mean


def marks(data, tag, day):
    midnight = datetime(2017, 7, day)
    index = {}
    for row in data:
        if row["ind"] != "sw17_" + tag:
            continue
        printed = datetime.fromisoformat(row["GMTtime"]) - midnight
        start = int(printed.total_seconds()) * 1000 + round(Decimal(row["sfromtot"]) % 1 * 1000)
        duration = round(Decimal(row["duration"]) * 1000)
        if duration:
            index.setdefault(start, (start, start + duration, row))
    return sorted(index.values())


def separation(a, b):
    x, y = [math.radians(float(r["Lat_whale"])) for r in (a, b)]
    z = math.radians(float(a["Lon_whale"]) - float(b["Lon_whale"]))
    u, v = [6371000 - float(r["depth_first"]) for r in (a, b)]
    h = math.sin((x - y) / 2) ** 2 + math.cos(x) * math.cos(y) * math.sin(z / 2) ** 2
    return math.sqrt((u - v) ** 2 + 4 * u * v * h)


def rebuild(data, pair, day, low, high, gap):
    result = {}
    for a, b in ("ab", "ba"):
        recipient = marks(data, pair + b, day)
        starts = [t for t, _, _ in recipient]
        for (t0, t1, r), (u, stop, buzz) in pairwise(marks(data, pair + a, day)):
            if r["label"] != "RC" or buzz["label"] != "BUZZ" or stop - u <= 2000:
                continue
            s = ((u - 1) // 5000) * 5000
            t = s + gap * 1000
            if not (low * 1000 <= t0 <= s - 5000 and s < t1 and t + 5000 <= high * 1000):
                continue
            j = bisect_right(starts, t) - 1
            if j < 0:
                continue
            v, end, rc = recipient[j]
            if not (low * 1000 <= v <= t - 5000 and t < end and rc["label"] == "RC"):
                continue
            if any(row["depth_first"] in ("NA", "") for row in (r, rc)):
                continue
            result[int(buzz[""])] = (pair + b, int(rc[""]), v, end, u, s, t, separation(buzz, rc))
    return result


def compare(keys, rows):
    assert set(keys) == {w.cue for w in rows} and len(keys) == len(rows)
    errors = []
    for w in rows:
        tag, train, v, end, u, s, t, d = keys[w.cue]
        assert (w.tag, w.train, w.same, w.hit) == (tag, train, v + 5000 <= s, end <= t + 5000)
        assert w.lead == (t - u) / 1000 and w.remaining == (end - t) / 1000
        errors.append(abs(d - w.distance))
        for q in (0, 2):
            for err in (1000, 5000):
                for deadline in [t, end] if w.hit else [t]:
                    # Absolute earliest and latest times in milliseconds.
                    unc = 2 * err + (deadline - v + 2000 + q * 1000) / 100
                    first = u + 1000 * q - 2000 + max(0, d - unc) / 1.6
                    last = u + 1000 * q + 2000 + (d + unc) / 1.4
                    label = "fits" if last <= deadline else "late" if first > deadline else "?"
                    assert w.status(q, err, deadline == end) == label
    assert max(errors) < 1e-6
    print(rows[0].tag[:3], len(keys), "warnings, maximum distance discrepancy (m)", max(errors))
    same = [(keys[w.cue], w.gain) for w in rows if w.same]
    for speed in (1400, 1500, 1600):
        gains = []
        for i in range(-20000, 20001):
            selected = [
                g
                for (tag, _, _, _, u, _, t, d), g in same
                if d / speed * 1000 + 2000 <= t - u + (i if tag[-1] == "a" else -i) / 10
            ]
            if selected:
                gains.append(mean(selected))
        print("grid", speed, f"{min(gains):+.7f} to {max(gains):+.7f}")


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if not __debug__ or hashlib.sha256(path.read_bytes()).hexdigest() != (
        "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
    ):
        raise ValueError("Check file version and enable assertions")
    with path.open(encoding="utf-8", newline="") as src:
        data = list(csv.DictReader(src))
    independent = [
        rebuild(data, "182", 1, 62236, 108052, 37),
        rebuild(data, "186", 5, 83333, 128792, 45),
    ]
    audit = runpy.run_path(str(Path(__file__).with_name("check.py")))["audit"]
    for keys, rows in zip(independent, audit(path), strict=True):
        compare(keys, rows)
