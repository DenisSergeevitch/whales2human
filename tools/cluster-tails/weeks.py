"""Adapter for the already-scored T-5591 case set, with checks before use."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Cluster

PARENT = Path(__file__).resolve().parents[2] / 'experiments' / 'listener-horizons'
PINS = {
    'panels.py': 'ffb65176113cbfe2f876f69ad70e645e2f8dd91ab8e043ddf83186889aff1d91',
    'archive.py': '50346a18077c30c8fdeea0bf1f7f08dc146100482ebfd9e53eacd13743ac26b2',
    'windows.py': '3d975260f1581413bedbf55559f78bb8a07dfbb356b928af3a8b515aabee7d59',
    'curve.txt': 'a7e128bba5874f688a71bd9b2e24236db915d7861429b4a1bef836f85855f434',
    'precision.txt': '8ec9f28ec1ced4bf8b130172c6dac87b691eb5b90196fd3c85fc94c68cb605a3',
}


def panels():
    for filename, digest in PINS.items():
        if sha256((PARENT / filename).read_bytes()).hexdigest() != digest:
            raise ValueError(f'parent changed: {filename}')
    sys.path.insert(0, str(PARENT))
    try:
        from archive import check
        from panels import load
        from windows import trace
    finally:
        sys.path.pop(0)
    check()
    with redirect_stdout(io.StringIO()):
        groups, _ = load()
    values = {}
    for name, cases in groups.items():
        by_week = defaultdict(lambda: [0] * 13)
        for c in cases:
            before, after = trace(c)
            row = by_week[c.block]
            row[0] += 1
            running = 0
            for k, (left, right) in enumerate(zip(before, after, strict=True), 1):
                running += int(right) - int(left)
                row[k] += running
        values[name] = dict(by_week)
    check_week_rows(values)
    return values


def check_week_rows(values):
    expected = {}
    for line in (PARENT / 'curve.txt').read_text().splitlines():
        if 'units/files/days' in line:
            panel = line.split()[0]
        if re.fullmatch(r'\d{4}( -?\d+){4}', line):
            week, *vals = map(int, line.split())
            expected[panel, week] = vals
    found = {(s, w): [row[j] for j in (0, 3, 6, 12)]
             for s, a in values.items() for w, row in a.items()}
    if found != expected or len(found) != 135:
        raise ValueError('published weekly totals differ')
    sizes = {s: (len(a), sum(r[0] for r in a.values())) for s, a in values.items()}
    if sizes != {'entrance': (54, 1047), 'interior': (81, 386)}:
        raise ValueError('case counts differ')


def at(values, k):
    return [Cluster(str(w), r[k], k*r[0]) for w, r in sorted(values.items())]


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('panel', choices=('entrance', 'interior'))
    p.add_argument('seconds', type=int, choices=range(5, 61, 5))
    args = p.parse_args()
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['group', 'net', 'opportunities'])
    for row in at(panels()[args.panel], args.seconds // 5):
        writer.writerow([row.label, row.net, row.size])
