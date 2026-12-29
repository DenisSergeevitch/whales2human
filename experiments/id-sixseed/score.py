"""One primary and one backup history from each original clip."""
from contextlib import redirect_stdout
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
import runpy

root = Path('experiments/six-in-mixtures')
parent = runpy.run_path(str(root/'recheck.py'))
pins = {
    'held.csv': '1d1e33119fd3bc2ccace3977edee38049025694ea0aac77403af871cef2f58fd',
    'outcomes.csv': 'c872a9cfaea22698082c1015d52857292639aa232648818ad08877a06db78d4a',
    'forecasts.csv': 'f64a7dbe086932bfe9a764ede3586c19ea05a62501cafba05d2cc4bac783238f'
}


def choose(values, gap):
    pairs = ((a, b) for a, b in combinations(sorted(values), 2) if b-a >= gap)
    pair = min(pairs, key=lambda x: (-sum(values[i] for i in x), x), default=())
    return sorted(pair, key=lambda j: (-values[j], j))


def panel(rows, method):
    y = {int(r['j']): int(r['intact']) for r in rows}
    field = {'overlap': 'P', 'oracle': 'intact'}.get(method, method)
    values = {int(r['j']): Decimal(r.get(field, '0')) for r in rows}
    selected = choose(values, 1 if method == 'overlap' else 6)
    if not selected:
        return 0, 0, 0, 0, 0
    a, b = selected
    return 1, y[a], max(y[a], y[b]), y[a]*y[b], int(abs(a-b) < 6)


def main():
    for name, pin in pins.items():
        assert sha256((root/name).read_bytes().replace(b'\r\n', b'\n')).hexdigest() == pin
    with redirect_stdout(StringIO()):
        parent['verify']()
    held, rows, forecasts = [parent['table'](name) for name in pins]
    assert len(set(r['week'] for r in held)) == 18
    for i, (h, f) in enumerate(zip(held, forecasts)):
        assert h['recording'] == f['recording'] and int(h['pair']) == i//2+1
    clips = [[r for r in rows if int(r['clip']) == i] for i in range(1, 19)]
    print('rule clips feasible first any both overlap | mixtures first any rescued | any by pair')
    scores = {}
    for method in ('P', 'D', 'early', 'overlap', 'oracle'):
        results = [panel(c, method) for c in clips]
        first, any_hit = [[a[k]*b[k] for a, b in zip(results[::2], results[1::2])]
                          for k in (1, 2)]
        scores[method] = any_hit
        print(method, *map(sum, zip(*results)), '|', sum(first), sum(any_hit),
              sum(any_hit)-sum(first), '|', *any_hit)
    passed = sum(scores['P']) >= 8
    for other in ('D', 'early'):
        gains = [a-b for a, b in zip(scores['P'], scores[other])]
        omit = [sum(gains)-g for g in gains]
        print('omit gains vs', other, *omit)
        passed &= min(omit) > 0
    print('passes', passed)


if __name__ == '__main__':
    main()
