"""One vote per ambiguous timing query on the BLE recordings."""
import csv
from fractions import Fraction
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
beam = runpy.run_path(str(HERE / 'id_landbeam.py'))


def files(rows):
    return {(k, r[k]) for r in rows for k in ('a', 'b')}


def score(early, queries):
    assert len(set(map(beam['pair'], queries))) == len(queries)
    result = []
    for day in sorted({r['day'] for r in queries}):
        assert '2019-10-28' <= day < '2019-11-05'
        held = [r for r in queries if r['day'] == day]
        excluded = files(held + [r for r in early if r['day'] == day])
        train = [r for r in early if r['day'] != day and files([r]).isdisjoint(excluded)]
        rot = beam['fit'](train)
        for q in held:
            alts = q['alts']
            assert len({a['j'] for a in alts}) == len(alts) >= 2
            n = np.asarray([a['n'] for a in alts])
            count = n == n.max()
            axis = np.zeros(len(alts), bool)
            if rot is not None:
                dot = beam['unit']([a['y'] for a in alts]) @ (rot @ beam['unit'](q['x']))
                deg = np.degrees(np.arccos(np.clip(dot, -1, 1)))
                axis = deg - deg.min() <= 1e-10
            passed = np.asarray([a['hits'] >= 6 for a in alts])
            supported = all(min(a['na'], a['nb']) >= 6 for a in alts)
            row = dict(day=day, comparable=supported, continuing=int(passed.sum()),
                       alternatives=len(alts), withheld=int(rot is None),
                       axis_ties=int(axis.sum() > 1), count_ties=int(count.sum() > 1))
            for name, mask in [('axis', axis), ('count', count), ('uniform', np.ones(len(n), bool))]:
                row[name] = Fraction(int(passed[mask].sum()), max(1, int(mask.sum())))
            result.append(row)
    return result


def fmt(value):
    return f'{float(value):.6f}'


def summary(scope, day, subset, sample):
    days = sorted({r['day'] for r in sample})
    out = dict(scope=scope, day=day, subset=subset, queries=len(sample), days=len(days),
               fit_days=len({r['day'] for r in sample if not r['withheld']}))
    for k in ('alternatives', 'continuing', 'withheld', 'axis_ties', 'count_ties'):
        out[k] = sum(r[k] for r in sample)
    out.update(axis_better=sum(r['axis'] > r['count'] for r in sample),
               count_better=sum(r['axis'] < r['count'] for r in sample))
    macro = {}
    for k in ('axis', 'count', 'uniform'):
        total = sum(r[k] for r in sample)
        rates = []
        for d in days:
            values = [r[k] for r in sample if r['day'] == d]
            rates.append(sum(values)/len(values))
        out[k+'_credit'] = fmt(total)
        out[k+'_rate'] = fmt(total/len(sample)) if sample else ''
        macro[k] = sum(rates)/len(days) if days else None
        out[k+'_macro'] = fmt(macro[k]) if days else ''
    out['macro_gain'] = fmt(macro['axis'] - macro['count']) if days else ''
    return out


def aggregate(rows):
    for name in ('all', 'comparable', 'short'):
        data = [r for r in rows if name == 'all' or r['comparable'] == (name == 'comparable')]
        yield summary('all', 'all', name, data)
        for i, label in enumerate(('none', 'one', 'multiple')):
            yield summary('split', 'all', name+'_'+label,
                          [r for r in data if min(2, r['continuing']) == i])
        for day in sorted({r['day'] for r in rows}):
            yield summary('held', day, name, [r for r in data if r['day'] == day])
            yield summary('omit', day, name, [r for r in data if r['day'] != day])


def main(folder):
    raw = (folder/'roster.json').read_bytes()
    assert beam['check_roster'](raw) == beam['DIGEST']
    queries = json.loads((folder/'fork.json').read_bytes())
    early = json.loads(raw)
    shared = set(map(beam["pair"], early)) & set(map(beam["pair"], queries))
    print("Recording pairs also in the reciprocal roster:", len(shared))
    rows = list(aggregate(score(early, queries)))
    with (HERE/'id-landaxis.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
