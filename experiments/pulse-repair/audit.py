"""T-5018. Regrade only mapped views. Do not infer readings on changed clicks."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import sqrt

METRICS = ('table', 'audio', 'half')


@dataclass(frozen=True)
class Decision:
    view: object
    case: int | None
    result: tuple | None


def grade(a, reading, view):
    if reading in ('', 'ambiguous'):
        return None
    values = [float(x) for x in reading.split('-')]
    lo, hi = values[0], values[-1]
    centre = (lo + hi)/2
    tol = max(.08, .03*lo) if lo == hi else .03
    t, y = (float(f'{x:.4f}') for x in (view.table, view.audio))
    table = not (lo-tol <= t <= hi+tol)
    audio = not (lo-tol <= y <= hi+tol)
    half = table and .44 <= t/centre <= .56
    # Check the independent re-grade against the original point/range functions.
    r = a.audit.parse_reading(reading)
    assert (table, audio) == (not a.audit.right(t, r), not a.audit.right(y, r))
    assert half == (table and a.audit.kind(centre, t) == 'half')
    return (int(table), int(audio), int(half))


def decide(a, by_key, original, views):
    per_clip = Counter(v.clip for v in views)
    out = []
    for v in views:
        if not v.paired or v.focal != 0:
            continue
        same = per_clip[v.clip] == 1 and v.anchors == original[v.key].anchors
        case = by_key.get(v.key) if same else None
        actual = grade(a, a.reads[case], v) if case else None
        out.append(Decision(v, case, actual))
    return out


def wilson(k, n):
    z = 1.96
    centre = k + z*z/2
    width = z*sqrt(k*(n-k)/n + z*z/4)
    return ((centre-width)/(n+z*z), (centre+width)/(n+z*z))


def estimate(rows, attr):
    value, low, high = Fraction(0), 0., 0.
    for name in ('large', 'small'):
        group = [r for r in rows if r.view.group == name]
        if not group:
            continue
        sample = [r.result[attr] for r in group if r.result]
        if not sample:
            return None
        k, m, n = sum(sample), len(sample), len(group)
        value += Fraction(n*k, m)
        a, b = wilson(k, m)
        low += n*a
        high += n*b
    return value/len(rows), low/len(rows), high/len(rows)


def counts(group):
    return (len(group), sum(r.case is not None for r in group),
            sum(r.result is not None for r in group),
            *(sum(r.result[j] for r in group if r.result) for j in range(3)))


def bounds(rows):
    # First endpoint fixes all agreements at zero. Second lets unread agreements vary.
    n, _, _, *errors = counts(rows)
    unresolved = [r for r in rows if r.result is None]
    extra = sum(r.view.group != 'agree' for r in unresolved)
    checked = [r for r in rows if r.result and r.view.group == 'agree']
    print('agreements with decisions', len(checked), 'errors', *counts(checked)[3:])
    print('possible errors given agreement convention, then all undetermined')
    for j, label in enumerate(METRICS):
        fixed = errors[j] - counts(checked)[3+j]
        print(label, f'{fixed}..{fixed+extra}/{n}',
              f'{errors[j]}..{errors[j]+len(unresolved)}/{n}')


def complete(rows):
    """Worst and best completions of the table errors, fixing agreements at zero."""
    all_dis = [r for r in rows if r.view.group != 'agree']
    known = sum(r.result[0] for r in all_dis if r.result)
    unresolved = sum(r.result is None for r in all_dis)
    lower = 0
    for label in ('large', 'small'):
        group = [r for r in rows if r.view.group == label]
        if group:
            k = sum(r.result[0] for r in group if r.result)
            lower += len(group) * wilson(k, len(group))[0] / len(rows)
    print('Table error if every unresolved disagreement is correct:',
          f'{known}/{len(rows)}', f'{known/len(rows):.4%}', f'Wilson lower {lower:.4%}')
    print('Unresolved disagreements / extra errors to reach 20%:',
          unresolved, max(0, (len(rows)+4)//5 - known))


def pooled(rows, show=False):
    rates = []
    for i, name in enumerate(METRICS):
        result = estimate(rows, i)
        if result is None:
            if show:
                print(name, 'unresolved')
            rates.append(None)
        else:
            val, lo, hi = result
            rates.append(val)
            if show:
                print(name, val, f'{float(val):.4%} Wilson {lo:.4%} to {hi:.4%}')
    return rates


def warning(rows):
    r = estimate(rows, 0)
    return None if r is None else r[0] >= Fraction(1, 5) and r[1] > .10


def report(rows, detail=False):
    large = [r for r in rows if r.view.group == 'large']
    small = [r for r in rows if r.view.group == 'small']
    rates = pooled(rows)
    data = [('-' if x is None else f'{float(x):.3%}') for x in rates]
    print('N', len(rows), 'large', *counts(large), 'small', *counts(small),
          'weighted', *data, 'warning', warning(rows))
    if detail:
        print('large table only / audio only / both / neither / ambiguous / unread',
              *(sum(r.result is not None and r.result[:2] == target for r in large)
                for target in ((1, 0), (0, 1), (1, 1), (0, 0))),
              sum(r.case is not None and not r.result for r in large),
              sum(r.case is None for r in large))
        pooled(rows, True)
        if counts(large)[2]:
            low, high = wilson(counts(large)[-1], counts(large)[2])
            print('Half Wilson with zero outside large:',
                  f'{low * len(large)/len(rows):.4%} to {high * len(large)/len(rows):.4%}')
        bounds(rows)
    if None in rates:
        return False
    return (len(rows), counts(large)[:3], counts(large)[-1],
            [f'{float(x):.1%}' for x in rates]) == (99, (29, 29, 26), 5, ['22.5%', '16.9%', '5.6%'])


def omit(rows):
    components = sorted({r.view.component for r in rows})
    results = []
    for k in components:
        subset = [r for r in rows if r.view.component != k]
        rates = pooled(subset)
        results.append((len(subset), *rates, warning(subset)))
    print('component omissions / warning holds',
          len(results), sum(y[-1] is True for y in results))
    for j, name in enumerate(METRICS, 1):
        valid = [r[j] for r in results if r[j] is not None]
        if valid:
            print(name, 'defined', len(valid), 'range',
                  f'{float(min(valid)):.4%}..{float(max(valid)):.4%}')
        else:
            print(name, 'no defined omission')
