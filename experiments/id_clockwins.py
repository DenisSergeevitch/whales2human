"""Count feasible intended starts from copied ordinals and actual list ranks."""
import csv
from itertools import combinations
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def classify(source, copied, ranks):
    """Enumerate both seven-subsets, testing timing before the rank bound."""
    gaps = np.diff(source)
    assert min(gaps) >= .1 and max(gaps) <= 2 and gaps.std() > .025
    assert min(np.diff(copied)) > 0 and min(np.diff(ranks)) > 0
    timed = capped = False
    for src in combinations(range(1, 8), 6):
        if src[-1] != 7:
            continue
        u = source[list(src)] - source[0]
        limit = 3*np.diff((0, *src))
        for dst in combinations(range(1, len(copied)), 6):
            err = copied[list(dst)] - copied[0] - u
            # Every lower bound must be below every upper bound.
            if (np.any(abs(err) > .002+.001*u) or
                    np.any(np.outer(err-.002, u) > np.outer(u, err+.002))):
                continue
            timed = True
            if np.all(np.diff(ranks[[0, *dst]]) <= limit):
                capped = True
    return 'pass' if capped else 'cap' if timed else 'time'


def score(api, old, pairs):
    rows = []
    for i, (x, y, _, _) in enumerate(pairs):
        plant = api.plant(old, x, y, 363990+i, minimum=3)
        if plant is not None:
            lag, _, _, starts, copies = plant
            source = np.stack([x[k:k+8] for k in starts])
            assert min(np.diff(source[:, 0]//60)) >= 2
            offsets = source[:, 0]-copies[:, 0]
            assert max(abs(offsets-lag)) <= 2 and np.ptp(offsets) <= 2
        for arm in ('original', 'joint'):
            row = dict(pair=i, arm=arm, planted=int(plant is not None))
            row.update({f'{kind}_{k}': 0 for k in (7, 8) for kind in ('time','cap','pass')})
            if plant is not None:
                trains = list(copies)
                if arm == 'joint':
                    drift = copies + .0005*(source-source[:, :1])
                    trains = [np.delete(t, 3) if j < 2 else t for j, t in enumerate(drift)]
                mixed = np.unique(np.concatenate([y, *trains]))
                for src, dst in zip(source, trains):
                    ranks = np.searchsorted(mixed, dst)
                    assert np.array_equal(mixed[ranks], dst)
                    result = classify(src, dst, ranks)
                    row[f'{result}_{len(dst)}'] += 1
            for key in ('pass','cap','time'):
                row[key+'_starts'] = row[key+'_7']+row[key+'_8']
            n = row['pass_starts']
            row.update(unsupported=int(plant is None),
                       timing_miss=int(plant is not None and n+row['cap_starts'] < 3),
                       cap_miss=int(n < 3 <= n+row['cap_starts']), supported=int(n >= 3))
            assert sum(row[k] for k in ['unsupported','timing_miss','cap_miss','supported']) == 1
            rows.append(row)
    return rows


def summary(arm, rows):
    sample = [r for r in rows if r['arm'] == arm]
    out = dict(arm=arm, attempts=len(sample))
    for k in sample[0]:
        if k not in ('pair','arm'):
            out[k] = sum(r[k] for r in sample)
    for k in ('timing_miss', 'cap_miss', 'supported'):
        leave = [out[k]-r[k] for r in sample]
        out[k+'_omit_min'], out[k+'_omit_max'] = min(leave), max(leave)
    return out


if __name__ == '__main__':
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'id_clocktransfer.py'
    old, api, pairs = runpy.run_path(str(driver))['load'](Path(sys.argv[1]))
    rows = score(api, old, pairs)
    aggregate = [summary(a, rows) for a in ('original', 'joint')]
    for suffix, data in [('summary', aggregate), ('pairs', rows)]:
        with (HERE/f'id-clockwins-{suffix}.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0], lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
