"""Leave one AMAR384 date out. Score only the geometry of listed alternatives."""
from collections import defaultdict
import csv
from decimal import Decimal
import gzip
from hashlib import sha256
from math import atan2, cos, degrees, hypot, log, radians, remainder, sin, tau
from pathlib import Path
from statistics import mean
import sys
from types import SimpleNamespace


def read(path):
    if sha256(path.read_bytes()).hexdigest() != 'c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee':
        raise ValueError(path)
    with gzip.open(path, 'rt') as f:
        for i, r in enumerate(csv.DictReader(f)):
            pair = r['recording_384'], r['recording_705']
            yield SimpleNamespace(pair=pair, day=pair[0].split('.')[1][:8],
                                  track=(pair, r['whale']), order=(Decimal(r['time']), i),
                                  a=radians(float(r['bearing_384'])), b=radians(float(r['bearing_705'])),
                                  x=float(r['distance_384']), y=float(r['distance_705']))


def credit(values):
    winners = [v-min(values) <= 1e-12 for v in values]
    return winners[0]/sum(winners)


def evaluate(rows):
    groups, tracks = defaultdict(list), defaultdict(list)
    for r in sorted(rows, key=lambda x: x.order):
        groups[r.pair].append(r)
        tracks[r.track].append(r)
    first = [v[0] for v in tracks.values()]
    folds, queries = {}, []
    for day in sorted({r.day for r in first}):
        held = [r for r in first if r.day == day]
        files = {f for r in held for f in r.pair}
        train = [r for r in first if r.day != day and files.isdisjoint(r.pair)]
        assert train and all(files.isdisjoint(r.pair) for r in train)
        z = sum(complex(cos(r.b-r.a), sin(r.b-r.a)) for r in train)
        assert abs(z) > 1e-12
        angle = atan2(z.imag, z.real)
        folds[day] = dict(tracks=len(held), training=len(train),
                          purged=len(first)-len(train)-len(held), rotation_deg=degrees(angle))
        for seed in held:
            for q in tracks[seed.track]:
                nearest = {}
                for r in sorted(groups[q.pair], key=lambda v: (abs(v.order[0]-q.order[0]), v.order)):
                    if abs(r.order[0]-q.order[0]) <= 30:
                        nearest.setdefault(r.track, r)
                if len(nearest) < 2:
                    continue
                assert nearest.pop(q.track) is q
                options = [q, *nearest.values()]
                a = [abs(remainder(r.b-q.a-angle, tau)) for r in options]
                d = [abs(log(r.y/q.x)) for r in options]
                q.n = len(options)
                q.scores = dict(angle=credit(a), distance=credit(d),
                                joint=credit([hypot(*p) for p in zip(a, d)]), chance=1/q.n)
                queries.append(q)
                break
    return folds, sorted(queries, key=lambda q: q.order)


def components(queries):
    labels = {f: f for q in queries for f in q.pair}
    for q in queries:
        a, b = map(labels.get, q.pair)
        if a != b:
            labels = {f: a if v == b else v for f, v in labels.items()}
    for q in queries:
        q.component = labels[q.pair[0]]
        assert q.component == labels[q.pair[1]]


def by(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[getattr(r, key)].append(r)
    return list(groups.values())


def summary(scope, subset, rows, key=None, fold=None):
    out = dict(scope=scope, subset=subset, queries=len(rows), days=len(by(rows, 'day')),
               pairs=len(by(rows, 'pair')), components=len(by(rows, 'component')),
               options=sum(q.n for q in rows), tracks='', training='', purged='', rotation_deg='')
    if fold:
        out.update(fold)
    groups = by(rows, key) if key else [[q] for q in rows]
    for metric in ('angle', 'distance', 'joint', 'chance'):
        out[metric] = mean(mean(q.scores[metric] for q in g) for g in groups) if groups else ''
    out['gain'] = out['joint']-out['chance'] if rows else ''
    return {k: f'{v:.6f}' if isinstance(v, float) else v for k, v in out.items()}


def report(rows):
    folds, queries = evaluate(rows)
    components(queries)
    yield summary('pooled', 'all', queries)
    for key in ('day', 'pair', 'component'):
        yield summary('equal', key, queries, key)
    yield summary('first', 'component', [g[0] for g in by(queries, 'component')])
    for day, fold in folds.items():
        yield summary('test', day, [q for q in queries if q.day == day], fold=fold)
        yield summary('omit', day, [q for q in queries if q.day != day], 'day')


def write(filename, rows):
    results = list(report(rows))
    with Path(__file__).with_name(filename).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__ == '__main__':
    rows = list(read(Path(sys.argv[1])))
    assert (len(rows), len({r.track for r in rows}), len({r.pair for r in rows}), len({r.day for r in rows})) == (824,235,98,12)
    write('id-landgeo-summary.csv', rows)
    write('id-landgeo-preturn.csv', [r for r in rows if r.day < '20191105'])
