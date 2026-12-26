"""Post-score check requested in the review of #2881. No relocation."""
import csv
import gzip
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys


def records(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    op = gzip.open if path.suffix == '.gz' else open
    with op(path, 'rt', newline='') as f:
        return list(csv.DictReader(f))


def clicks(pair, digest):
    path = Path(sys.argv[2]) / ('84015_' + pair + '.csv.gz')
    return sorted((D(r['t_s']), D(r['delay_ms']), int(r['source']), D(r['level_db']))
                  for r in records(path, digest))


def placement(rows, pair):
    r, = [r for r in rows if r['table']=='84015_'+pair and r['coda']=='19840134']
    return r


def show(name, points):
    delays = [p[1] for p in points]
    levels = [p[3] for p in points]
    print(name, 'n', len(points), 'source codes', len({p[2] for p in points}),
          'delay range ms', min(delays), max(delays), 'dB', min(levels), max(levels))


def offsets(points):
    return [(p[0]-points[0][0])*1000 for p in points]


data = Path(sys.argv[1])
old = records(data/'located.csv','bfea70415d036448cab3c0adf52f37cdda11e0cdd494a605a73a4f22eaa60422')
new = records(data/'located-corrected.csv','bbba4c0ef4ac7f67e395e5c09b3d4405cf150692ea4f3836ab583bc2973134ce')
a = clicks('12','8507a6cb8e693d750dc68c9c3757e5911670f8594aa4a9e74a628c7655de062c')
b = clicks('34','4a96188940558a6d8b4f08560995c21b6ba760c2f63577c3d9b58138b9bc9052')
x,y = placement(old,'12'), placement(old,'34')
assert x['anchor']=='False' and y['anchor']=='True'
seconds = Counter(int(p[0]) for p in a)
bins = [seconds[i] for i in range(1+max(seconds))]
print('1-2 first second to last including empty',len(bins),
      'median',median(bins),'max',max(bins),'max bins',bins.count(max(bins)),
      'at 597',bins[597],'median occupied only',median(seconds.values()))

# Independent reconstruction from the pair summaries, not the workbook.
# On 3-4 take the earliest mark in each 10 ms neighbourhood of the
# printed delay track, then use the two placement tolerances on 1-2.
start, = [p for p in b if round(p[0],4)==D(y['start_s'])]
ref = []
for p in b:
    if (0 <= p[0]-start[0] < 1 and abs(p[1]-D(y['delay_ms']))<=D('.4')
            and (not ref or p[0]-ref[-1][0]>D('.010'))):
        ref.append(p)
assert len(ref)==5 and ref[0]==start
base, = [p for p in a if round(p[0],4)==D(x['start_s'])]
early = []
for dt in offsets(ref):
    p, = [p for p in a if abs((p[0]-base[0])*1000-dt)<=D('1.5')]
    early.append(p)
for train, row in ((ref,y),(early,x)):
    assert round(median(p[1] for p in train),2)==D(row['delay_ms'])
late = [p for p in a if p[2]==81 and abs(p[0]-start[0])<1 and p[0]>=start[0]-D('.020')]
assert len(late)==5
for name, points in [('1-2 early',early),('3-4 anchor',ref),('1-2 later',late)]:
    show(name,points)
print('early 1-2 delays ms',*(p[1] for p in early))
print('3-4 minus later 1-2 ms',*((q[0]-p[0])*1000 for p,q in zip(late,ref)))
print('later minus 3-4 cumulative offsets ms',*(x-y for x,y in zip(offsets(late),offsets(ref))))
# A half-ms anchor error cannot explain the two large deviations.
diffs = [abs(u-v) for u,v in zip(offsets(late)[1:],offsets(ref)[1:])]
print('max error vs catalogue bounded in ms',max(diffs)-D('.5'),max(diffs)+D('.5'))
print('necessarily miss 1 ms',sum(d>D('1.5') for d in diffs),
      'necessarily fit 1 ms',sum(d<=D('.5') for d in diffs),'plus the start')
for name,rows in [('original',old),('corrected',new)]:
    left = {r['coda']:int(r['start_kept']) for r in rows if r['table']=='84015_12'}
    right = {r['coda']:int(r['start_kept']) for r in rows if r['table']=='84015_34'}
    print(name,'1-2 kept/total',sum(left.values()),len(left),
          'shared',len(left.keys() & right.keys()),'19840134 on 1-2,3-4',
          '19840134' in left,'19840134' in right)
