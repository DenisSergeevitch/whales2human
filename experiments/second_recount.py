import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

root = Path(sys.argv[1])
records = defaultdict(list)
release = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
                   [30655, 23390, 31620, 26830, 35600, 34260, 32485]))
with (root/"S01/sperm-whale-dialogues.csv").open() as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        if r["REC"][2:6] in release:
            marks = [Decimal(r["TsTo"])]
            for j in range(1, int(r["nClicks"])):
                marks.append(marks[-1]+Decimal(r[f"ICI{j}"]))
            records[r["REC"]].append((marks[0], line, r["Whale"], marks))

found = set()
for rec, events in records.items():
    ordered = sorted(events)
    bs = [e for e in ordered if e[2] == "1"]
    for b, c in zip(bs, bs[1:]):
        dt = c[0]-b[0]
        if dt > 10 or c[0] <= b[3][-1] or not (3 <= b[0] < release[rec[2:6]]-30):
            continue
        before = ordered[:ordered.index(b)]
        if not before or max(e[3][-1] for e in before) >= b[0]:
            continue
        a = before[-1]
        if a[2] != "2" or len(a[3]) < 4 or not .5 <= b[0]-a[3][-1] <= 5:
            continue
        if any(abs(t-v[0]) <= Decimal(".01") for v in (a, b, c)
               for e in events if e != v for t in e[3] if v == c or t <= b[0]):
            continue
        key = a[1], b[1], c[1], int(dt <= 3)
        found.add(key)
        if dt <= 3:
            print(key, dt)
        if len(c[3]) == 1 or len(b[3]) == 1:
            print("single", key)

reported = set()
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("trial "):
        key = tuple(map(int, line.split()[1:5]))
        if key[-1] >= 0:
            reported.add(key)
print(len(found), Counter(t[-1] for t in found), found ^ reported)
assert found == reported
