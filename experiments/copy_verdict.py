"""Compare completed verdicts on consecutive ABA triples. Standard library."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from statistics import mean

HASH = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Use the S19A CSV in SOURCES.md')
    with path.open(newline='', encoding='utf-8') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            date = row['Date'].replace('מרץ', '03').replace('מאי', '05')
            row['day'] = datetime.strptime(date, '%d-%m-%Y').date().isoformat()
            row['i'] = i
            n = row['n'] = int(row['nClicks'])
            row['t'] = round(1e7*float(row['TsTo']))
            g = [round(1e7*float(row.get(f'ICI{k}') or 0)) for k in range(1, n)]
            row['end'] = row['t']+sum(g)
            row['G'] = row['guy_coda_type']
            row['D'] = row['decision_tree_coda_type']
            row['valid'] = bool(n >= 4 and min(g) > 0 and row['G'] and row['D'])
            # Follow-up prompted by a recount that included padded fields.
            row['extra'] = [k for k in range(n, 41) if float(row[f'ICI{k}'] or 0) > 0]
            if row['extra']:
                print('extra', i, n, row['extra'], row['G'], row['D'],
                      'duration residual ticks', round(1e7*float(row['Duration']))-sum(g))
            yield row


def verdict(seq, key):
    a, b, x = [r[key] for r in seq]
    if a == b:
        return 'tie'
    return 'own' if a == x else 'other' if b == x else 'neither'


def collect(rows, details):
    labels, parts = defaultdict(list), defaultdict(list)
    tags = defaultdict(set)
    for r in sorted(rows, key=lambda r: (r['t'], r['i'])):
        key = r['day'], r['Tag']
        tags[key[0]].add(key[1])
        if r['valid']:
            labels[key+(r['n'],)].append(r)
        parts[key+(r['REC'],)].append(r)
    for block in labels.values():
        for j, r in enumerate(block):
            other = block[(j+len(block)//2) % len(block)]
            r['R'], r['S'] = other['D'], other['G']
    tests, counts = [], Counter()
    for (day, tag, rec), block in sorted(parts.items()):
        times = Counter(r['t'] for r in block)
        for s in zip(block, block[1:], block[2:]):
            a, b, x = s
            if any(times[r['t']] != 1 for r in s):
                counts['tie'] += 1
            elif a['Whale'] != x['Whale'] or a['Whale'] == b['Whale']:
                counts['role'] += 1
            elif max(b['t']-a['t'], x['t']-b['t']) > 10**8:
                counts['gap'] += 1
            elif not all(r['valid'] for r in s) or len({r['n'] for r in s}) > 1:
                counts['train'] += 1
            elif a['end'] > b['t'] or b['end'] > x['t']:
                counts['overlap'] += 1
            else:
                counts['keep'] += 1
                v = {k: verdict(s, k) for k in 'GDRS'}
                tests.append((day, tag == min(tags[day]), v))
                if details:
                    print('case', day, tag, *(r['i'] for r in s), a['n'], *v.values())
    print('rows, valid, parts, triples, flow', len(rows), sum(r['valid'] for r in rows),
          len(parts), sum(counts.values()), dict(counts))
    return tests


def check(tests, first, key):
    rates = defaultdict(list)
    ref = 'D' if key == 'G' else 'G'
    changes = Counter()
    mirror, always = defaultdict(list), defaultdict(list)
    for day, chosen, v in tests:
        if (first and not chosen) or v[key] == 'tie':
            continue
        changes[v[key], v[ref]] += 1
        mirror[day].append(int(v[key] == v['R' if key == 'G' else 'S']))
        always[day].append(int(v[key] == 'own'))
        rates[day].append((int(v[key] == v[ref]), int(v['G'] == v['R'])))
    base = [mean(x for x, _ in day) for day in rates.values()]
    null = [mean(y for _, y in day) for day in rates.values()]
    print('first', first, 'reference', key, 'matrix', dict(sorted(changes.items())))
    for d, z in rates.items():
        print('date', d, 'n, agree, rotated', len(z), sum(a for a,b in z), sum(b for a,b in z))
    if rates:
        print('checks matching rotated partner, always own',
              *(round(mean(mean(x) for x in z.values()), 6) for z in (mirror, always)))
    for j in [-1]+list(range(len(base))):
        if len(base) > (j >= 0):
            print('omit', list(rates)[j] if j >= 0 else 'none', 'retained, rotated, gap',
                  *(f'{mean(x for i,x in enumerate(w) if i!=j):.6f}'
                    for w in (base, null, [a-b for a,b in zip(base,null)])))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv', type=Path)
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    rows = list(read(args.csv))
    tests = collect(rows, args.details)
    for first in (False, True):
        for k in 'GD':
            check(tests, first, k)
    print('sensitivity excluding positive padding without closing gaps')
    for row in rows:
        if row['extra']:
            row['valid'] = False
    filtered = collect(rows, False)
    for k in 'GD':
        check(filtered, False, k)
