"""Fixed full-mean rivals, exact ordering and hierarchical averaging."""
from collections import defaultdict
import csv
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def residual(x, interior, line):
    if interior:
        x = x[1:-1]
    n = len(x)
    mean_removed = [n*t - sum(x) for t in x]
    if not line:
        return tuple(mean_removed)
    # Twice-centred index is orthogonal to the intercept. All contestants
    # have equal length, so the positive scale n*sum(z^2) cancels.
    z = [2*i - (n-1) for i in range(n)]
    norm = sum(t*t for t in z)
    projection = sum(t*y for t, y in zip(z, mean_removed))
    r = tuple(norm*y - t*projection for t, y in zip(z, mean_removed))
    assert sum(r) == sum(t*y for t, y in zip(z, r)) == 0
    return r


def mean(values):
    return sum(values, Fraction()) / len(values)


def result(query, interior, line):
    tags, x, y, rivals = query
    q = residual(x, interior, line)
    def distance(v, step):
        r = residual(v, interior, line)[::step]
        return sum(abs(a-b) for a, b in zip(q, r))
    def compare(step):
        d = distance(y, step)
        scores = [distance(v, step) for v in rivals]
        ties = scores.count(d)
        return Fraction(2*sum(s>d for s in scores)+ties, 2*len(scores)), ties
    forward, reverse = compare(1), compare(-1)
    if interior and line and len(x) <= 5:
        assert forward == reverse
        if len(x) == 4:
            assert forward[1] == len(rivals)
    return tags, len(x), len(rivals), forward, reverse


def summarize(panel, fit, scope, rows):
    directions = defaultdict(list)
    for tags, *_, f, r in rows:
        directions[tags].append((f[0], r[0]))
    def credit(i):
        dates = defaultdict(list)
        for (a, b), values in directions.items():
            dates[a[:-1]].append(mean([v[i] for v in values]))
        return mean([mean(v) for v in dates.values()])
    f, r = credit(0), credit(1)
    return dict(panel=panel, fit=fit, scope=scope, dates=len({a[:-1] for a,b in directions}),
                directions=len(directions), queries=len(rows),
                length4=sum(n == 4 for _, n, *_ in rows), length5=sum(n == 5 for _, n, *_ in rows),
                comparisons=sum(v[2] for v in rows),
                ties=sum(v[3][1] for v in rows), reversed_ties=sum(v[4][1] for v in rows),
                credit=f'{float(f):.6f}', reversed=f'{float(r):.6f}',
                above_half=int(f > Fraction(1,2)), above_reversal=int(f > r))


def tables(roster):
    for interior in (False, True):
        for line in (False, True):
            fit = ('inside' if interior else 'full') + ('_line' if line else '_mean')
            results = [result(q, interior, line) for q in roster]
            for label, minimum in [('all', 4), ('six_plus', 6)]:
                rows = [v for v in results if v[1] >= minimum]
                if not rows:
                    continue
                yield summarize(label, fit, 'pooled', rows)
                for day in sorted({v[0][0][:-1] for v in rows}):
                    for omit in (False, True):
                        selected = [v for v in rows if (v[0][0][:-1] == day) != omit]
                        if selected:
                            yield summarize(label, fit, ('omit-' if omit else '') + day, selected)


if __name__ == '__main__':
    module = runpy.run_path(str(Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'trace.py'))
    edges = module['links'](Path(sys.argv[1]))
    roster = [((a, b), x, y, [z for _, _, z in options])
              for a, b, _, _, x, y, options in module['comparisons'](edges)]
    rows = list(tables(roster))
    with (HERE/'trend.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
