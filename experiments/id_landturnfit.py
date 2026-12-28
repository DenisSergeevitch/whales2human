"""Transfer one early cutoff. Fit only rotations on late dates."""
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
beam = runpy.run_path(str(HERE / 'id_landbeam.py'))
TURN = 'd227447302733ce1d925c623a16374dd4355904ed6e81eb3b356613a3955506e'


def read(path, digest):
    data = path.read_bytes()
    if beam['check_roster'](data) != digest:
        raise ValueError(f'Unexpected roster {path.name}')
    return json.loads(data)


def cutoff(early):
    held = beam['score'](early)
    assert len(held) == 102 and all(not (r['unsupported'] or r['hidden_tied']) for r in held)
    distances = sorted(r['backup_deg'] for r in held)
    threshold = max((x for x in distances if x < distances[10]), default=0.)
    assert sum(x <= threshold for x in distances) <= 10
    return threshold


def files(rows):
    return {(key, r[key]) for r in rows for key in ('a', 'b')}


def score(rows, limit):
    assert all(r['day'] >= '2019-11-05' and 0 <= r['j'] < len(r['ys']) for r in rows)
    first = {}
    for r in sorted(rows, key=lambda x: (x['t'], x['i'])):
        if len(r['ys']) >= 2:
            first.setdefault(beam['pair'](r), r)
    folds = {}
    tests = []
    for day in sorted({r['day'] for r in rows}):
        held = [r for r in rows if r['day'] == day]
        excluded = files(held)
        train = [r for r in rows if r['day'] != day and files([r]).isdisjoint(excluded)]
        rot = beam['fit'](train)
        folds[day] = dict(links=len(held), train=len(train),
                          train_pairs=len(set(map(beam['pair'], train))),
                          purged=len(rows)-len(held)-len(train), supported=int(rot is not None))
        for r in first.values():
            if r['day'] != day:
                continue
            n = len(r['ys'])
            top = other = None
            best = backup = np.inf
            if rot is not None:
                dot = beam['unit'](r['ys']) @ (rot @ beam['unit'](r['x']))
                d = np.degrees(np.arccos(np.clip(dot, -1, 1)))
                top, best, _ = beam['nearest'](d)
                other, backup, _ = beam['nearest'](np.delete(d, r['j']))
            for rule, radius in [('early', limit), ('fixed', 15.)]:
                issue = top is not None and best <= radius
                tests.append(dict(day=day, rule=rule, chance=1/n, ranked=int(top == r['j']),
                                  tied=int(rot is not None and top is None),
                                  hidden_tied=int(rot is not None and other is None),
                                  correct=int(issue and top == r['j']),
                                  wrong=int(issue and top != r['j']), withheld=int(not issue),
                                  substitute=int(other is not None and backup <= radius)))
    return folds, tests


def summary(scope, day, rule, radius, tests, folds):
    sample = [r for r in tests if r['rule'] == rule and
              (scope == 'all' or (r['day'] == day) == (scope == 'held'))]
    days = sorted({r['day'] for r in sample})
    out = dict(scope=scope, day=day, rule=rule, degrees=f'{radius:.9f}', days=len(days),
               queries=len(sample), chance_hits=f"{sum(r['chance'] for r in sample):.6f}")
    out.update(folds[day] if scope == 'held' else {k: '' for k in next(iter(folds.values()))})
    for k in ('ranked', 'tied', 'hidden_tied', 'correct', 'wrong', 'withheld', 'substitute'):
        out[k] = sum(r[k] for r in sample)
    for k in ('ranked', 'chance', 'correct', 'substitute'):
        rates = [np.mean([r[k] for r in sample if r['day'] == d]) for d in days]
        out['macro_'+k] = f'{np.mean(rates):.6f}' if days else ''
    return out


def main(folder):
    early = read(folder/'roster.json', beam['DIGEST'])
    limit = cutoff(early)
    raw = read(folder/'turn.json', TURN)
    old = files(early)
    rows = [r for r in raw if files([r]).isdisjoint(old)]
    print('Excluded late links sharing early files:', len(raw)-len(rows))
    folds, tests = score(rows, limit)
    groups = [('all', 'all')] + [('held', d) for d in folds] + [
        ('omit', d) for d in sorted({r['day'] for r in tests})]
    with (HERE/'id-landturnfit.csv').open('w', newline='') as f:
        for i, (scope, day) in enumerate(groups):
            for rule, radius in [('early', limit), ('fixed', 15.)]:
                row = summary(scope, day, rule, radius, tests, folds)
                if i == 0 and rule == 'early':
                    writer = csv.DictWriter(f, fieldnames=row, lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
