"""Cross only the late predictors on the frozen #3118 scenes."""
import csv
from hashlib import sha256
import math
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
api = runpy.run_path(str(HERE.parent / 'recheck-shared-echo-path/score.py'))
PIN = '1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383'
METHODS = ('intact', 'weights', 'input', 'both')


def scores(case):
    if case is None:
        return None
    direct, echo, second = case
    weights = api['fit'](direct, echo)
    if weights is None:
        return None
    out = {}
    for method in METHODS:
        x = direct if method in ('intact', 'weights') else direct[:, :, ::-1]
        w = weights if method in ('intact', 'input') else weights[::-1]
        pred = [api['filter_window'](x[i], w) for i in (2, 3)]
        if method == 'both':
            assert all((p == q[:, ::-1]).all() for p, q in zip(pred, intact))
        if method == 'intact':
            intact = pred
        out[method] = tuple(sum(api['local_scores'](p, y[i])[1]
                                for i, p in enumerate(pred, 2)) / 2 for y in (echo, second))
    return out


def decisions(scenes):
    fixed = scenes['fixed']
    assert fixed.keys() == scenes['drift'].keys()
    for pair in fixed:
        pool = [v for k, v in fixed.items() if v and set(k).isdisjoint(pair)]
        assert pool
        for method in METHODS:
            values = sorted((v[method][0] for v in pool), reverse=True)
            cutoff = values[(4 * len(pool) - 1) // 5]
            for panel, cases in scenes.items():
                case = cases[pair]
                if case is None:
                    yield panel, pair, method, (0, 0, False, False, 0)
                    continue
                x, y = case[method]
                assert math.isfinite(x - y)
                credit = 0.5 if abs(x-y) <= api['TIE'] else int(x > y)
                yield panel, pair, method, (credit, x-y, x >= cutoff, y >= cutoff, 1)


def total(panel, method, pairs, table):
    base = [table[panel, p, 'intact'] for p in pairs]
    rows = [table[panel, p, method] for p in pairs]
    n = sum(r[4] for r in rows)
    out = dict(panel=panel, method=method, pairs=len(rows), scored=n,
               ties=sum(r[0] == 0.5 for r in rows),
               margin=f'{sum(r[1] for r in rows)/n:.6f}' if n else '')
    for label, i in [('credit', 0), ('hit', 2), ('false', 3)]:
        out[label] = sum(r[i] for r in rows)
        out[label+'_gain'] = sum(r[i] > b[i] for r, b in zip(rows, base))
        out[label+'_loss'] = sum(r[i] < b[i] for r, b in zip(rows, base))
    return out


def main(directory, manifest):
    if sha256(manifest.read_bytes()).hexdigest() != PIN:
        raise ValueError('Wrong #3118 manifest')
    donors, _, _ = api['inventory'](directory, manifest)
    scenes = {'fixed': {}, 'drift': {}}
    for panel, a, b, case in api['paired_scenes'](donors):
        assert (a, b) not in scenes[panel]
        scenes[panel][a, b] = scores(case)
    table = {(p, k, m): v for p, k, m, v in decisions(scenes)}
    summary = []
    for panel, cases in scenes.items():
        assert len(cases) == 200 and len(donors) == 100
        for method in METHODS:
            row = total(panel, method, cases, table)
            omissions = [total(panel, method, [k for k in cases if d not in k], table)
                         for d in donors]
            assert {o['pairs'] for o in omissions} == {196}
            for label in ('credit', 'hit', 'false'):
                differences = [o[label+'_gain'] - o[label+'_loss'] for o in omissions]
                if label == 'credit':
                    differences = [sum(table[panel, k, method][0] - table[panel, k, 'intact'][0]
                                       for k in cases if d not in k) for d in donors]
                row[label+'_min_delta'] = min(differences)
                row[label+'_max_delta'] = max(differences)
            summary.append(row)
    with (HERE/'cross.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=summary[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(summary)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
