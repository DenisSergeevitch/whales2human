"""Audit the measured endpoint on all other tags, with no cross-tag joins."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from statistics import median
import csv
import hashlib
from pathlib import Path
import sys

SHA = '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'


def run(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    rows = defaultdict(dict)
    counts = defaultdict(Counter)
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            tag = r['ind']
            if tag[:-1] in ('sw17_182', 'sw17_186') or r['label'] != 'RC':
                continue
            c = counts[tag]
            c['RC'] += 1
            start, dur = [round(D(r[k])*1000) for k in ('sfromtot', 'duration')]
            if dur <= 0:
                c['empty'] += 1
                continue
            if (start, dur) in rows[tag]:
                c['repeated'] += 1
                continue
            rows[tag][start, dur] = r
    results = {}
    for tag in sorted(rows):
        kept = []
        c = counts[tag]
        total = [0]*4
        for (start, duration), r in sorted(rows[tag].items()):
            if r['zpeak0'] in ('NA', ''):
                c['no level'] += 1
                continue
            level = min(D(r['zpeak0']), D('187.9'))
            n = D(r['ClickN']) if r['ClickN'] not in ('NA', '') else 0
            good = n > 5 and 1000*n <= 5*duration
            h = [(end, z) for s, end, z in kept if s >= start-1805000 and end <= start-10000]
            if len(h) < 6 or h[-1][0] < start-185000:
                c['history'] += 1
            else:
                index = 2*int(good)
                total[index] += level <= median(z for end, z in h[-5:])-3
                total[index+1] += 1
            if good and all(r[k] not in ('NA', '') for k in ('depth_first', 'pitch_first', 'rms1_25')):
                kept.append((start, start+duration, level))
        a, b, d, e = total
        assert c['RC'] == b+e+sum(v for k, v in c.items() if k != 'RC')
        results[tag] = total
        print(tag, f'fail {a}/{b} pass {d}/{e}', dict(c))
    for prefix in ('sw', 'sw16'):
        eligible = [r for t, r in results.items() if t.startswith(prefix) and min(r[1::2]) >= 5]
        print(prefix, 'higher', sum(a*e > d*b for a, b, d, e in eligible),
              'of', len(eligible), 'eligible totals', list(map(sum, zip(*eligible))))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
