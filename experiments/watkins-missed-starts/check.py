"""Audit the already placed coda starts. Python 3.10+, standard library."""
import csv
from hashlib import sha256
from pathlib import Path
import sys
from decimal import Decimal as D

def rows(filename, expected):
    path = Path(sys.argv[1]) / filename
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(filename + ' differs from the reviewed table')
    with path.open(newline='') as f:
        return list(csv.DictReader(f))

starts = rows('located.csv', 'bfea70415d036448cab3c0adf52f37cdda11e0cdd494a605a73a4f22eaa60422')
clocks = rows('clocks.csv', 'f9db5382682981a3c4bc423f63038e4ba9df1fd698da9e71cd72d38a84f4064e')
sample = [r for r in starts if r['table']=='81019_23']
assert len(sample) == len({r['coda'] for r in sample})
assert all(0 <= int(r['start_kept']) <= int(r['held']) <= 1 for r in sample)

def count(part):
    kept = sum(int(r['start_kept']) for r in part)
    grouped = sum(int(r['held']) for r in part)
    return len(part), kept, len(part)-grouped, grouped-kept

n, kept, _, _ = count(sample)
print('Rows, kept, lost at grouping, lost after grouping')
print('all', count(sample), 'last start', max(D(r['start_s']) for r in sample))
for lo, hi in [(330,510), (310,530), (350,490), (328,528)]:
    def inside(r):
        return lo <= D(r['start_s']) < hi
    a = count([r for r in sample if inside(r)])
    b = count([r for r in sample if not inside(r)])
    recovered = a[0]-a[1]
    print(lo, hi, 'in', a, 'out', b, 'misses in', recovered, '/', n-kept,
          'ceiling', kept+recovered, '/', n, 'half?', 2*recovered >= n-kept)

blocks = sorted({int(D(r['start_s'])//50) for r in sample})
omitted = []
for start in blocks:
    group = [r for r in sample if D(r['start_s'])//50 == start]
    size, hits, _, _ = count(group)
    print('block', start*50, count(group))
    omitted.append((kept-hits)/(n-size))
print('omit one occupied block', len(blocks), round(min(omitted),4), round(max(omitted),4))

for channels in ('1-2','1-3','2-3'):
    off = {int(r['start_s']):D(r['offset_ms']) for r in clocks
           if r['tape']=='81019' and r['channels']==channels}
    for a,b in [(308,328),(508,528)]:
        print(channels,a,b,'ms',off[a],off[b],'change',off[b]-off[a])
