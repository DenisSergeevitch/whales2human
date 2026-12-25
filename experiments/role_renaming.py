"""Optimal retrospective role maps and next-mark stability."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import openpyxl
from scipy.optimize import linear_sum_assignment

A = '88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d'
B = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def index(rows):
    head = next(rows)
    out = defaultdict(list)
    for i, data in enumerate(rows, 2):
        row = dict(zip(head, data))
        if row['codaNUM2018'] is not None:
            out[int(row['codaNUM2018'])].append((i, row))
    return out


def load(a, b, details):
    if sha256(a.read_bytes()).hexdigest() != A or sha256(b.read_bytes()).hexdigest() != B:
        raise ValueError('See SOURCES.md for S81A and S19A')
    x = index(openpyxl.load_workbook(a, read_only=True, data_only=True)['AllCodas'].values)
    with b.open(newline='', encoding='utf-8') as f:
        y = index(csv.reader(f))
    flow = Counter()
    matched = {}
    focal = Counter()
    print('key counts A, B, A-only, B-only', len(x), len(y), len(x.keys()-y.keys()),
          len(y.keys()-x.keys()))
    for key in sorted(x.keys() & y.keys()):
        if len(x[key]) != 1 or len(y[key]) != 1:
            flow['ambiguous key'] += 1
            continue
        (i,r), (j,s) = x[key][0], y[key][0]
        n = int(s['nClicks'])
        if r['Tag'] != s['Tag'] or r['REC'] != s['REC'] or r['nClicks'] != n:
            flow['identifier or count'] += 1
            continue
        cols = ['TsTo']+[f'ICI{k}' for k in range(1, n)]
        def ticks(z):
            return [round(1e7*float(z.get(k) or 0)) for k in cols]
        a0, b0 = ticks(r), ticks(s)
        if n < 2 or min(a0[1:]+b0[1:]) <= 0:
            flow['incomplete'] += 1
            continue
        if max(abs(u-v) for u,v in zip(a0,b0)) > 1000:
            flow['timing'] += 1
            continue
        if not all(str(z['Whale']).isdigit() for z in (r,s)):
            flow['role'] += 1
            continue
        date = s['Date'].replace('מרץ', '03').replace('מאי', '05')
        day = datetime.strptime(date, '%d-%m-%Y').date().isoformat()
        flow['matched'] += 1
        row = (day, s['Tag'], s['REC'], a0[0], b0[0], int(r['Whale']), int(s['Whale']), i, j, n)
        if details and row[5] != row[6]:
            print('raw', day, row[1], i, j, row[5], row[6])
        yield row
        matched[key] = day
        if str(r['Focal']) in ('0','1') and s['Focal'] in ('0.0','1.0'):
            focal['agree' if float(s['Focal']) == r['Focal'] else 'differ'] += 1
            if details and float(s['Focal']) != r['Focal']:
                print('flag', i, j)
        else:
            focal['unavailable'] += 1
    print('key flow', dict(flow))
    print('focal check', dict(focal))
    restore(x, y, matched, details)


def best(rows, fixed=False):
    # Pad absent classes with zero counts. A fixed role 1 cannot take any other class.
    table = Counter((r[5], r[6]) for r in rows)
    names = sorted({v for pair in table for v in pair} - ({1} if fixed else set()))
    same = table[1, 1] if fixed else 0
    if not names:
        return same
    i, j = linear_sum_assignment([[table[a,b] for b in names] for a in names], maximize=True)
    return same+sum(table[names[u], names[v]] for u,v in zip(i,j))


def next_links(rows, side):
    # Abstain on a tied origin or a tied next role onset. Source time is in ticks.
    blocks = defaultdict(list)
    for r in rows:
        blocks[r[5+side]].append((r[3+side], r[7], r[8]))
    ans = {}
    ties = 0
    for block in blocks.values():
        times = Counter(a for a,_,_ in block)
        block.sort()
        for (a,i,j),(b,u,v) in zip(block, block[1:]):
            if times[a] > 1 or times[b] > 1:
                ties += 1
            elif b-a <= 10**8:
                ans[i,j] = u,v
    return ans, ties


def restore(x, y, matched, details):
    """Separate post hoc check. Bring excluded rows back in before taking successors."""
    pairs = []
    for index0 in (x,y):
        groups = defaultdict(list)
        for key, matches in index0.items():
            if len(matches) != 1:
                continue
            line, row = matches[0]
            if not row['Date'] or not row['Tag'] or not row['REC'] or not str(row['Whale']).isdigit():
                continue
            time = round(float(row['TsTo'])*1e7)
            groups[row['Tag'],row['REC']].append((None, None, None, time, time,
                         int(row['Whale']), None, key, key, None))
        choices = []
        for full in (False, True):
            table = {}
            ties = 0
            for group in groups.values():
                links, count = next_links([r for r in group if full or r[7] in matched], 0)
                ties += count
                table.update({k[0]:v[0] for k,v in links.items() if k[0] in matched})
            choices.append(table)
            print('restore', 'A' if index0 is x else 'B', full,
                  'rows, ties, returns', sum(map(len, groups.values())) if full else len(matched),
                  ties, len(table))
        change = Counter()
        for k in sorted(matched):
            old, new = (tab.get(k) for tab in choices)
            if old != new:
                change['new' if old is None else 'lost' if new is None else 'moved'] += 1
                if details:
                    print('endpoint', 'A' if index0 is x else 'B', matched[k], k, old, new)
        print('changes', dict(change))
        pairs.append(choices[1])
    for d in sorted(set(matched.values())):
        disagree = [k for k in matched if matched[k] == d and pairs[0].get(k) != pairs[1].get(k)]
        print('restored differences', d, len(disagree), sorted(disagree))


def main(rows, details):
    days = defaultdict(Counter)
    tags, parts = defaultdict(list), defaultdict(list)
    for r in rows:
        tags[r[:2]].append(r)
        parts[r[:3]].append(r)
        z = days[r[0]]
        z['rows'] += 1
        z['clicks'] += r[9]
        z['raw'] += r[5] != r[6]
    for (day,tag), block in tags.items():
        days[day]['tag'] += len(block)-best(block)
    for (day,tag,rec), block in parts.items():
        z = days[day]
        z['rec'] += len(block)-best(block)
        z['fixed'] += len(block)-best(block, True)
        maps = []
        for side in (0,1):
            links, ties = next_links(block, side)
            z['ties'] += ties
            z['AB'[side]] += len(links)
            maps.append(links)
        for k in sorted(maps[0].keys() | maps[1].keys()):
            left, right = (m.get(k) for m in maps)
            if left == right:
                z['both'] += 1
            elif details:
                print('changed', day, tag, k, left, right)
        if details and len(block) > best(block):
            print('conflict', day, tag, min(r[7] for r in block),
                  sorted(Counter(r[5:7] for r in block).items()))
    print('tags, parts', len(tags), len(parts))
    print('rows clicks raw tag rec fixed ties A B both | recovered A-retained B-retained')
    def show(name, group):
        z = sum((days[d] for d in group), Counter())
        def rate(u, v):
            return f'{u/v:.6f}' if v else 'NA'
        print(name, *(z[k] for k in 'rows clicks raw tag rec fixed ties A B both'.split()),
              rate(z['raw']-z['rec'],z['raw']), rate(z['both'],z['A']), rate(z['both'],z['B']))
    for d in sorted(days):
        show(d, [d])
    for d in sorted(days):
        show('omit '+d, set(days)-{d})
    show('early', [d for d in days if d <= '2015-03-31'])
    show('later', [d for d in days if d > '2015-03-31'])
    show('all', list(days))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx', type=Path)
    p.add_argument('csv', type=Path)
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    main(list(load(args.xlsx, args.csv, args.details)), args.details)
