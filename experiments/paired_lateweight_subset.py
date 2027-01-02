"""Reproduce the five-click table in T-3611 from the JSONL replay."""
import json
from statistics import mean
import sys


def compare(stream):
    positions = []
    for line in stream:
        if line.startswith('{"kind":"case","run":"main"'):
            case = json.loads(line)
            positions.append(case['L'] if case['I'] == 5 else None)
        elif line.startswith('{"kind":"summary"'):
            row = json.loads(line)
            if row['global_id'] != 2729:
                continue
            columns = [row[prefix+'case_gains'] for prefix in ('', 'mirror_', 'uniform_', 'calls_')]
            if len(positions) != 68 or any(len(col) != len(positions) for col in columns):
                raise ValueError('Incomplete main panel')
            early = [i for i, x in enumerate(positions) if x is not None and x <= 5]
            late = [i for i, x in enumerate(positions) if x is not None and x > 5]
            print('placement n late mirror uniform starts (extra error in mm)')
            for label, indices in [('early', early), ('late', late), ('all', early+late)]:
                print(label, len(indices), *(f'{-1000*mean(c[i] for i in indices):.2f}' for c in columns))
            return
    raise ValueError('Missing forecast 2729')


if __name__ == '__main__':
    compare(sys.stdin)
