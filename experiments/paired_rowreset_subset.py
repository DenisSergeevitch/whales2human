"""Reconstruct the planned comparisons from the JSONL audit."""
import json
from statistics import mean
import sys


def compare(stream):
    cases = []
    for line in stream:
        if line.startswith('{"kind":"case","run":"main"'):
            row = json.loads(line)
            cases.append((row['M'], row['Bc'], row['Fp']))
        elif line.startswith('{"kind":"summary"'):
            row = json.loads(line)
            if row['global_id'] != 2729:
                continue
            columns = [row[p+'case_gains'] for p in ('', 'pooled_', 'uniform_', 'false_boundary_', 'calls_')]
            if len(cases) != 68 or any(len(c) != len(cases) for c in columns):
                raise ValueError('Incomplete panel')
            print('rows n min_Bc max_Bc min_Fp max_Fp reset pooled uniform displaced starts (gain in mm)')
            for label, test in [('multiple', lambda n: n >= 2), ('fewer', lambda n: n < 2)]:
                indices = [i for i, (n, _, _) in enumerate(cases) if test(n)]
                ranges = [f'{fn(cases[i][j] for i in indices):.4f}' for j in (1, 2) for fn in (min, max)]
                print(label, len(indices), *ranges,
                      *(f'{1000*mean(c[i] for i in indices):.2f}' for c in columns))
            return
    raise ValueError('Missing ID 2729')


if __name__ == '__main__':
    compare(sys.stdin)
