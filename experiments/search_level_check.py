"""Recount independently using GMTtime, decimal fields and the case ledger."""
import csv
from collections import defaultdict
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
import sys


def number(r, k):
    return D(r[k]) if r[k] not in ('NA', '') else None


def load(path):
    tags = defaultdict(dict)
    for r in csv.DictReader(path.open(newline='')):
        tag = r['ind'].split('_')[-1]
        if r['label'] != 'RC' or tag not in ('182a', '182b', '186a', '186b'):
            continue
        elapsed = D(r['sfromtot']).quantize(D('.001'))
        dur = D(r['duration']).quantize(D('.001'))
        if dur <= 0:
            continue
        dt = datetime.fromisoformat(r['GMTtime'])
        zero = datetime(2017, 7, 1 if tag.startswith('182') else 5)
        t = D(int((dt-zero).total_seconds())) + elapsed % 1
        z = number(r, 'zpeak0')
        r['start'], r['stop'] = t, t+dur
        r['level'] = None if z is None else min(z, D('187.9'))
        n = number(r, 'ClickN')
        r['class'] = 'few' if not n or n <= 5 else 'fast' if n > 5*dur else 'pass'
        r['paper'] = bool(n and 5 <= n <= 5*dur)
        tags[tag].setdefault(t, r)
    return {k: [v[t] for t in sorted(v)] for k, v in tags.items()}


def cut(rows):
    return sorted(r['level'] for r in rows)[2]-3


def scored(animals, b):
    a = b[:3]+('b' if b[-1] == 'a' else 'a')
    lo, hi = (62236, 108052) if b[:3] == '182' else (83333, 128792)

    def back(tag, start):
        h = []
        for r in reversed(animals[tag]):
            if r['start'] < lo or start-r['start'] > 1805:
                break
            if (r['stop'] <= start-10 and r['class'] == 'pass' and
                    all(number(r, k) is not None
                        for k in ('zpeak0', 'depth_first', 'pitch_first', 'rms1_25'))):
                h.append(r)
                if len(h) == 6:
                    break
        return h if len(h) == 6 and start-h[0]['stop'] <= 185 else None

    for r in animals[b]:
        t = r['start']
        if r['level'] is None or t < lo+5 or t >= hi:
            continue
        x, y = back(a, t), back(b, t)
        if not x or not y:
            continue
        cue = x[0]['level'] <= cut(x[1:])
        limit = cut(y[:5])
        hits = [int(row['level'] <= limit) for row in y]
        distances = []
        for i, row in enumerate(y):
            d = abs((row['ExposureType'] == 'BP')-(y[0]['ExposureType'] == 'BP'))
            for k, scale in [('depth_first', 1), ('pitch_first', 200), ('rms1_25', 20)]:
                d += abs(D(row[k])-D(y[0][k]))*scale/100
            distances.append((d, i))
        local = sum(hits[j] for d, j in sorted(distances)[:3])
        own = D(1+sum(hits))/8
        p = (own + D(1+local)/5)/2
        fields = [b, r[''], x[0][''], str((t-5-lo)//1800), str(own), f'{p:.4f}',
                  str(int(cue)), str(int(r['level'] <= limit)), str(int(r['class']=='pass')),
                  str(int(y[0]['level'] > cut(y[1:]))),
                  str(int(x[0]['ExposureType'] == y[0]['ExposureType'] == 'BP'))]
        yield fields, r


def describe(label, rows):
    cues = [c for c in rows if c[6] == '1']
    n = len(rows)
    def loss(plus):
        return sum((D(c[7])-D(c[5])-plus*D(c[6]))**2 for c in rows)/n
    print(label, 'soft/total', sum(int(c[7]) for c in rows), n,
          'soft/cued', sum(int(c[7]) for c in cues), len(cues),
          *(f'{loss(k):.6f}' for k in (0, D('.1'))) if n else ())


if __name__ == '__main__':
    animals = load(Path(sys.argv[1]))
    ledger = [s.split()[1:] for s in Path(sys.argv[2]).read_text().splitlines()
              if s.startswith('case ')]
    expected = []
    for day in ('182', '186'):
        results = [z for s in 'ab' for z in scored(animals, day+s)]
        expected.extend(c for c, r in results)
        describe(day, [c for c, r in results])
        for quality in ('pass', 'few', 'fast'):
            describe('  '+quality, [c for c, r in results if r['class'] == quality])
        describe('  target count ≥5, rate ≤5', [c for c, r in results if r['paper']])
        for kind in (0, 1):
            c, r = next((c, r) for c, r in results if c[6:8] == ['1', str(kind)])
            print('  example', c[1:3], 'A cue B soft', kind, 'B count', r['ClickN'],
                  'dB', r['zpeak0'], 'Context', c[5])
    assert len(ledger) == len(expected)
    for x, y in zip(ledger, expected):
        assert x[:4] == y[:4] and D(x[4]) == D(y[4]) and x[5:] == y[5:], (x, y)
    print('matched', len(expected))
