"""Replay from the repository root. Python 3.10+ standard library."""

from pathlib import Path
import hashlib
import csv

source = Path("experiments/who-bends-first/departures-061.csv")
assert hashlib.sha256(source.read_bytes()).hexdigest() == "7a4e130d016edc4d53db522ae11ea9b70c35d5c4ff822539f76a9f427b9d408f"
with source.open(newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

from statistics import median
from collections import defaultdict

by = defaultdict(dict)
for r in rows:
    t = round(10*float(r["seconds_from_gone"]))
    key = int(r["departure"]), r["tag"]
    assert t not in by[key]
    by[key][t] = float(r["pitch_deg"])


def delay(v, deg, centered):
    base = [p for t,p in v.items() if -1200 <= t <= -300]
    if not base:
        return None
    threshold = (median(base) if centered else 0)-deg
    hits = [t for t,p in v.items() if -200 <= t <= 0 and p >= threshold]
    if not hits or v[0] >= threshold:
        return None
    last = max(hits)
    # Walk backwards from the pressure landmark independently.
    assert last == next(t for t in sorted(v, reverse=True) if t <= 0 and v[t] >= threshold)
    return -last


print("samples", len(rows), "tag windows", len(by))
for deg, centered in [(10, True),(5, True),(20, True),(10, False)]:
    print("degrees", deg, "centered", centered)
    print("departure b c difference | error-zero error-first (seconds)")
    first = None
    for k in (1,2,3):
        b,c = [delay(by[k,t], deg, centered) for t in ("061b","061c")]
        if b is None or c is None:
            print(k, "unsupported")
            continue
        d = c-b
        print(k, b/10, c/10, d/10, end=" | ")
        if k == 1:
            first = d
            print("reference")
        elif first is not None:
            print(abs(d)/10, abs(d-first)/10)
        else:
            print("missing reference")
