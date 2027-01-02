"""Measure concentration of changes at matched marks without re-fitting."""
from collections import Counter, defaultdict
from hashlib import sha256
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GATES = ('baseline', 'calibrated')


def read(path, digest=None):
    if digest and sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def day_counts(rows):
    assert len({(r['filename'], r['start']) for r in rows}) == len(rows) == 2292
    days = defaultdict(Counter)
    for r in rows:
        day = days[r['site'], r['date']]
        y = r['truth']
        assert r['k'] == '2' and len(y) == 5 and set(y) <= set('016')
        day['blocks'] += 1
        day['unseeded'] += y.count('6')
        day['both'] += r['baseline'] == y == r['calibrated']
        day['gained'] += r['baseline'] != y == r['calibrated']
        day['lost'] += r['baseline'] == y != r['calibrated']
        day['neither'] += r['baseline'] != y != r['calibrated']
        for gate in GATES:
            own, oracle = r[gate], r[gate+'_oracle']
            assert len(own) == len(oracle) == 5 and set(own+oracle) <= set('016')
            assert own[0] == oracle[0] and (own == y) == (oracle == y)
            day[gate+'_exact'] += own == y
            for truth, a, b in zip(y, own, oracle):
                day[gate+'_issues'] += a != '6'
                day[gate+'_hits'] += truth == a != '6'
                day[gate+'_false'] += truth == '6' != a
                if truth == '6':
                    day[gate+'_added'] += a == '6' != b
                    day[gate+'_removed'] += b == '6' != a
                else:
                    day[gate+'_won'] += a != truth == b
                    day[gate+'_missed'] += a == truth != b
    return days


def aggregate(rows):
    published = read(HERE/'id-daygate-summary.csv',
                     '7c6024fe52701e8c90822976cb3c6a5bf13ab0bd2a1ec9f80532c6f7a2f99191')
    original = {(r['group'], r['subset']): r for r in published}
    inventory = read(HERE/'id-bandcopy-adeondays-inventory.csv',
                     '71297d5906f1af86cb84c261df96d4dabd4036456280e6963fc426fc68a8dea2')
    flags = {r['day'] for r in inventory if r['other'] == '1' or r['geometry'] == 'flag'}
    days = day_counts(rows)
    for group in ('BLE', 'SAV', 'original', 'repeat'):
        pool = {d: c for (s, d), c in days.items()
                if group == s or (group == 'original' and s != 'repeat')}
        for screen in ('all', 'retained'):
            sample = {d: c for d, c in pool.items() if screen == 'all' or d not in flags}
            subsets = {'all': sample}
            for d in sorted(sample):
                subsets[d] = {d: sample[d]}
                subsets['omit-'+d] = {x: c for x, c in sample.items() if x != d}
            for subset, selected in subsets.items():
                total = sum(selected.values(), Counter())
                if screen == 'all' and (group, subset) in original:
                    prior = original.pop((group, subset))
                    for key, value in prior.items():
                        if key not in ('group', 'subset'):
                            assert int(value) == total[key], (group, subset, key)
                if group in ('BLE', 'SAV'):
                    continue
                for gate in GATES:
                    k = gate+'_'
                    result = dict(panel=group, screen=screen, subset=subset, gate=gate,
                                  dates=len(selected), blocks=total['blocks'], unseeded=total['unseeded'])
                    for metric, gain, loss in [('hits', 'won', 'missed'), ('false', 'added', 'removed')]:
                        flips = {d: c[k+gain]+c[k+loss] for d, c in sample.items()}
                        result['own_'+metric] = total[k+metric]
                        result[gain], result[loss] = total[k+gain], total[k+loss]
                        result['oracle_'+metric] = total[k+metric]+total[k+gain]-total[k+loss]
                        result[metric+'_dates'] = sum(flips[d] > 0 for d in selected)
                        n = sum(flips.values())
                        result[metric+'_flip_share'] = f'{(total[k+gain]+total[k+loss])/n:.6f}' if n else ''
                    yield result
    assert not original


if __name__ == '__main__':
    out = list(aggregate(read(Path(sys.argv[1])/'daytruth-blocks.csv')))
    with (HERE/'id-daypair.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
