"""Reconstruct the planned comparisons from the JSONL audit."""
import json
from statistics import mean
import sys


def compare(stream):
    cases = []
    for line in stream:
        if line.startswith('{"kind":"case","run":"main"'):
            row = json.loads(line)
            cases.append((row['I'], row['E']))
        elif line.startswith('{"kind":"summary"'):
            row = json.loads(line)
            if row['global_id'] != 2729:
                continue
            columns = [row[p+'case_gains'] for p in ('', 'cluster_', 'uniform_', 'late_', 'calls_')]
            if len(cases) != 68 or any(len(c) != len(cases) for c in columns):
                raise ValueError('Incomplete panel')
            print('clicks n min_E max_E spacing cluster uniform late starts (gain in mm)')
            for label, test in [('five', lambda n: n == 5), ('three+', lambda n: n >= 3),
                                ('fewer', lambda n: n < 3)]:
                indices = [i for i, (n, _) in enumerate(cases) if test(n)]
                effective = [cases[i][1] for i in indices]
                print(label, len(indices), f'{min(effective):.4f}', f'{max(effective):.4f}',
                      *(f'{1000*mean(c[i] for i in indices):.2f}' for c in columns))
            return
    raise ValueError('Missing ID 2729')


if __name__ == '__main__':
    compare(sys.stdin)
