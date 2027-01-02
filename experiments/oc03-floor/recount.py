"""Regroup by actual file dates and compare all six pairs of starts."""
import csv
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations
from pathlib import Path

days = defaultdict(list)
with Path(__file__).with_name('levels.csv').open() as stream:
    for row in csv.DictReader(stream):
        t = datetime.strptime(row['file'][-17:], '%y%m%d%H%M%S.flac')
        assert (t.year, t.month) == (2019, 11)
        days[t.day].append((Decimal(row['high_db']), Decimal(row['low_db'])))

assert set(days) == {d + offset for d in range(2, 8) for offset in (0, 7, 14)}
assert all(len(rows) == 4 for rows in days.values())
for middle in (False, True):
    passing = []
    for d in range(2, 8):
        margins = []
        for col in (0, 1):
            widths = []
            for date in (d, d+7, d+14):
                values = sorted(pair[col] for pair in days[date])
                if middle:
                    values = values[1:-1]
                widths.append(max(abs(a-b) for a, b in combinations(values, 2)))
            margins.append([w - widths[0] for w in widths[1:]])
        if all(h >= 3 and h > l for h, l in zip(*margins)):
            passing.append(d)
    print('middle' if middle else 'range', passing)
