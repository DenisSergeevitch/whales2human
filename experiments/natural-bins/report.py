"""Summary of the natural click test. No audio needed."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader((HERE / 'ledger.csv').open()))
files = list(csv.DictReader((HERE / 'files.csv').open()))
assert len(rows) == len(files) == 34
for r, f in zip(rows, files):
    assert all(r[k] == f[k] for k in ('utc', 'drift', 'marks'))
    r['date'] = r['utc'][:10]
    r['survey'] = r['drift'].split('_')[0]
    if '1' in r['keep']:
        for k in list(r)[list(r).index('keep'):]:
            if k not in ('date', 'survey') and not k.startswith('budget') and not k.endswith('_count'):
                assert len(r[k]) == int(r['marks']) and set(r[k]) <= {'0', '1'}
                assert all(a <= b for a, b in zip(r[k], r['keep']))


def groups(data, key):
    by = defaultdict(list)
    for r in data:
        by[r[key]].append(r)
    return dict(sorted(by.items()))


def n(data, k):
    return sum(r[k].count('1') for r in data)


def total(data, k):
    return sum(int(r[k]) for r in data)


def changed(data, a, b):
    return sum(x == '1' and y == '0' for r in data for x, y in zip(r[a], r[b]))


def daily(data, radius='4'):
    return [100*(n(g, 'both'+radius) - n(g, 'base'+radius))/n(g, 'keep')
            for g in groups(data, 'date').values()]


def overall(data, radius='4'):
    return mean(mean(daily(g, radius)) for g in groups(data, 'survey').values())


ok = [r for r in rows if '1' in r['keep']]
passed = [r for r in rows if r['clock'] == '1']
for label, data in [('short', [r for r in rows if r['coverage'] == '0']),
                    ('failed_clock', [r for r in rows if r['clock'] == '0']),
                    ('passed_clock', passed)]:
    print(label, 'files', len(data), 'marks', total(data, 'marks'))
print('close excluded', total(passed, 'marks')-n(passed, 'keep'))
print('group files kept raw0 rawShift rawCombined decoy0 decoyShift decoyCombined B hits0 hitsShift hitsCombined')
surveys = groups(ok, 'survey')
for key, g in [*groups(ok, 'date').items(), *surveys.items(), ('all', ok)]:
    print(key, len(g), n(g, 'keep'), *(n(g, m+s) for s in ['_raw', '_decoy']
          for m in ('base', 'shift', 'both')), total(g, 'budget4'),
          *(n(g, m+'4') for m in ('base', 'shift', 'both')))
for m in ('base', 'shift', 'both'):
    print('14 dB', m, 'peaks', total(ok, m+'_count'),
          'unmatched', total(ok, m+'_count')-n(ok, m+'_raw'))
print('original only, shifted only, union at 14 dB',
      changed(ok, 'base_raw', 'shift_raw'), changed(ok, 'shift_raw', 'base_raw'),
      n(ok, 'base_raw')+changed(ok, 'shift_raw', 'base_raw'))
for radius in ('4', '2'):
    print('matched', radius, 'ms budget', total(ok, 'budget'+radius),
          'base shift both', *(n(ok, m+radius) for m in ('base', 'shift', 'both')),
          'gained lost', changed(ok, 'both'+radius, 'base'+radius),
          changed(ok, 'base'+radius, 'both'+radius))
if len(surveys) < 2:
    print('inconclusive')
    raise SystemExit
support = n(ok, 'keep') >= 100
rng = np.random.default_rng(3376)
draws = []
effects = []
for survey, g in surveys.items():
    x = np.array(daily(g))
    effects.append(mean(x))
    gain = 100*(n(g, 'base_raw')-n(g, 'base_decoy'))/n(g, 'keep')
    print(survey, 'dates', len(x), 'over decoy pp', round(gain, 4),
          'effect pp', round(mean(x), 4))
    support &= len(x) >= 3 and gain >= 10
    draws.append(x[rng.integers(len(x), size=(50000, len(x)))].mean(axis=1))
print('overall pp', round(overall(ok), 4), '95% date interval',
      np.quantile(np.mean(draws, axis=0), [.025, .975]).round(4),
      '2 ms', round(overall(ok, '2'), 4))
for key in ('date', 'drift'):
    leave = {k: overall([r for r in ok if r[key] != k]) for k in groups(ok, key)}
    if key == 'drift':
        print('omit', {k: round(v, 4) for k, v in leave.items()})
    else:
        lowest = min(leave.values())
        print('delete date pp', round(lowest, 4), round(max(leave.values()), 4))
decision = 'inconclusive'
if support:
    if max(effects) < 2:
        decision = 'retire'
    elif overall(ok) >= 2 and min(*effects, lowest, overall(ok, '2')) > 0:
        decision = 'support'
print('verdict', decision)
