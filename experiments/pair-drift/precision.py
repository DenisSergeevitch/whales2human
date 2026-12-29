import argparse
import csv
import gzip
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "whale-minutes" / "minutes"


def endpoints(row):
    rec, f, m = row["rec"], row["file"], int(row["m"])
    return [(rec, f, m + t, row[k]) for k, t in (("B", 4), ("C", 3), ("B", 3), ("C", 4))]


def gain(row, angles, changes):
    end_b, start_c, start_b, end_c = [angles[k] + changes.get(k, 0) for k in endpoints(row)]
    z = (end_b + start_c - start_b - end_c + 18000) % 36000 - 18000
    y = 10 + 10 * ((z > 0) - (z < 0))
    p = round(20 * float(row["own"]))
    v = int(row["vote"])
    return Fraction((y - p)**2 - (y - p - v)**2, 400)


def score(rows, angles, changes):
    days = defaultdict(list)
    for r in rows:
        days[r["date"]].append(gain(r, angles, changes))
    return mean(mean(v) for v in days.values())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    blocks = defaultdict(list)
    with args.rows.open() as f:
        for r in csv.DictReader(f):
            if r["block"]:
                blocks[r["block"]].append(r)
    angles = {}
    for path in ROOT.glob("BLE*.csv.gz"):
        with gzip.open(path, "rt") as f:
            for r in csv.DictReader(f):
                key = (path.name[:-7], r["recording"], int(r["minute"]), r["whale"])
                angles[key] = int(Decimal(r["bearing"]) * 100)
    base = {b: score(rows, angles, {}) for b, rows in blocks.items()}
    avg = mean(base.values())
    print("original", float(avg))
    trials = []
    for b, rows in blocks.items():
        best = 0
        for r in rows:
            assert abs(float(gain(r, angles, {})) - float(r["gain"])) < 1e-12
            if abs(int(r["later"])) > 1 or int(r["vote"]) == 0:
                continue
            offset = 4 * int(r["vote"])
            edits = dict(zip(endpoints(r), (offset, offset, -offset, -offset)))
            change = (score(rows, angles, edits) - base[b]) / len(blocks)
            if change > best:
                best = change
                trial = (change, b, edits)
        if best:
            trials.append(trial)
    combined = {}
    for change, b, edits in sorted(trials, key=lambda x: (-x[0], x[1])):
        assert combined.keys().isdisjoint(edits)
        combined.update(edits)
        avg += change
        print("block change and new mean", b, float(change), float(avg))
        for key, offset in edits.items():
            raw = angles[key] + offset
            assert round(Fraction(raw, 10)) * 10 == angles[key]
            print(*key, angles[key], raw)
        if avg > 0:
            break
    after = {b: score(rows, angles, combined) for b, rows in blocks.items()}
    assert mean(after.values()) == avg
    affected = sum(gain(r, angles, combined) != gain(r, angles, {}) for group in blocks.values() for r in group)
    print("readings, changed losses, wins, mean", len(combined), affected,
          sum(v > 0 for v in after.values()), float(avg))


if __name__ == "__main__":
    main()
