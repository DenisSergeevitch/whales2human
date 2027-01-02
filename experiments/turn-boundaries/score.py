"""Paired forward and backward changes at #5595's long calls. Standard library."""
import csv
import pickletools
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parents[2]
BLOCKS = '106 114 119 061 078 085 090+091 097+100 115 133+134'.split()
BLOCK = {d: k for k in BLOCKS for d in k.split('+')}
PINS = {
    'dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'rhythms.p': 'cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b',
    'S19A.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'tools/coda-pairs.csv': '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'tools/shared-clicks.csv': '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2',
    'experiments/s19a-rows/rows.csv': 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494',
}


def inputs(folder):
    data = {}
    for name, digest in PINS.items():
        path = (ROOT if '/' in name else Path(folder)) / name
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError('wrong digest: ' + name)
        if name.endswith('.csv'):
            data[name] = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
        else:
            # Extract only literal bytes from the pinned archive without executing it.
            data[name] = [n for op, n, _ in pickletools.genops(raw) if op.name == 'BININT1']
    return data


def marks(data):
    rows = data['dialogues.csv']
    bad = {52, 129, 3514, 110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219}
    for name in ('tools/coda-pairs.csv', 'tools/shared-clicks.csv'):
        for row in data[name]:
            if row['table'] != 'dialogues':
                continue
            lines = {int(row['line']), int(row['other_line'])}
            if 'click_twice' not in row or all(rows[i-2]['Whale'] == '1' for i in lines):
                bad.update(lines)
            if 'click_twice' in row:
                bad.add(int(row['click_twice'] or max(lines)))
    repairs = {int(v['line']) for v in data['experiments/s19a-rows/rows.csv']}
    tags, records = defaultdict(list), defaultdict(list)
    for line, r in enumerate(data['S19A.csv'], 2):
        tags[r['Tag']].append((line, Q(r['TsTo']), r['Whale'], r['Bout']))
    radius = Q('.06')
    for seq in tags.values():
        seq.sort(key=lambda v: v[1])
    for line, (r, flag) in enumerate(zip(rows, data['rhythms.p'], strict=True), 2):
        t = Q(r['TsTo'])
        r.update(line=line, flag=flag, start=t, end=t + Q(r['Duration']))
        tag = r['REC'][:6]
        if tag == 'sw106a' and r['end'] > 30625:
            bad.add(line)
        clock = t - (Q('7446.3355') if tag == 'sw133a' else 0)
        seq = tags[tag]
        lo = bisect_right(seq, clock-radius, key=lambda v: v[1])
        hi = bisect_left(seq, clock+radius, key=lambda v: v[1])
        near = [(w != r['Whale'], abs(u-clock), j, b) for j, u, w, b in seq[lo:hi]]
        if near:
            _, _, j, r['bout'] = min(near)
            if j in repairs:
                bad.add(line)
        else:
            bad.add(line)
        records[r['REC']].append(r)
    missing = [r for r in rows if 'bout' not in r]
    for r in missing:
        donors = [q for q in records[r['REC']] if 'bout' in q]
        closest = min(donors, key=lambda q: (abs(q['start']-r['start']), q['line']), default=None)
        r['bout'] = closest['bout'] if closest else 'only'
    print('rows, flags, no direct link:', len(rows), len(data['rhythms.p']), len(missing))
    triples = []
    for seq in records.values():
        seq.sort(key=lambda r: (r['start'], r['line']))
        triples.extend((seq[i-1] if i else None, x, seq[i+1]) for i, x in enumerate(seq[:-1]))
    return triples, bad


def front(x):
    gaps = [Q(x['ICI'+str(j)]) for j in range(1, int(x['nClicks']))]
    return sum(gaps[:2]) / sum(gaps)


def groups(triples):
    two = [s for s in triples if s[1]['flag'] == 2]
    threshold = quantiles([Q(x['Duration']) for _, x, _ in two], n=4, method='inclusive')[-1]
    long = [s for s in two if Q(s[1]['Duration']) >= threshold]
    limit = median([front(x) for _, x, _ in long])
    print('successors, rhythm 2, long, cuts:', len(triples), len(two), len(long),
          f'{float(threshold):.8f}', f'{float(limit):.10f}')
    total = defaultdict(Counter)
    for _, x, n in long:
        x['high'] = front(x) >= limit
        h = total[x['high']]
        h['calls'] += 1
        h['next different'] += x['Whale'] != n['Whale']
        h['next by end'] += n['start'] <= x['end']
        h['next different by end'] += n['start'] <= x['end'] and x['Whale'] != n['Whale']
    for k in (True, False):
        print('high' if k else 'low', dict(total[k]))
    if [(total[k]['next different'], total[k]['calls']) for k in (True,False)] != [(161,282),(108,281)]:
        raise ArithmeticError('parent benchmark mismatch')
    return long


def panels(long, bad):
    result = defaultdict(list)
    removed = Counter()
    for p, x, n in long:
        if p is None:
            removed['no previous'] += 1
            continue
        if not p['bout'] == x['bout'] == n['bout']:
            removed['bout boundary'] += 1
            continue
        if not p['start'] < x['start'] < n['start']:
            removed['start tie'] += 1
            continue
        result['available'].append((p,x,n))
        left, right = p['end'] >= x['start'], x['end'] >= n['start']
        if left or right:
            removed['overlap both' if left and right else 'overlap previous' if left else 'overlap next'] += 1
            continue
        result['primary'].append((p,x,n))
        if any(c['line'] in bad for c in (p,x,n)):
            removed['suspect triple'] += 1
            continue
        result['guard'].append((p,x,n))
    print('removed, in stages:', dict(sorted(removed.items())))
    return result


def contrast(items):
    high = [(p,f) for h,p,f in items if h]
    low = [(p,f) for h,p,f in items if not h]
    a, b = len(high), len(low)
    if not a or not b:
        return (0, 0, 0)
    weight = Q(a*b,a+b)
    def gap(j):
        return Q(sum(row[j] for row in high),a) - Q(sum(row[j] for row in low),b)
    return weight, weight * gap(1), weight * gap(0)


def score(rows):
    w, f, p = map(sum, zip(*rows)) if rows else (0,0,0)
    if not w:
        return 'no weight'
    return (f'w={float(w):.4f} F={float(100*f/w):+.4f} P={float(100*p/w):+.4f} '
            f'F-P={float(100*(f-p)/w):+.4f}')


def report(label, triples):
    groups, dates = defaultdict(list), defaultdict(list)
    for p, x, n in triples:
        groups[x['REC'],x['bout'],x['Whale']].append((x['high'],p['Whale']!=x['Whale'],n['Whale']!=x['Whale']))
    all_rows = [s for group in groups.values() for s in group]
    both = []
    for key, group in groups.items():
        row = contrast(group)
        if row[0]:
            dates[key[0][2:5]].append(row)
            both.extend(group)
    print('\n', label, 'n/groups, mixed n/groups:', len(all_rows), len(groups), len(both),
          sum(map(len,dates.values())))
    for sample in [all_rows, both]:
        print('cells (P,F) 00 01 10 11 high then low:',
              *[sum(i==h and j==p and k==f for i,j,k in sample)
                for h in [1,0] for p in [0,1] for f in [0,1]])
    print('pooled', score([contrast(all_rows)]))
    weighted = [row for part in dates.values() for row in part]
    print('within', score(weighted))
    for day in sorted({x['REC'][2:5] for _,x,_ in triples}):
        print(day, sum(x['REC'][2:5] == day for _,x,_ in triples), score(dates.get(day, [])))
    for b in BLOCKS:
        if any(BLOCK[d] == b for d in dates):
            print('omit', b, score([s for d in dates if BLOCK[d] != b for s in dates[d]]))
    if label == 'primary':
        for past, future in [(0,0),(0,1),(1,0),(1,1)]:
            examples = [(p['line'],x['line'],n['line'],int(x['high'])) for p,x,n in triples
                        if (p['Whale'] != x['Whale']) == past and (n['Whale'] != x['Whale']) == future
                        and contrast(groups[x['REC'],x['bout'],x['Whale']])[0]]
            print('example P F and [left,center,right,high]', past, future, sorted(examples)[:1])


if __name__ == '__main__':
    assert contrast([(1,0,1),(0,1,0)]) == (Q(1,2),Q(1,2),-Q(1,2))
    assert contrast([(1,1,1),(0,0,0)]) == (Q(1,2),Q(1,2),Q(1,2))
    visible, rejected = marks(inputs(sys.argv[1]))
    for name, subset in panels(groups(visible), rejected).items():
        report(name,subset)
