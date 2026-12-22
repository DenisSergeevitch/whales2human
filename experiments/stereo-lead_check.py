"""Independently score displayed windows with direct-form filtering and integer energy."""
import csv
import hashlib
from fractions import Fraction
import math
import statistics
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

root = Path(sys.argv[1])
links = Path('experiments/recipient/wham.csv')
if hashlib.sha256(links.read_bytes()).hexdigest() != '174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0':
    raise ValueError(links)
with links.open() as stream:
    entries = {int(c['clip']): c for c in csv.DictReader(stream)}
table = root / 'S19A/retag.csv'
if hashlib.sha256(table.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
    raise ValueError(table)
with table.open() as stream:
    rows = list(csv.DictReader(stream))
b, a = butter(4, [.05, .30], btype='bandpass')


def lag(channels):
    scores = {}
    for dt in range(-12, 13):
        pairs = [(channels[i, 0], channels[i+dt, 1]) for i in range(120) if 0 <= i+dt < 120]
        x, y = zip(*pairs)
        scores[dt] = sum(l*r for l, r in pairs)/math.sqrt(sum(l*l for l in x)*sum(r*r for r in y))
    return max(scores, key=scores.get)


def level(block):
    left, right = (sum(int(z)**2 for z in track) for track in block.T)
    return 10*(math.log10(left)-math.log10(right))


errors = []
seen = set()
for line in Path(sys.argv[2]).read_text().splitlines():
    if not line.split()[0].isdigit():
        continue
    f = line.split()
    g, clip, row = map(int, f[:3])
    c, r = entries[clip], rows[row-1]
    assert int(c['group']) == g and g not in seen and r['codaNUM2018'] == c['spectral_ids']
    seen.add(g)
    edge = Fraction(r['TsTo']) - Fraction(c['start_s'])
    dt = Fraction(r['ICI1'])
    starts = [round(x*120000) for x in (edge, edge+dt, edge+dt+Fraction(r['ICI2']))]
    assert starts == list(map(int, f[4:7]))
    rate, data = wavfile.read(root/'S07'/c['file'])
    assert rate == 120000 and data.dtype == np.int16
    filtered = lfilter(b, a, data[:starts[1]+120], axis=0)
    l1, l2 = [lag(filtered[i:i+120]) for i in starts[:2]]
    assert [l1, l2] == list(map(int, f[7:9]))
    x, y = [level(data[i:i+240]) for i in starts[1:]]
    step = .5 if min(l1, l2) > 0 else -.5 if max(l1, l2) < 0 else 0.
    assert max(abs(float(f[k])-v) for k, v in enumerate([x, y, step], 9)) < .00000051
    errors.append((abs(x-y), abs(x+step-y), abs(x-step-y)))
    if step:
        print('changed', clip, l1, l2, *errors[-1])
print('groups', len(seen), 'MAE', *map(statistics.mean, zip(*errors)))
