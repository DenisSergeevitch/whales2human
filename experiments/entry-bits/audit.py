"""Independent prefix and role census. Uses no fitted quantities."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

TAGS = '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split()
SECOND = 1_000_000


def micro(value):
    return round(Decimal(value) * SECOND)


def load(source):
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Unexpected S19A digest')
    limits = {}
    with Path(__file__).parents[1].joinpath('behaviour-labels/deployments.csv').open() as f:
        for record in csv.DictReader(f):
            tag = record['tag'].split('_')[1]
            limits[tag] = micro(record['on_whale_s']), micro(record['off_whale_s'])
    limits['091a'] = limits['091a'][0], 6431 * SECOND
    rows = defaultdict(list)
    with source.open() as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            key = row['Tag'][2:]
            if key not in TAGS or row['Tag'] != 'sw' + key:
                continue
            start = micro(row['TsTo'])
            lo, hi = limits[key]
            if lo <= start <= hi:
                role = Decimal(row['Focal'])
                if role not in (0, 1):
                    raise ValueError(f'Nonbinary role at line {line}')
                rows[key].append((start, line, int(role), row))
    return limits, rows


def queries(rows, lo, hi):
    rows.sort()
    latest = {row['REC']: t for t, _, _, row in rows}
    for i, (start, line, role, row) in enumerate(rows):
        if not role or start < lo + 10 * SECOND:
            continue
        # The two immediate neighbors suffice for censoring in time order.
        if i and rows[i-1][0] >= start - 2000:
            continue
        after = rows[i+1] if i+1 < len(rows) else None
        issue = start
        logs = []
        for pos in range(2, 7):
            raw = row[f'ICI{pos-1}']
            if not raw or raw.lower() == 'nan':
                break
            gap = micro(raw)
            if not 15_000 <= gap <= 600_000:
                break
            issue += gap
            logs.append(math.log(gap / SECOND))
            deadline = issue + 2 * SECOND
            if deadline > hi or (after and after[0] <= issue):
                break
            if pos == 2:
                continue
            if not row['REC'].strip():
                raise ValueError(f'Missing REC at line {line}')
            if pos == 3:
                low, high = sorted(logs)
                if abs(logs[1] - logs[0]) != high - low:
                    raise ArithmeticError('Order invariance failed')
            label = after[2] if after and after[0] <= deadline else 2
            yield line, pos, label, latest[row['REC']] >= deadline


def report(tag, data):
    for k in (3, 4, 5, 6, 'primary'):
        subset = [(line, label, edge) for line, pos, label, edge in data
                  if (pos >= 4 if k == 'primary' else pos == k)]
        counts = []
        for edge_only in (False, True):
            keep = [(line, label) for line, label, edge in subset if edge or not edge_only]
            classes = Counter(label for _, label in keep)
            counts.extend([len(set(line for line, _ in keep)), len(keep),
                           classes[0], classes[1], classes[2]])
        print(tag, k, *counts)


def main(source):
    limits, rows = load(source)
    print('tag click rows queries other own none edge_rows edge_queries edge_other edge_own edge_none')
    total = []
    both = 0
    for tag in TAGS:
        data = list(queries(rows[tag], *limits[tag]))
        report('sw' + tag, data)
        both += {0, 1} <= {label for _, pos, label, _ in data if pos >= 4}
        total.extend(data)
    report('all', total)
    print('primary dates with both start classes', both)
    print('click 3 order invariance passed', sum(pos == 3 for _, pos, _, _ in total))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
