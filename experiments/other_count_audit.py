"""Post-result checks for other-count-checks.md. Print JSON to standard output."""
from argparse import ArgumentParser
from collections import Counter
from decimal import Decimal
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_count as oc


def curve(rows, pooled=False):
    """Minimize weighted |y - w*x| on [0,1] with x=A-P and y=B-P."""
    days = Counter(r['day'] for r in rows)
    terms = [(r['a_count']-r['p_count'], r['b_count']-r['p_count'],
              Q(1, len(rows) if pooled else len(days)*days[r['day']])) for r in rows]

    def cost(w):
        return sum(mass*abs(y-w*x) for x, y, mass in terms)

    knots = {Q(0), Q(1)}
    for x, y, _ in terms:
        if x and 0 < Q(y, x) < 1:
            knots.add(Q(y, x))
    costs = {w: cost(w) for w in sorted(knots)}
    low = min(costs.values())
    opt = [w for w in costs if costs[w] == low]
    # At zero the loss slope for a repeat is |x|, even if x is negative.
    derivative = sum(mass*(abs(x) if y == 0 else (-x if y > 0 else x))
                     for x, y, mass in terms)
    next_w = sorted(knots)[1]
    if costs[next_w] - costs[0] != derivative*next_w:
        raise ArithmeticError('Right slope failed the first segment check')
    values = dict(zero=costs[0], half=cost(Q(1, 2)), one=costs[1], minimum=low,
                  left=min(opt), right=max(opt), derivative=derivative)
    return dict(**{k: float(v) for k, v in values.items()},
                exact={k: str(v) for k, v in values.items()},
                breakpoints={str(w): str(v) for w, v in costs.items()})


def describe(rows):
    different = [(r['a_count']-r['p_count'], r['b_count']-r['p_count'])
                 for r in rows if r['a_count'] != r['p_count']]
    counts = dict(n=len(rows), same=len(rows)-len(different), different=len(different),
                  B_P=sum(y == 0 for x, y in different),
                  B_A=sum(y == x for x, y in different),
                  neither=sum(y not in (0, x) for x, y in different),
                  nearer_P=sum(abs(y) < abs(y-x) for x, y in different),
                  nearer_A=sum(abs(y) > abs(y-x) for x, y in different),
                  tied_distance=sum(abs(y) == abs(y-x) for x, y in different))
    return dict(counts=counts, equal_date=curve(rows), pooled=curve(rows, pooled=True))


def influence(dev, extra):
    # Extract histories once. This exclusion never promotes an older onset.
    keep = [r for r in dev if (r['a'], r['b']) != (1685, 1686)]
    if len(keep) != len(dev)-1:
        raise ValueError('Expected exactly one affected S01 turn')
    predictions, params, models = oc.forecast(keep + extra, 'main')
    result = {}
    for key, transfer in [('refit', False), ('refit_extra', True)]:
        rows = [r for r in predictions if (r['day'] == oc.EXTRA) == transfer]
        report = oc.report(rows, params, models)
        result[key] = {k: report[k] for k in ('n', 'days', 'pooled', 'equal_date',
                                              'positive_days', 'mean_slope', 'flips')}
    # Independently use original full-data folds and change the evaluation only.
    predictions, _, models = oc.forecast(dev, 'main')
    two = [r for r in predictions if r['two_roles']]
    result['two_roles'] = oc.summary(two, models)
    result['two_roles_without_april16'] = oc.summary(
        [r for r in two if r['day'] != '2014-04-16'], models)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    recs = oc.load(args.s01, oc.S01)
    if [m.gaps[0] for _, seq, _ in recs for m in seq if m.row == 1685] != [Decimal('.000004')]:
        raise ValueError('Unexpected opening at row 1685')
    dev, _ = oc.extract(recs, 10)
    extra, _ = oc.extract(oc.load(args.s19a, oc.S19A), 10)
    days = sorted({r['day'] for r in dev})
    result = dict(main=describe(dev), extra=describe(extra),
                  separate=describe([r for r in dev if r['separate']]),
                  days={d: describe([r for r in dev if r['day'] == d]) for d in days},
                  omissions={d: describe([r for r in dev if r['day'] != d]) for d in days},
                  influence=influence(dev, extra))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
