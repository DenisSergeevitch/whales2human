"""Does a measure of shape go with duration in the same direction everywhere?  python3 signs.py cells.csv > signs.txt
One set = one table and one number of clicks (S01, S02, S782M). Sets of one table share days and whales, so they are not independent.
Written after the cells were seen: a description, no test."""
import csv, sys
from collections import defaultdict

ROWS = [("as it is", "as_it_is"), ("beyond a common pace", "beyond"), ("beyond ties by distance", "distance_only"), ("beyond pace and neighbours", "beyond_tied"), ("the last, inside a type", "in_type_tied")]


def sets(rows):
    out = defaultdict(list)
    for r in rows:
        if r["kind"] == "relation" and r["measure_a"] == "duration" and r["first_model"] == "common pace" and r["table"] in ("S01", "S02", "S782M") and r["codas"].split()[0].isdigit(): out[r["measure_b"]].append(r)
    return {k: v for k, v in out.items() if len(v) >= 10}


def count(rows, column):
    x = [float(r[column]) for r in rows if r[column]]
    return sum(v > 0 for v in x), len(x), sum(x) / len(x), min(x), max(x)


if __name__ == "__main__":
    S = sets(csv.DictReader(open(sys.argv[1])))
    print("Duration against each measure, at one number of clicks. Sets above 0 / sets, then the mean, smallest and largest over the sets\n")
    for m, rows in S.items():
        print(f"{m}: {len(rows)} sets, " + ", ".join(f"{t} {sum(r['table'] == t for r in rows)}" for t in ("S01", "S02", "S782M")))
        for name, column in ROWS:
            up, n, mean, low, high = count(rows, column)
            print(f"  {name:28}{up:3}/{n:<3}  {mean:+.2f}  ({low:+.2f} to {high:+.2f})")
