"""Recount from source with rational times and sets of winning click numbers."""
import csv
import hashlib
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
    raise ValueError("Unexpected input")

limits = {"sw061b": 26738, "sw078a": 35538, "sw085a": 34153, "sw090b": 32423,
          "sw106a": 30598, "sw114b": 23339, "sw119b": 31572}
voices = defaultdict(lambda: defaultdict(list))
marks = {}
openings = []
with path.open(encoding="utf-8-sig", newline="") as stream:
    for line, row in enumerate(csv.DictReader(stream), 2):
        tag = row["Tag"]
        if tag not in limits:
            continue
        bout = tag, row["REC"], row["Bout"]
        role = row["Whale"]
        start = F(row["TsTo"])
        if not role or "" in bout or not (9925 if tag == "sw106a" else 0) <= start < limits[tag]:
            continue
        voices[bout][role].append((start, line))
        gaps = []
        for j in range(1, int(F(row["nClicks"]))):
            value = F(row.get("ICI"+str(j)) or "0")
            if value <= 0:
                break
            gaps.append(value)
        marks[line] = list(accumulate([start]+gaps))
        if len(gaps) < 8 or min(gaps[:8])*1000 < 15 or max(gaps[:2])*100 > 23:
            continue
        offset = 0 if max(gaps[:2])*10 < 1 else 1 + (gaps[1] > gaps[0])
        six = sorted(gaps[offset:offset+6])
        t = marks[line][8]
        if 6 <= (six[2]+six[3])*100 <= 12 and t+10 < limits[tag]:
            openings.append((t, line, bout, role))

used = set()
days = defaultdict(list)
for t, line, bout, role in sorted(openings):
    other = voices[bout]
    prev = [(s, -i, b) for b in other if b != role for s, i in other[b] if s < t]
    if not prev:
        continue
    recent, neg, b = max(prev)
    if recent < t-10 or recent >= marks[line][0]:
        continue
    older = [s for s, i in other[b] if recent-30 <= s < recent]
    if not older or any(marks[line][0] <= m < t for s, i in other[b] for m in marks[i]):
        continue
    if -neg in used:
        continue
    used.add(-neg)
    future = sorted((s, i) for s, i in other[b] if t <= s <= t+10)
    if not future:
        continue
    y, target = future[0]
    ticks = {k: m for k, m in enumerate(marks[line], 1) if k >= 9 and m <= t+10}
    wins = {k for k, m in ticks.items() if y-2 <= m < y}
    w = min((k for k in ticks if 10*(ticks[k]-marks[line][k-2]) >= 1), default=None)
    clock = min((k for k in ticks if ticks[k]+2 >= 2*recent-max(older)), default=None)
    days[bout[0]].append((wins, w, clock))
    print(line, target, "W", w, "clock", clock, "winning positions", sorted(wins))

scores = []
for tag, rows in sorted(days.items()):
    def training(k):
        return mean(F(sum(k in wins for wins, _, _ in group), len(group))
                    for key, group in days.items() if key != tag)
    best = max(range(9, 42), key=training) if len(days) > 1 else None
    totals = [sum(col) for col in zip(*[(w in wins, 9 in wins, best in wins,
                                         clock in wins, bool(wins)) for wins, w, clock in rows])]
    print(tag, "k", best, "n", len(rows),
          *("NA" if best is None and i == 2 else n for i, n in enumerate(totals)))
    scores.append([F(n, len(rows)) for n in totals])
print("mean", *("NA" if len(days) == 1 and i == 2 else f"{float(mean(col)):.6f}"
                for i, col in enumerate(zip(*scores))))
