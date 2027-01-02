"""Recompute conservative two-way bounds from T-4535. No external packages."""
import csv
from fractions import Fraction as F
import hashlib
import io
import json
from pathlib import Path
import sys

SHA = {
    "expected.json": "47a9167ad91368537f7b4904a354f0c31f4b760fb232c39bbbd8a488cd1565c2",
    "exclusions.csv": "b609ab691b0d6f96c16f5edb25ab46d9c3214858d4e82b09c3506bc69d57b042",
    "measure.py": "3a8c1748e852d0edba0c631b99f1a1b23313d0d36c4f4434012725ebe9b02f0a",
    "challenge.py": "1635d01603b2b07e0f12b79b721c64052bc61d7a2e6b2599431493ad6ca7c7e8",
    "layers.py": "38e5b19ec9624b3f8c2d0774d463136c325f1a2c35bee06d4833353c9432ab28",
}


def inputs(folder):
    text = {}
    for name, sha in SHA.items():
        data = (folder / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(f"Check release or line endings for {name}")
        text[name] = data.decode()
    doc = json.loads(text["expected.json"])
    rows = {r["case"]: r for r in csv.DictReader(io.StringIO(text["exclusions.csv"]))
            if r["group"] == "close"}
    panel = doc["panels"]["close"]
    close = doc["layers"]["close"]
    assert len(rows) == panel["strict15"] and close["eligible"] == panel["same"]
    assert len(close["floors"]) == close["counts"]["layers"]
    print("initial, eligible, same order, strict, layered, old late25",
          panel["initial"], panel["eligible"], panel["same"], panel["strict15"],
          len(close["floors"]), close["counts"]["late25"])
    for case, floor in sorted(close["floors"].items(), key=lambda p: int(p[0])):
        row = rows[case]
        gaps = [F(row[f"gap{station}_ms"]) for station in (384,705)]
        assert all((g*16).denominator == 1 and g*16 > 64 for g in gaps)
        print("case",case,row["date"],"gaps",*gaps,"hum?",row["possible_hum_file"])
        yield floor, min(gaps), max(gaps)


def certificate(floor, small, large, lateness, repick):
    # In ms throughout. Use the smaller positive gap for the unknown
    # winning receiver and the large negative gap for the reverse direction.
    drift = F(64,16) if repick else 0
    g = max(F(65,16), small-drift)
    old_cost = 1470*floor + 1450*(g+4) + 20000
    gain = F(2,27)*old_cost
    forward = floor + (gain - 1450*lateness)/1470
    reverse = F(1450*(large-drift-4-lateness)-20000,1470)
    return forward, reverse


def down(x):
    return f"{(x*1000//1)/1000:.3f}"


def main():
    root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"two-clocks"
    for floor, small, large in inputs(root):
        print("parent",floor,"ms. New lower limits in ms, rounded down")
        for repick in (False,True):
            pair = certificate(floor,small,large,25,repick)
            base = min(certificate(floor,small,large,0,repick))
            threshold = (base-15)*F(1470,1450)
            print("alternative" if repick else "both original windows",
                  "late0",down(base),"late25 forward/reverse",*map(down,pair),
                  "two-way >15",min(pair)>15,"critical allowance",down(threshold))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    main()
