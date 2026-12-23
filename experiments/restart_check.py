"""Independent calculation from CSV positions and integer units."""
from collections import defaultdict
import csv
import datetime
import hashlib
import math
import pathlib
import statistics
import sys


def check(root, table, code, filename, digest, rounded):
    path = root / code / filename
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    pacific = code == "S02"
    valid = defaultdict(list)
    with path.open(encoding="utf-8-sig") as source:
        data = csv.reader(source)
        next(data)
        for line, row in enumerate(data, 2):
            try:
                day = datetime.datetime.strptime(row[6] if pacific else row[12],
                                                 "%Y-%m-%d" if pacific else "%Y%m%d").date()
            except ValueError:
                continue
            if pacific and int(row[10]) < 7:
                continue
            start = 12 if pacific else 13
            # Convert source decimal strings to integers in common units.
            gaps = [float(x or 0) for x in row[start:start+6]]
            if rounded:
                gaps = [round(x*1000) for x in gaps]
            else:
                gaps = [round(x*10**12) for x in gaps]
            tempo = sorted(gaps[:3])[1]
            if min(gaps) <= 0 or gaps[3]*2 <= 3*tempo:
                continue
            a, b, c, _, e, f = map(math.log, gaps)
            valid[str(day)].append((tempo, line, f-e, b-a, c-b))
    costs = []
    for day, calls in valid.items():
        calls.sort()
        pairs = {}
        for left, right in zip(calls[::2], calls[1::2]):
            if right[0]/left[0] <= 1.2:
                pairs[left[1]], pairs[right[1]] = right, left
        errors = []
        for tempo, line, y, pred, last in calls:
            record = table.pop((code, str(rounded), str(line)))
            assert day == record["day"]
            for field, number in zip(("target", "opening", "last"), (y, pred, last)):
                assert abs(number-float(record[field])) < 1e-10, (line, field, number)
            if line in pairs:
                assert int(record["partner"]) == pairs[line][1]
                assert abs(float(record["swapped"])-pairs[line][3]) < 1e-10
            else:
                assert record["partner"] == record["swapped"] == ""
            errors.append([abs(y), abs(y-last), abs(y-pred)])
        costs.append(list(map(statistics.fmean, zip(*errors))))
    print(code, rounded, sum(map(len, valid.values())), len(costs), *map(statistics.fmean, zip(*costs)))


root = pathlib.Path(sys.argv[1])
with open(sys.argv[2]) as f:
    records = list(csv.DictReader(f, delimiter="\t"))
table = {(r["source"], r["rounded"], r["line"]): r for r in records}
assert len(table) == len(records)
for rounded in (0, 1):
    check(root, table, "S02", "pacific_coda_data.csv",
          "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf", rounded)
    check(root, table, "S03", "codasp.galapagos.20260423.csv",
          "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d", rounded)
assert not table
print(len(records), "rows agree")
