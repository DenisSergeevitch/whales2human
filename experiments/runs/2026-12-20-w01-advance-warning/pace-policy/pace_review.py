"""Offline cross-fit, one-alarm-or-abstain stopping rule. Standard library only."""
import argparse
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import accumulate, groupby
from pathlib import Path
from statistics import median, mean

def frac(x):
    """Float is for the final 12-decimal serialisation only; comparison arithmetic is exact."""
    return round(float(x), 12) if x is not None else None

def cat(n, k):
    """Classify a single first alarm by remaining marked clicks, with an explicit abstention."""
    return 'abstain' if k is None else 'advance' if n - k in (1, 2) else 'terminal' if k == n else 'early'

def traces(calls):
    """Precompute observable prefixes: at click k use gaps 3–7 for pace and only gaps 1 through k−2 for elapsed time. The current gap is excluded. The known final length and W01 alarm are for training/scoring, not prediction."""
    traces = []
    for d, gs, _ in calls:
        n = len(gs) + 1
        alarm = next((k for k in range(9, n + 1) if gs[k - 2] >= 0.1), None)
        ns = tuple((round(g * 1000000000) for g in gs))
        elapsed = tuple(accumulate(ns, initial=0))
        p = median(ns[2:7])
        traces.append((d, n, alarm, tuple(((k, p, elapsed[k - 2]) for k in range(9, n + 1)))))
    return traces

def near(cands, p, e):
    """Summarise one training date. Up to three closest observations inside the stated radius contribute; all observations tied at the last neighbour split the available slots."""
    scored = []
    for pp, ee, v in cands:
        dt = abs(ee - e)
        dp = abs(pp - p)
        if dp <= 10000000 and dt <= 100000000:
            scored.append((dt + 4 * dp, v))
    weight = 0
    good = F(0)
    for _, group in groupby(sorted(scored), key=lambda z: z[0]):
        g = list(group)
        q = min(3 - weight, len(g))
        good += F(q * sum((v for _, v in g)), len(g))
        weight += q
        if weight == 3:
            break
    return good / weight if weight else None

def cached(train, queries):
    """Construct per-recording-date sufficient statistics at each queried prefix. Each held date is removed before every estimate; independent_checks.py rebuilds with held groups physically absent as a leakage check."""
    grow = defaultdict(lambda: defaultdict(list))
    for day, n, _, state in train:
        for k, p, e in state:
            grow[k][day].append((p, e, int(n - k in (1, 2))))
    table = {}
    for state in {x for _, _, _, row in queries for x in row}:
        k, p, e = state
        ct = {d: F(sum((v for pp, ee, v in rows)), len(rows)) for d, rows in grow[k].items()}
        rt = {d: v for d, rows in grow[k].items() if (v := near(rows, p, e)) is not None}
        table[state] = [(sum(r.values(), F(0)), len(r), r) for r in (ct, rt)]
    return table

def scorelist(states, scores, hidden):
    """Return count and pace estimates and their training-date support; use count if no pace matches are available. An empty count risk set means no prediction at that click."""
    for state in states:
        vals = []
        for total, n, per in scores[state]:
            for d in hidden:
                if d in per:
                    total -= per[d]
                    n -= 1
            vals.append((total / n if n else None, n))
        (c, nc), (p, np) = vals
        yield (c, p if np else c, nc, np)

def weights(traces):
    """Assign each recording date equal weight and each observation within a date equal weight."""
    days = Counter((r[0] for r in traces))
    return {d: F(1, len(days) * n) for d, n in days.items()}

def calibrate(maxima, target):
    """Only a change in the distribution of training-coda maximum scores can change the population alarm rate. Bracket the target by two attainable rates, retaining the strictest such thresholds; interpolate with an independent, whole-coda coin."""
    rates = defaultdict(F)
    for top, w in maxima:
        if top is not None:
            rates[top] += w
    prev = None
    covered = F(0)
    if target == 0 or not rates:
        return ([(None, F(1))], covered, covered < target)
    for v, m in sorted(rates.items(), reverse=True):
        if covered + m == target:
            return ([(v, F(1))], target, False)
        if covered + m > target:
            f = (target - covered) / m
            return ([(prev, 1 - f), (v, f)], target, False)
        covered += m
        prev = v
    return ([(prev, F(1))], covered, covered < target)

def fold(train, query, base, hidden, history):
    """Fit the alert budget from outer-training W01 alerts and inner leave-date-out predictions. A threshold mixture is drawn before hearing a test coda. Evaluate both policies exactly, never matching test coverage retrospectively."""
    remaining = [r for r in train if r[0] not in hidden]
    ws = weights(remaining)
    target = sum((ws[d] for d, n, a, s in remaining if a is not None), F(0))
    maxima = [[], []]
    if len(ws) >= 2:
        for d, n, a, states in remaining:
            evaluated = list(scorelist(states, base, (*hidden, d)))
            for j in (0, 1):
                top = max((t[j] for t in evaluated if t[j] is not None), default=None)
                maxima[j].append((top, ws[d]))
    cuts = [calibrate(m, target) for m in maxima]
    summary = defaultdict(lambda: {pol: Counter() for pol in ('W01', 'count', 'pace')})
    seen = defaultdict(lambda: Counter())
    for d, n, a, states in query:
        w = summary[d]
        w['W01'][cat(n, a)] += 1
        scored = list(scorelist(states, base, hidden))
        for (c, p, nc, np), state in zip(scored, states):
            seen[d]['reached_positions'] += 1
            seen[d]['no_count_training_date'] += nc == 0
            seen[d]['no_pace_match'] += np == 0
            seen[d]['exactly_one_pace_training_date'] += np == 1
        for j, policy in enumerate(('count', 'pace')):
            for cut, mix in cuts[j][0]:
                idx = next((i for i, t in enumerate(scored) if cut is not None and t[j] is not None and (t[j] >= cut)), None)
                k = None if idx is None else states[idx][0]
                w[policy][cat(n, k)] += mix
                if j == 1 and idx is not None:
                    seen[d]['pace_alert_fallback'] += mix * (scored[idx][3] == 0)
                    seen[d]['pace_alert_one_training_date'] += mix * (scored[idx][3] == 1)

    def cutdesc(x):
        return {'mixture': [[str(a) if a is not None else 'never', str(p)] for a, p in x[0]], 'achieved_train_rate': frac(x[1]), 'shortfall': x[2]}
    history.append({'held': sorted(hidden), 'test_dates': sorted(summary), 'n_training_dates': len(ws), 'target_train_W01_rate': frac(target), 'count': cutdesc(cuts[0]), 'pace': cutdesc(cuts[1])})
    return (summary, seen)

def ev(train, query, grouping):
    """Hold out S01/S02 dates, whole S02 years, or all external S03 dates. Report abstentions, denominator, support and both group and individual-observation aggregates."""
    hist = []
    base = cached(train, train + query)
    ds = {r[0] for r in train}
    if grouping == 'EXTERNAL' and ds & {r[0] for r in query}:
        raise ValueError('external date overlap')
    parts = defaultdict(list)
    for r in query:
        label = r[0][:4] if grouping == 'year' else r[0] if grouping == 'date' else 'external'
        parts[label].append(r)
    bydate = {}
    support = {}
    for label, q in sorted(parts.items()):
        hidden = tuple(sorted((d for d in ds if d[:4] == label))) if grouping == 'year' else (label,) if grouping == 'date' else ()
        s, v = fold(train, q, base, hidden, hist)
        if bydate.keys() & s.keys():
            raise AssertionError
        bydate.update(s)
        support.update(v)
    ns = Counter((r[0] for r in query))
    kinds = ('W01', 'count', 'pace')
    for d in ns:
        for pol in kinds:
            assert sum(bydate[d][pol].values()) == ns[d]

    def metrics(pol, mode):
        if mode == 'date':
            ww = {d: F(1, len(ns) * n) for d, n in ns.items()}
        elif mode == 'year-date':
            years = Counter((d[:4] for d in ns))
            ww = {d: F(1, len(years) * years[d[:4]] * n) for d, n in ns.items()}
        else:
            ww = {d: F(1, sum(ns.values())) for d in ns}
        out = {l: sum((ww[d] * bydate[d][pol][l] for d in ns), F(0)) for l in ('advance', 'terminal', 'early', 'abstain')}
        alert = 1 - out['abstain']
        return {**out, 'alert': alert, 'advance_per_alarm': out['advance'] / alert if alert else None}

    def report(mode):
        return {p: {k: frac(x) for k, x in metrics(p, mode).items()} for p in kinds}
    contrasts = {}
    for pol in ('count', 'pace'):
        diff = [(bydate[d]['W01']['advance'] - bydate[d][pol]['advance']) / F(ns[d]) for d in sorted(ns)]
        drop = [(sum(diff, F(0)) - v) / (len(diff) - 1) for v in diff] if len(ns) > 1 else []
        alarm_delta = metrics('W01', 'date')['alert'] - metrics(pol, 'date')['alert']
        contrasts[pol] = dict(date_advance_delta=frac(mean(diff)), delete_one_date_range=[frac(min(drop)), frac(max(drop))] if drop else [], date_alert_delta=frac(alarm_delta), passes=bool(drop and min(drop) > 0 and (mean(diff) > 0) and (abs(alarm_delta) <= F(1, 10))))
    dates = {d: {'n': n, 'outcome_masses': {p: {l: frac(bydate[d][p][l]) for l in ('advance', 'terminal', 'early', 'abstain')} for p in kinds}, 'support': {k: frac(v) for k, v in sorted(support[d].items())}} for d, n in sorted(ns.items())}
    return {'eligible': sum(ns.values()), 'dates': len(ns), 'equal_date': report('date'), 'equal_year_then_date': report('year-date'), 'micro': report('micro'), 'contrast': contrasts, 'passes_all': all((v['passes'] for v in contrasts.values())), 'by_date': dates, 'folds': hist}
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('closing_path', type=Path)
    a.add_argument('source', choices=['dominica', 'pacific', 'galapagos'])
    a.add_argument('csv', type=Path)
    a.add_argument('--train-on-pacific', type=Path)
    a.add_argument('--years', action='store_true')
    args = a.parse_args()
    expected = '8af7f86cfe541f129b58dc95b31817b41b35272dd76ddb41cc1083a96227d8c7'
    if hashlib.sha256(args.closing_path.read_bytes()).hexdigest() != expected:
        raise ValueError('pinned closing.py digest differs')
    spec = importlib.util.spec_from_file_location('upstream', args.closing_path)
    cl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cl)
    query = traces(cl.calls(args.source, args.csv))
    if args.train_on_pacific:
        if args.source != 'galapagos' or args.years:
            raise ValueError('Only the separate Galapagos rows use Pacific external training')
        train = traces(cl.calls('pacific', args.train_on_pacific))
        group = 'EXTERNAL'
    else:
        if args.source == 'galapagos' or (args.source != 'pacific' and args.years):
            raise ValueError('unsupported group convention')
        train = query
        group = 'year' if args.years else 'date'
    print(json.dumps(ev(train, query, group), sort_keys=True, indent=2))
