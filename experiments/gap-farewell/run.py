import hashlib
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from statistics import median
from decimal import Decimal
from pathlib import Path

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != 'b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625':
    raise ValueError('Expected S05 supplement 1')
records = defaultdict(list)
gaps, t = {}, {}
with zipfile.ZipFile(path) as book:
    strings = [''.join(x.itertext()) for x in ET.fromstring(book.read('xl/sharedStrings.xml'))]
    sheet = ET.fromstring(book.read('xl/worksheets/sheet1.xml'))
    for row in sheet.findall('.//{*}row'):
        i = int(row.get('r'))
        if i < 3:
            continue
        cells = {}
        for cell in row.findall('{*}c'):
            value = cell.findtext('{*}v')
            if value is not None:
                cells[cell.get('r').rstrip('0123456789')] = strings[int(value)] if cell.get('t') == 's' else value
        records[cells['A']].append(i)
        t[i] = Decimal(cells['D'])
        columns = 'E F G H I J K L M N O P Q R S T U V W X Y Z AA AB AC AD AE AF AG AH AI AJ AK AL AM AN AO AP AQ'.split()
        gaps[i] = [x for col in columns if (x := Decimal(cells.get(col, '0'))) > 0]


def split(seq):
    runs = []
    for i in sorted(seq, key=t.get):
        if not runs or t[i]-t[runs[-1][-1]] > 60:
            runs.append([])
        runs[-1].append(i)
    return runs


def compare(seq, verbose=False):
    delays = [t[j]-t[i] for i, j in zip(seq[-7:], seq[-6:])]
    a, b = delays[:3], delays[3:]
    if verbose:
        print('end', rec, seq[-1], len(seq), *map(float, delays))
    return tuple((f(b) > f(a)) + 0.5*(f(b) == f(a)) for f in (sum, lambda x: x[-1], median))


def show(label, scores):
    print(label, len(scores), *map(sum, zip(*scores)))


pairs = []
for rec, seq in records.items():
    runs = split(seq)
    print('record', rec, len(seq), 'internal ends', len(runs)-1)
    for group, following in zip(runs, runs[1:]):
        if len(group) < 7:
            print('short', rec, group[-1], len(group))
            continue
        scores = compare(group, True)
        print('votes', scores, 'next start gap', float(t[following[0]]-t[group[-1]]))
        pairs.append((rec, group, scores))

for omit in [None]+sorted({rec for rec, _, _ in pairs}):
    show('omit '+str(omit), [v for rec, _, v in pairs if rec != omit])
long = [g for _, g, _ in pairs if len(g) >= 8]
show('same set', [compare(g) for g in long])
show('earlier', [compare(g[:-1]) for g in long])
show('missing', [compare(g[:-2]+g[-1:]) for g in long])

nine = [g[-9:] for g in long if len(g) >= 9]
for drop in ((), (1,), (4,), (1, 5)):
    show('drop '+str(drop), [compare([i for k, i in enumerate(g) if 8-k not in drop]) for g in nine])
print('illustrative fair tail', (11+1)/2**11)
