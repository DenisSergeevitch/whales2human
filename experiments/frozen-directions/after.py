"""Retrospective diagnostics. Never call this to choose forecasts."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cones import verified


def assignments(rows, folder):
    for path in verified(folder):
        part = [r for r in rows if r['recorder'] == path.stem]
        if not part:
            continue
        with duckdb.connect(config={'threads': 1}) as con:
            data = con.execute("""
                SELECT whale, echo FROM read_parquet(?, file_row_number=true)
                ORDER BY file_row_number
            """, [str(path)]).fetchnumpy()
        track = np.where(data['echo'], -1, data['whale'])
        for r in part:
            a = track[list(map(int, r['A_six'].split()))]
            b = track[list(map(int, r['B_six'].split()))]
            both = (a[0] >= 0 and b[0] >= 0 and a[0] != b[0] and
                    all(a == a[0]) and all(b == b[0]))
            r['past'] = bool(both)
            r['next'] = bool(both and r['next_row'] and float(r['gap_ms']) <= 1500
                             and track[int(r['next_row'])] == b[0])


def bucket(r):
    if not r['gap_ms'] or float(r['gap_ms']) > 1500:
        return 'missing'
    error = float(r['gap_ms']) - float(r['median_ms'])
    if abs(error) > 50:
        return 'late' if error > 0 else 'early'
    return 'inside clear' if int(r['clear']) else 'inside close'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('cases', type=Path)
    args = parser.parse_args()
    with args.cases.open() as f:
        rows = list(csv.DictReader(f))
    assignments(rows, args.folder)
    sizes = Counter(r['week'] for r in rows)
    for r in rows:
        diff = float(r['P']) - float(r['H'])
        r['linear'] = 2 * diff * (float(r['y']) - float(r['H']))
        r['square'] = diff**2
        r['gain'] = r['linear'] - r['square']
        r['weighted'] = r['gain'] / sizes[r['week']] / len(sizes)

    def mean(part, key):
        count = Counter(r['week'] for r in part)
        return sum(r[key] / count[r['week']] for r in part) / len(count)

    def show(label, part):
        weeks = len({r['week'] for r in part})
        print(f"{label:17s} {len(part):5d} {weeks:4d} {sum(r['weighted'] for r in part):12.6f}",
              f"{mean(part, 'gain'):11.6f} {np.mean([r['gain'] for r in part]):11.6f}" if part else '-')

    print('group                 n   wk contribution  equal-week   equal-row')
    show('all', rows)
    for key in ['inside clear', 'inside close', 'early', 'late', 'missing']:
        show(key, [r for r in rows if bucket(r) == key])
    show('two labels', [r for r in rows if r['past']])
    show('and same next B', [r for r in rows if r['next']])
    print(f"gain(s) = {mean(rows, 'linear'):.6f} s - {mean(rows, 'square'):.6f} s^2")
    print('weeks helped', sum(sum(r['gain'] for r in rows if r['week'] == w) > 0 for w in sizes))
    print('first improvement and first loss by deployment, file, T and decision time')
    for sign in (1, -1):
        r = min((r for r in rows if sign * r['gain'] > 0),
                key=lambda x: (x['recorder'], x['recording'], int(x['T']), int(x['t_us'])))
        print(*(r[k] for k in ('recorder', 'recording', 'T', 't_us', 'A_row', 'B_row',
                              'age_ms', 'median_ms', 'gap_ms', 'y', 'H', 'P', 'past', 'next')))


if __name__ == '__main__':
    main()
