"""Verify time relative to issue and horizon for existing forecasts. No filtering on prediction."""

import csv
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import median


def times(r, rate):
    """Forecast intervals in twentieths of a sample. The first ten are exact."""
    b = list(map(int, r["b"].split()))
    a = list(map(int, r["a"].split()))
    p = median([v - u for u, v in pairwise(b)])
    issue = 15 * p + 1000 * rate
    assert abs(float(r["issue_s"]) * 20000 * rate - 20 * b[3] - issue) < 1e-5
    last = 20 * (b[3] - b[2])
    lag = 20 * (b[2] - b[1])
    blend = 10 * p + last // 2
    d = 2 * (a[3] - b[3]) - p
    projected = 2 * (a[2] - b[3]) + a[2] - a[0] - p
    pred = {
        "median": 20 * p,
        "adjusted": 20 * p + d,
        "opposite": 20 * p - d,
        "anticipated": 20 * p + projected,
        "last": last,
        "last_plus": last + d,
        "blend": blend,
        "blend_plus": blend + d,
        "lag2": lag,
        "lag2_plus": lag + d,
    }
    for k, x in pred.items():
        assert abs(x - float(r[k + "_ms"]) * 20 * rate) < 1e-5
    if r.get("context_ms"):
        for name in ("context", "context_plus", "innovation"):
            pred[name] = Fraction(r[name + "_ms"]) * 20 * rate
        assert abs(pred["context"] + d - pred["context_plus"]) < 1e-5
        assert abs(pred["context_plus"] - projected - pred["innovation"]) < 1e-5
    if r["status"] == "scored":
        pred["return"] = 20 * (int(r["next"]) - b[3])
        assert issue < pred["return"] <= 30 * p
    if r["status"] == "in_buffer":
        assert issue - 1000 * rate < 20 * (int(r["next"]) - b[3]) <= issue
    return b[3], issue, 30 * p, pred


def audit(view, path, rate):
    end = (60000 if view == "H" else 180000) * rate
    table = defaultdict(list)
    bad = late = before = 0
    near = []
    with path.open() as f:
        for row in csv.DictReader(f):
            status = row["status"]
            if status == "before_cut":
                before += 1
                continue
            b, issue, stop, pred = times(row, rate)
            if b * 20 + issue > end * 20:
                assert status == "edge"
                late += 1
                continue
            for name, value in pred.items():
                lead = float(value - issue) / (20 * rate)
                slack = float(stop - value) / (20 * rate)
                if name == "return" and lead <= 3 and view != "H":
                    near.append((row["file"], b, int(row["next"]), lead))
                if lead <= 0 or slack < 0:
                    bad += 1
                    print("outside", view, row["file"], b, status, name, round(lead, 6), round(slack, 6))
                table[name].append((lead, slack, status))
    print(view, "before cutoff", before, "short at issue", late, "outside", bad)
    if near:
        print("S09 measured arrival within 3 ms of issue", near)
    print(
        "forecast / n, at or before issue, beyond horizon, min lead ms, min slack ms / scored, issued, with buffer"
    )
    for name, data in table.items():

        def stats(subset):
            a, b, _ = zip(*subset)
            return len(a), sum(x <= 0 for x in a), sum(y < 0 for y in b), round(min(a), 6), round(min(b), 6)

        print(
            name,
            stats([r for r in data if r[-1] == "scored"]),
            stats([r for r in data if r[-1] != "in_buffer"]),
            stats(data),
        )


if __name__ == "__main__":
    for letter, stem in zip("HBCX", ("test-array", "test-buoy-40", "test-second-40", "extension-buoy-40")):
        audit(letter, Path(sys.argv[1]) / (stem + "-cases.csv"), 500 if letter == "H" else 100)
