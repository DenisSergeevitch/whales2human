"""Replay the published tables. Run with Python 3.11+ from the repository root."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path


def load(name, digest):
    path = Path('experiments') / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Input changed: {name}')
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


rows = load('adeon-trains/planted.csv',
            'cd19dbe289f51e85add963cefc6ff312d3a1b63a72646663aac87ae8ef0ebcf5')

def day(name):
    return name.split('.')[1][:8]


def hits(row):
    found = int(row['pieces']) > 0
    if not found:
        return False, False
    return True, max(abs(float(row[k])) for k in ('start_off_s', 'end_off_s')) <= 2


pairs = defaultdict(dict)
for r in rows:
    key = (r['host'], r['donor'], r['donor_train'])
    level = int(r['level_db'])
    assert level not in pairs[key]
    pairs[key][level] = r
levels = [12, 15, 18, 22, 26]
assert all(sorted(p) == levels for p in pairs.values())
print('pairs', len(pairs), 'donor trains', len({k[1:] for k in pairs}))
print('level, detected, both edges, single piece, timed single piece')
for db in levels:
    sample = [p[db] for p in pairs.values()]
    singles = [r for r in sample if int(r['pieces']) == 1]
    print(db, *map(sum, zip(*(hits(r) for r in sample))),
          len(singles), sum(hits(r)[1] for r in singles))


def delta(keys, column):
    changes = [int(hits(pairs[k][26])[column]) - int(hits(pairs[k][15])[column])
               for k in keys]
    return changes.count(1), changes.count(-1), sum(changes)


def score(keys):
    return delta(keys, 1)[2] - delta(keys, 0)[2]


def wide(db):
    return sum(1 for r in rows if int(r['level_db']) == db and r['start_off_s']
               and (abs(float(r['start_off_s'])) > 2 or abs(float(r['end_off_s'])) > 2))


assert score(pairs) == wide(15) - wide(26)
print('detection gains losses net', *delta(pairs, 0))
print('timing gains losses net', *delta(pairs, 1))
print('extra net', score(pairs))
for change in (-1, 1):
    for key, p in pairs.items():
        if int(hits(p[26])[1]) - int(hits(p[15])[1]) == change:
            print('timing change', change, 'data row numbers (15,26 dB)',
                  rows.index(p[15]) + 1, rows.index(p[26]) + 1)
            break
print('omit date in either role, remaining, score')
for date in sorted({day(x) for key in pairs for x in key[:2]}):
    keep = [k for k in pairs if date not in map(day, k[:2])]
    print(date, len(keep), score(keep))
