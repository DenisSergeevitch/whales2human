"""Rebuild the later roster and check recording reuse across the turn."""
from datetime import datetime, timezone
import json
from pathlib import Path
import runpy
import sys


def overlap(label, early, late):
    # Each tuple is (minute start, AMAR384 stamp, AMAR705 stamp).
    print(label, 'early / late / shared')
    for axis, key in enumerate(('start', '384', '705')):
        a, b = ({r[axis] for r in group} for group in (early, late))
        print(key, len(a), len(b), len(a & b))
    print('late intervals overlapping early intervals',
          sum(any(abs(t - u) < 60 for u, *_ in early) for t, *_ in late))


if __name__ == '__main__':
    folder = Path(__file__).parent
    inputs = Path(sys.argv[1])
    helper = runpy.run_path(str(folder / 'id_landroster.py'))
    driver = runpy.run_path(str(folder / 'id_bandnull_approach.py'))
    turn = int(datetime(2019, 11, 5, tzinfo=timezone.utc).timestamp())
    windows = [(t, a, b) for t, a, _, b, _ in driver['windows']()]
    overlap('covered', [w for w in windows if w[0] < turn],
            [w for w in windows if w[0] >= turn])
    rows, counts = helper['build'](driver, late=True)
    early = json.loads((inputs / 'roster.json').read_text())
    assert all(r['t'] < turn for r in early) and all(r['t'] >= turn for r in rows)
    overlap('linked', *[[(r['t'], r['a'], r['b']) for r in group]
                        for group in (early, rows)])
    helper['write_counts'](counts, folder / 'id-landturn.csv')
    (inputs / 'turn.json').write_text(json.dumps(rows, allow_nan=False))
