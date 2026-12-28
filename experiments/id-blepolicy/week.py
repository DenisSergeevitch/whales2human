"""Transfer the frozen policy in both directions across 5 November UTC."""
import csv
import hashlib
from collections import Counter
from pathlib import Path


def bits(row):
    def key(method):
        return row[method + '_old'], row[method + '_new']
    return (key('first') == key('ranked'), key('first') == key('L280'),
            row['L89_real'] == '1')


def offers(row):
    return [m for m in ('L280', 'first') if row[m + '_real'] == '1']


def transfer(rows, early):
    margin = Counter()
    groups = {name: Counter() for name in ('labelled', 'primary', 'short', 'unlabelled')}
    test = []
    for r in rows:
        if (r['utc'][:10] < '2019-11-05') != early:
            test.append(r)
        elif r['first'] and len(offers(r)) == 2:
            margin[bits(r)] += int(r['first']) - int(r['L280'])
    for r in test:
        options = offers(r)
        base = options[0] if options else None
        choice = 'first' if len(options) == 2 and margin[bits(r)] > 0 else base
        c = Counter(n=1, issued=int(bool(choice)), switches=int(choice != base))
        if r['first']:
            x = int(r[base]) if base else 0
            y = int(r[choice]) if choice else 0
            c.update(base=x, policy=y, gains=int(y > x), losses=int(y < x))
            groups['labelled'].update(c)
        groups[r['panel']].update(c)
    for name, c in groups.items():
        scores = ['NA'] * 4 if name == 'unlabelled' else [
            c[k] for k in ('base', 'policy', 'gains', 'losses')]
        print('early' if early else 'late', name, c['n'], c['issued'], c['switches'], *scores)


data = (Path(__file__).resolve().parents[1] / 'ble-joint-assignment/assignments.csv').read_bytes()
assert hashlib.sha256(data.replace(b'\r\n', b'\n')).hexdigest() == (
    '1fc4602af88a7693f57e28d38e09bcf80319723c4998c4085f1ef04d576630c1')
rows = list(csv.DictReader(data.decode().splitlines()))
print('train panel n issued switches fallback policy gains losses')
for early in (True, False):
    transfer(rows, early)
