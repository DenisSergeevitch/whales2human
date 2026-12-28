"""One common shift versus separate shifts, with uniqueness checked anew."""
import csv
from collections import Counter
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
blind = runpy.run_path(str(HERE/'blind.py'))
m = blind['M']


def matches(q, views, offsets, method):
    parts = q['offers'][method][1]
    for v in views:
        key = q['tag'], v['tag']
        if key not in offsets or len(v['t']) != len(q['t']):
            continue
        residual = [y-offsets[key]-x for x,y in zip(q['t'], v['t'])]
        limits = [(max(-300000, max(residual[i] for i in g)-3000),
                   min(300000, min(residual[i] for i in g)+3000)) for g in parts]
        pooled = min(residual) >= -303000 and max(residual) <= 303000 and (
            max(residual)-min(residual) <= 6000)
        if all(lo <= hi for lo,hi in limits):
            separation = max(0, max(lo for lo,_ in limits)-min(hi for _,hi in limits))
            assert pooled == (separation == 0)
            yield v, separation
        else:
            assert not pooled


def stage(q, peers, method):
    if len(peers) != 1:
        return 0
    v, _ = peers[0]
    if method not in v['issued']:
        return 1
    return 2 + int(q['offers'][method][1] == v['offers'][method][1])


def summarize(method, day, records):
    for k, name in enumerate(('unique','dual','agree'), 1):
        row = dict(method=method, day=day, stage=name, views=len(records))
        counts = Counter()
        gaps = []
        for q, s, c, sep in records:
            label = 'exact' if method in q['right'] else 'false'
            if s >= k:
                counts['separate_'+label] += 1
            if c >= k:
                counts['common_'+label] += 1
                if label == 'false':
                    counts[q['kind']] += 1
            if s >= k > c:
                counts['lost_'+label] += 1
                assert sep > 0
                gaps.append(sep)
            if c >= k > s:
                counts['gained_'+label] += 1
        for key in ('separate','common','lost','gained'):
            for y in ('exact','false'):
                row[key+'_'+y] = counts[key+'_'+y]
        for kind in ('single','sequential','overlapping'):
            row['common_false_'+kind] = counts[kind]
        row.update(min_lost_us=min(gaps,default=''), max_lost_us=max(gaps,default=''))
        yield row


def main(path):
    views = [q for q in blind['evaluate'](path) if q['role']=='held']
    assert len(views) == 670
    _, rows, _ = m['load'](path)
    offsets = {}
    for a,b in m['HELD']:
        offset = round(m['offset'](rows,a,b)[0]*1000000)
        offsets[a,b], offsets[b,a] = offset, -offset
    output = []
    for method in ('gap','timing','pulse'):
        records = []
        for q in views:
            peers = list(matches(q, views, offsets, method)) if method in q['issued'] else []
            common = [p for p in peers if p[1] == 0]
            s, c = stage(q, peers, method), stage(q, common, method)
            if s > c:
                assert not common
            records.append((q,s,c,peers[0][1] if s else None))
        for day in ['all', *sorted({q['tag'][:-1] for q in views})]:
            output.extend(summarize(method, day,
                          [r for r in records if day in ('all', r[0]['tag'][:-1])]))
    with (HERE/'plag.csv').open('w', newline='') as h:
        writer = csv.DictWriter(h, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
