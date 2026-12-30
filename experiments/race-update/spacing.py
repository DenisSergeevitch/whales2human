"""Post-score overlap diagnostic. Read only the input CSV and saved line pairs."""
import csv
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def reported(label):
    take = False
    for line in (HERE/"repeats.txt").read_text(encoding="utf8").splitlines():
        if "first_line" in line:
            take = line.split()[0] == label
        elif line.startswith("date anchors"):
            take = False
        elif take and line and line[0].isdigit():
            fields = line.split()
            assert len(fields) == 16
            yield fields


def capacity(items, left):
    # Equal-length closed intervals. Earliest end leaves every later option open.
    end = None
    count = 0
    for start in sorted(items):
        if end is None or start-left > end:
            end = start + 15
            count += 1
    return count


def run(label, path):
    pin, = [v.split()[0] for v in (HERE/"pins.sha256").read_text().splitlines()
            if v.split()[1] == label]
    assert sha256(Path(path).read_bytes()).hexdigest() == pin
    groups = defaultdict(list)
    byline = {}
    keep = {"sw"+row[2] for row in reported(label)}
    with open(path, encoding="utf-8-sig", newline="") as src:
        for line, row in enumerate(csv.DictReader(src), 2):
            if row["Tag"].strip()[:5] not in keep:
                continue
            n = int(float(row["nClicks"]))
            if n < 3 or any(Decimal(row["ICI"+str(k)]) <= 0 for k in range(1, min(n, 41))):
                continue
            cell = row["Tag"].strip(), row["REC"].strip()
            t = Decimal(row["TsTo"])
            wearer = int(row["Whale"]) == 1
            assert wearer == (Decimal(row["Focal"]) == 1)
            groups[cell].append((t, line, wearer))
            byline[line] = (cell, t, wearer)
    selected = defaultdict(list)
    tested = set()
    for a, b, date, extra, long, _, c, *tail in reported(label):
        a, b = int(a), int(b)
        assert a not in tested
        tested.add(a)
        (tag, rec), x, wearer = byline[a]
        assert wearer and tag[2:5] == date
        s = x+1
        future = sorted(m for m in groups[tag, rec] if m[0] > s)
        r, line, same = future[0]
        assert same and b == line and 0 < r-s <= 9
        assert all(w for u, _, w in future if u <= r+1)
        assert sum(u <= r+1 for u, _, _ in future) == 1+int(extra)
        assert future[-1][0] > r+1
        assert int(long) == (future[-1][0] >= s+15)
        assert int(c) == any(not w and u <= s+15 for u, _, w in future)
        # Positive W hazard on the full 20 ms interval, later support,
        # uniform forbidden mass strictly positive, all from the saved report.
        if long == "1" and tail[-2] == "1" and Decimal(tail[2]) > 0:
            selected[date].append(s)
    print(label, "verified", len(tested))
    print("date long_positive disjoint_16s disjoint_45s")
    counts = []
    for day, items in sorted(selected.items()):
        row = len(items), capacity(items, 1), capacity(items, 30)
        assert row[0] >= row[1] >= row[2] > 0
        print(day, *row)
        counts.append(row)
    print("sum", *map(sum, zip(*counts)))


if __name__ == "__main__":
    assert capacity([0, 16, 32], 1) == 2
    assert capacity([0, 45, 46], 30) == 2
    for case, f in zip(("original", "both", "s01-time"), sys.argv[1:], strict=True):
        run(case, f)
