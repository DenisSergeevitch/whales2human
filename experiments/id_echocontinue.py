"""Post-result persistence of one frozen delay. All times in integer microseconds."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
import sys


def scaled(value, factor):
    result = Fraction(value) * factor
    assert result.denominator == 1
    return int(result)


path = Path(__file__).with_name('distil-echoes') / 'pacific_calls.csv'
assert sha256(path.read_bytes()).hexdigest() == '358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8'
calls = defaultdict(list)
with path.open() as f:
    for i, row in enumerate(csv.DictReader(f)):
        start = scaled(row['start'], 1000000)
        gaps = [scaled(x, 1000) for x in row['gaps'].split()]
        calls[row['deployment'], row['file']].append((start, i, list(accumulate([start] + gaps))))

counts = defaultdict(Counter)
for (deployment, _), group in calls.items():
    for (s, _, a), (t, _, b) in combinations(sorted(group), 2):
        if t - s < 500000:
            band = 'near'
        elif 1000000 <= t - s < 3000000:
            band = 'control'
        else:
            continue
        delays = [y - x for x, y in zip(a, b)]
        if len(delays) < 4:
            continue
        median = sorted(delays[:3])[1]
        run = next((i for i, x in enumerate(delays) if abs(x - median) > 750), len(delays))
        if run < 4:
            continue
        for scope in (deployment, 'all'):
            c = counts[band, scope]
            c['four'] += 1
            c['support'] += len(delays) >= 5
            c['five'] += run >= 5
            c['common'] += run == len(delays) >= 5
            c['equal'] += run == len(a) == len(b) >= 5

assert counts['near', 'all']['four'] == 15 and counts['control', 'all']['four'] == 1
columns = ['four', 'support', 'five', 'common', 'equal']
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['band', 'deployment', *columns])
for (band, scope), c in sorted(counts.items()):
    writer.writerow([band, scope, *(c[k] for k in columns)])
