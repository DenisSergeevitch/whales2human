"""Recount T-3376 using only the published slot ledger."""
import argparse
import csv
import itertools
from pathlib import Path
from statistics import mean

import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--draws', type=Path, help='Write the ordered site resamples to this CSV')
args = parser.parse_args()
here = Path(__file__).resolve().parent
rows = list(csv.DictReader((here / 'slots.csv').open()))
tests = [r for r in csv.DictReader((here / 'files.csv').open()) if r['role'] == 'test']
assert len(rows) == len(tests) == 24
for r, t in zip(rows, tests):
    assert all(r[k] == t[k] for k in ('date', 'panel', 'site'))
    for k in list(r)[6:]:
        assert len(r[k]) == 100 and set(r[k]) <= {'0', '1'}
        r[k] = np.array(list(r[k])) == '1'
    r['keep'] = ~(r['raw0'] | r['raw50'])


def counts(r, prefix='', all_slots=False):
    keep = np.ones(100, bool) if all_slots else r['keep']
    hits = [r[prefix + k] & keep for k in ('w0', 'w50', 's0', 's50')]
    w, v, s, t = hits
    return np.array([x.sum() for x in [keep, *hits, w ^ v, s ^ t]], int)


def contrast(c):
    return 100 * (c[-2] - c[-1]) / c[0]


sites = sorted({r['site'] for r in rows})
panels = {p: sorted({r['site'] for r in rows if r['panel'] == p}) for p in 'AB'}
print('sample     n w0 w50 s0 s50 weak_flips strong_flips difference_pp')
support = True
for group in rows + ['A', 'B', 'all']:
    subset = [group] if isinstance(group, dict) else [
        r for r in rows if group in (r['panel'], 'all')]
    c = sum(map(counts, subset))
    if isinstance(group, dict):
        print(group['date'], *c, f'{contrast(c):.3f}')
        support &= c[0] >= 80
    else:
        print('pooled', group, *c, f'{contrast(c):.3f}')
        support &= min(c[3:5]) >= .8 * c[0]
print('>=.98 files (raw, weak, strong)', *(
    sum(int(r[k]) for r in rows) for k in ['raw98', 'weak98', 'strong98']))
for name, prefix, all_slots in [('primary', '', False), ('height', 'above_', False),
                                ('inclusive', '', True)]:
    effects = {site: mean(contrast(counts(r, prefix, all_slots))
                          for r in rows if r['site'] == site) for site in sites}
    total = mean(effects.values())
    panel = [mean(effects[s] for s in panels[p]) for p in 'AB']
    leave = [mean(effects[s] for s in sites if s != omit) for omit in sites]
    print(name, 'in percentage points')
    print('sites', *sites, *(round(x, 4) for x in effects.values()))
    print('overall, A, B', *(round(x, 4) for x in [total, *panel]))
    print('omit in site order', *(round(x, 4) for x in leave))
    if name == 'primary':
        samples = list(itertools.product(sites, repeat=4))
        draws = [mean(effects[s] for s in sample) for sample in samples]
        if args.draws:
            with args.draws.open('w', newline='') as stream:
                writer = csv.writer(stream, lineterminator='\n')
                writer.writerow(['site1', 'site2', 'site3', 'site4', 'difference_pp'])
                for sample, value in zip(samples, draws):
                    writer.writerow([*sample, f'{value:.8f}'])
        print('site interval', np.quantile(draws, [.025, .975]).round(4))
        passes = min(total, *panel, *leave) >= 5
        fails = max(total, *panel) < 5
    if name == 'height':
        passes &= total > 0
print('verdict', 'supported' if support and passes else
      'retired' if support and fails else 'inconclusive')
