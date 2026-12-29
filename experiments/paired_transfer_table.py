"""Write one compact table per batch from the paired cross-date agreement replay."""
import csv
import json
from pathlib import Path
import sys


def compact(r):
    row = {k: r[k] for k in ('global_id', 'batch', 'cycle', 'feature', 'mode',
                             'measure', 'window', 'verdict', 'relative', 'rotation',
                             'batch_rotation', 'gain', 'earlier', 'equal_call', 'margin', 'single_dates',
                             'clear_n', 'clear_gain', 'interrupted_gain',
                             'negative_n', 'zero_n', 'positive_n',
                             'negative_gain', 'zero_gain', 'positive_gain')}
    for name in ('mae', 'dates', 'reruns', 'zeros'):
        row.update({f'{name}_{k}': v for k, v in r[name].items()})
    row.update(zip(('wins', 'ties', 'losses'), r['wtl'], strict=True))
    return {k: format(v, '.5g') if isinstance(v, float) else v for k, v in row.items()}


def export(stream, folder):
    folder.mkdir(parents=True, exist_ok=True)
    summaries = (r for r in map(json.loads, stream) if r['kind'] == 'summary')
    for batch in range(1, 11):
        with (folder / f'batch-{batch:02}.csv').open('w', newline='') as out:
            for local in range(1, 2001):
                r = next(summaries, None)
                if r is None or (r['batch'], r['cycle'], r['global_id']) != (
                        batch, local, 2000*(batch-1)+local):
                    raise ValueError(f'Expected batch {batch}, cycle {local}')
                row = compact(r)
                if local == 1:
                    writer = csv.DictWriter(out, fieldnames=row, lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
    if next(summaries, None) is not None:
        raise ValueError('Unexpected extra summary')


if __name__ == '__main__':
    export(sys.stdin, Path(sys.argv[1]))
