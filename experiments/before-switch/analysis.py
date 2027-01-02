"""Prefix decoding on the annotated switches of #5543, Python 3.12."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from math import log, isfinite
from pathlib import Path
from statistics import fmean, pstdev
import sys

ROOT = Path(__file__).resolve().parents[2]
CLASSES = ('1+1+3', '2+3', '5R1', '5R2')
LIMIT = D('.015')


def read(file, digest):
    assert sha256(file.read_bytes()).hexdigest() == digest
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def train(data):
    rows = read(data/'DominicaCodas.csv', '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    classes, dates = defaultdict(list), Counter()
    for r in rows:
        t = r['CodaType']
        if (r['Clan'] != 'EC1' or t not in CLASSES or int(r['nClicks']) != 5 or
                not 2005 <= int(r['Date'][-4:]) <= 2012):
            continue
        v = [float(r[f'ICI{i}'] or 0) for i in range(1, 10)]
        if any(not isfinite(x) or x < float(LIMIT) for x in v[:4]) or max(v[4:]) > 0:
            continue
        classes[t].append([log(x) for x in v[:4]])
        dates[r['Date']] += 1
    print('Training rows by date', sorted(dates.items()))
    print('Classes', {c:len(classes[c]) for c in CLASSES})
    assert set(classes) == set(CLASSES)
    common = min(CLASSES, key=lambda c: -len(classes[c]))
    columns = list(zip(*(v for sample in classes.values() for v in sample)))
    mu = list(map(fmean, columns))
    scale = list(map(pstdev, columns))

    def transform(v):
        return [(x-m)/s for x,m,s in zip(v,mu,scale)]

    means = {c: [fmean(xs) for xs in zip(*map(transform, vs))] for c,vs in classes.items()}
    raw = {c: [sum(xs)/len(xs) for xs in zip(*vs)] for c,vs in classes.items()}

    def predict(g):
        if not g or any(not x.is_finite() or x < LIMIT for x in g):
            return '-'
        v = list(map(log, g))
        d = {c:sum((x-u)**2 for x,u in zip(transform(v), means[c])) for c in CLASSES}
        order = sorted(d, key=d.get)
        direct = {c:sum(((x-b)/s)**2 for x,b,s in zip(v,raw[c],scale)) for c in CLASSES}
        if d[order[0]] == d[order[1]]:
            return '-'
        assert order[0] == min(direct, key=direct.get)
        return order[0]
    return predict, common


def visible(gaps, span):
    elapsed = D(0)
    for k,g in enumerate(gaps):
        elapsed += g
        if elapsed >= span:
            return gaps[:k]
    return gaps


def cases(data, predict, common):
    source = read(data/'sperm-whale-dialogues.csv', '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    records = read(ROOT/'experiments/own-last-type/cases.csv', '30b9a4890805f8e1a09cb9d495aae01da2180a31ddb7091a89320c5cc907eb54')
    pairs = read(ROOT/'tools/coda-pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    bad = {110,471,556,1085,1408,1671,1672,1685,2641,2744,3219,3514,52,129}
    for r in pairs:
        if r['table'] == 'dialogues':
            bad.add(int(r['click_twice'] or max(int(r['line']),int(r['other_line']))))
    print('date group lines H A Y | target, k at onset / .1 s earlier, predicted then, full, common, clean')
    for r in records:
        lines = [int(r[x]) for x in ('own_last','first','second')]
        h,a,y = triple = [source[i-2] for i in lines]
        assert len({z['REC'].split('_')[0] for z in triple}) == 1
        assert D(h['TsTo']) < D(a['TsTo']) < D(y['TsTo'])
        assert h['Whale'] == y['Whale'] != a['Whale']
        assert a['nClicks'] == y['nClicks'] == '5'
        span = D(y['TsTo']) - D(a['TsTo'])
        gaps = [D(a[f'ICI{i}']) for i in range(1,5)]
        assert abs(span-sum(gaps)-D(r['gap_s'])) <= D('.0051')
        clean = all(i not in bad for i in lines) and not any(
            z['REC'].startswith('sw106a') and D(z['TsTo'])>30625 for z in triple)
        target = r['first_type']
        assert (r['took_or_left']=='took') == (target==r['second_type'])
        assert r['own_type'] != r['second_type']
        prefixes = [visible(gaps,span-d) for d in (D(0),D('.1'))]
        for p,d in zip(prefixes, (D(0),D('.1'))):
            test = p+[x+1 for x in gaps[len(p):]]
            assert visible(test,span-d)==p
        out = [predict(p) for p in prefixes] + [predict(gaps), common]
        print(r['date'],r['took_or_left'],*lines,'|',target,*map(len,prefixes),*out,int(clean))
        yield r['took_or_left'],r['date'],clean,len(prefixes[0])<4,tuple(x==target for x in out),out


def show(label, rows):
    full = [r for r in rows if r[4][2]]
    overlap = [r for r in rows if r[3]]
    print(label,'n/full/overlap',len(rows),len(full),len(overlap),end=' ')
    for j in (0,1,3):
        hit, keep, part = [sum(r[4][j] for r in subset) for subset in (rows,full,overlap)]
        abstain = sum(r[5][j]=='-' for r in rows)
        result = '-' if not full or not overlap else ('yes' if keep*5 >= 4*len(full) and 2*part>len(overlap) else 'no')
        print('|',hit,keep,part,abstain,result,end='' if j==3 else ' ')
    print()


def main(data):
    records = list(cases(data,*train(data)))
    assert Counter(r[0] for r in records) == {'took':14,'left':12}
    print('hits, retained full hits, hits on overlaps, abstentions, gate | onset | 100 ms earlier | common')
    for kind in ('took','left'):
        rows = [r for r in records if r[0]==kind]
        show(kind,rows)
        show(kind+' clean',[r for r in rows if r[2]])
        for date in sorted({r[1] for r in rows}):
            show(date,[r for r in rows if r[1]==date])
            show('omit '+date,[r for r in rows if r[1]!=date])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
