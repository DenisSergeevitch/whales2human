"""T-737 information audit on fixed annotated waits. See plan.md."""
from bisect import bisect_left
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby, product
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments'))
import wearer_join as old

U = old.U
DELAY = U // 4
LARGEST = '2015-03-02'
DATES = {
    '2014-04-16': '106a 106b', '2014-04-24': '114a 114b', '2014-04-29': '119a 119b',
    LARGEST: '061b', '2015-03-19': '078a 078b 078c', '2015-03-26': '085a',
    '2015-03-31': '090a 090b', '2015-04-01': '091a 091b', '2015-04-07': '097a',
    '2015-04-10': '100a 100b', '2016-04-12': '103a', '2016-04-24': '115b',
    '2016-05-12': '133a 133b', '2016-05-13': '134a',
}


def prefix(t, streams):
    """A row contributes its last visible mark only. Return breakpoint and old count."""
    latest = 0
    older = 0
    for marks in streams:
        k = bisect_left(marks, t)
        if k:
            age = t - marks[k-1]
            if age <= 2 * U:
                latest = max(latest, age)
            elif age <= 60 * U:
                older += 1
    return latest, math.log1p(older)


def same_past():
    t = old.ticks('10.5')
    rows = [old.synth_row(2, 'A', 10, gaps, 0) for gaps in ([.2, .2], [.2, .2, .3])]
    end = [old.covariates(t, old.tag_lists([r], set()))[1] for r in rows]
    assert end == [1, 0]
    assert all(prefix(t, [r['clicks']]) == (U // 10, 0) for r in rows)
    print('Synthetic end bit at 10.5, without/with 10.7:', end, 'prefix 250 ms: 0, 0')


@dataclass
class Set:
    date: str
    tag: str
    origin: int
    target: int
    original: list
    strict: list
    ages: list
    older: list
    displaced: list


def cohort(root, screened=False, verbose=True):
    rows = old.load(root, old.manifest())
    dates = old.tag_dates(rows)
    assert dates == {'sw'+tag: d for d, tags in DATES.items() for tag in tags.split()}
    flags = old.flag_duplicates(rows, dates)
    if screened:
        links = ROOT / 'tools/coda-pairs.csv'
        assert sha256(links.read_bytes()).hexdigest() == (
            '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
        with links.open() as f:
            for pair in csv.DictReader(f):
                if pair['table'] == 'S19A':
                    flags.update([int(pair['line']), int(pair['other_line'])])
    waits, why, ctx, censored = old.build(rows, dates, flags)
    if verbose:
        print('rows, recovered clicks, flags, censored by flag:', len(rows),
              sum(len(r['clicks']) for r in rows), len(flags), censored)
        print('candidates', sum(why.values()), {k: why[k] for k in old.REASONS})
    sets = old.risk_sets(waits)
    if not screened:
        assert (len(rows), len(flags), len(waits), len(sets)) == (3933, 457, 1002, 959)
    history = {}
    excluded = 0
    for tag, context in ctx.items():
        group = context['group']
        if screened:
            b = sorted(c for r in group if r['focal'] == 1 for c in r['clicks'])
            good = [r for r in group if r['focal'] != 0 or not old.shared_click(r, b)]
            excluded += len(group) - len(good)
            group = good
        history[tag] = old.tag_lists(group, flags), [r for r in group if r['focal'] == 0]
        if verbose and not screened:
            print('view', dates[tag], tag, 'rows', len(group), 'listed seconds',
                  min(r['start'] for r in group)//U, max(r['last'] for r in group)//U,
                  'flagged', sum(r['line'] in flags for r in group),
                  'waits/events', sum(w['tag'] == tag for w in waits),
                  sum(w['tag'] == tag and w['event'] for w in waits))
    if screened and verbose:
        print('A lines removed from all features for shared clicks:', excluded)
    return waits, sets, history


def design(co, complete_only=False):
    waits, sets, history = co
    # The range search only skips rows having no mark in [t-60,t).
    index = {}
    for tag, (_, rows) in history.items():
        seq = sorted((r['clicks'] for r in rows if r['complete'] or not complete_only),
                     key=lambda c: c[0])
        index[tag] = ([c[0] for c in seq], max((c[-1]-c[0] for c in seq), default=0), seq)
    data = []
    for i, risk, elapsed in sets:
        w = waits[i]
        s = Set(w['date'], w['tag'], w['line'], w['target'], [], [], [], [], [])
        lists, _ = history[w['tag']]
        starts, span, seq = index[w['tag']]
        # The first entry in each set is always the actual event.
        for j in [i] + [v for v in risk if v != i]:
            t = waits[j]['E'] + elapsed
            s.original.append(old.covariates(t, lists))
            s.strict.append(old.covariates(t-1, lists))
            s.displaced.append(old.covariates(t-1-10*U, lists)[0])
            streams = seq[bisect_left(starts, t-60*U-span):bisect_left(starts, t)]
            age, count = prefix(t, streams)
            cut = [x[:bisect_left(x, t)] for x in streams]
            assert prefix(t, cut) == (age, count) == prefix(t, [x+[t] for x in cut] + [[t]])
            # The last diagnostic restricts only which rows supply ends.
            # In every arm the cue uses all A onsets, even if incomplete.
            first = bisect_left(lists['ons'], t-U)
            last = bisect_left(lists['ons'], t)
            assert s.strict[-1][0] == int(first < last)
            s.ages.append(age)
            s.older.append(count)
        data.append(s)
    return data


def matrix(data, mode):
    if mode == 'original':
        return np.array([x for s in data for x in s.original])
    X = np.array([x for s in data for x in s.strict])
    if mode == 'strict':
        return X
    if mode == 'omit':
        return X[:, [0, 3, 4]]
    if mode == 'shift':
        X[:, 0] = [b for s in data for b in s.displaced]
    d = DELAY if mode == 'shift' else mode
    X[:, 1] = [a > d for s in data for a in s.ages]
    X[:, 2] = [c for s in data for c in s.older]
    return X


def fit(X, ix, sizes):
    """Conditional logit with unit L2 penalty. Segmented sums over risk sets."""
    coef = np.zeros(X.shape[1])
    for _ in range(100):
        score = X @ coef
        w = np.exp(score - np.maximum.reduceat(score, ix).repeat(sizes))
        p = w / np.add.reduceat(w, ix).repeat(sizes)
        weighted = p[:, None] * X
        means = np.add.reduceat(weighted, ix, axis=0)
        gradient = (X[ix] - means).sum(0) - coef
        info = X.T @ weighted - means.T @ means + np.eye(len(coef))
        step = np.linalg.solve(info, gradient)
        coef += step
        if np.max(abs(step)) < 1e-10:
            return coef
    raise ArithmeticError('Newton iteration did not converge')


def folds(data, mode):
    sizes = np.array([len(s.ages) for s in data])
    dates = np.array([s.date for s in data])
    X = matrix(data, mode)
    models = {}
    for day in sorted(set(dates)):
        keep = dates != day
        x = X[keep.repeat(sizes)]
        n = sizes[keep]
        ix = np.cumsum(n) - n
        models[day] = fit(x[:, 1:], ix, n), fit(x, ix, n)
    return models


def predict(data, mode, models):
    # Linear scores have columns base and full in that order.
    X = matrix(data, mode)
    pos = 0
    out = []
    for s in data:
        b, f = models[s.date]
        length = len(s.ages)
        x = X[pos:pos+length]
        out.append(np.column_stack((x[:, 1:] @ b, x @ f)))
        pos += length
    return out


def logp(z):
    return z[0] - np.log(np.exp(z).sum(0))


def score(data, mode, models, title):
    scores = np.array([logp(z) for z in predict(data, mode, models)])
    g = scores[:, 1] - scores[:, 0]
    w = data[int(g.argmin())]
    dates = np.array([s.date for s in data])
    per = {d: g[dates == d].mean() for d in sorted(set(dates))}
    print(f'{title:14} base {scores[:,0].mean():+.8f} full {scores[:,1].mean():+.8f} '
          f'gain {g.mean():+.8f} equal-day {np.mean(list(per.values())):+.8f} '
          f'win/tie/loss {sum(g>1e-10)}/{sum(abs(g)<=1e-10)}/{sum(g< -1e-10)} '
          f'worst {w.tag} {w.origin}->{w.target} {min(g):+.8f}')
    if '--cases' in sys.argv and title == 'refit .25':
        print('case tag origin target cue whole_end prefix_end log_base log_full delta')
        for s, p, delta in zip(data, scores, g):
            print('case', s.tag, s.origin, s.target, *s.strict[0][:2], int(s.ages[0] > DELAY),
                  f'{p[0]:+.10f} {p[1]:+.10f} {delta:+.10f}')
    return g


def sweep(data, models):
    """Every transition of a common silence rule. Combine ties before evaluation."""
    z = predict(data, 0, models)
    g = np.array([np.diff(logp(a))[0] for a in z])
    denom = np.array([np.exp(a).sum(0) for a in z])
    transitions = sorted((v, i, j) for i, s in enumerate(data)
                         for j, v in enumerate(s.ages) if 0 < v <= U)
    dates = np.array([s.date for s in data])
    indices = {d: np.flatnonzero(dates == d) for d in sorted(set(dates))}
    indices['all'] = np.arange(len(data))
    totals = {d: float(g[ix].sum()) for d, ix in indices.items()}
    lo = {d: (v, 0) for d, v in totals.items()}
    hi = lo.copy()
    points = 1
    for d, changes in groupby(transitions, key=lambda x: x[0]):
        points += 1
        touched = {'all'}
        for _, i, j in changes:
            day = data[i].date
            b, f = models[day]
            delta = np.array([b[0], f[1]])
            denom[i] += np.exp(z[i][j]) * np.expm1(-delta)
            z[i][j] -= delta
            new = z[i][0, 1] - z[i][0, 0] + math.log(denom[i, 0] / denom[i, 1])
            totals[day] += new - g[i]
            totals['all'] += new - g[i]
            g[i] = new
            touched.add(day)
        for key in touched:
            if totals[key] < lo[key][0]:
                lo[key] = totals[key], d
            if totals[key] > hi[key][0]:
                hi[key] = totals[key], d
    last = predict(data, U, models)
    assert np.max(abs(g - np.array([np.diff(logp(x))[0] for x in last]))) < 1e-10
    print('common thresholds evaluated', points, 'mobile entries', len(transitions))
    return {d: (lo[d][0]/len(ix), lo[d][1], hi[d][0]/len(ix), hi[d][1])
            for d, ix in indices.items()}


def extremes(z0, z1):
    """Bound a single set with independent choices, event fixed inside each ratio."""
    choices = np.stack([z0, z1], axis=1)
    observed = choices[0]
    rest = np.exp(choices[1:])
    ratio = np.exp(choices[:, :, 0] - choices[:, :, 1])
    limits = []
    for op in (np.min, np.max):
        gains = []
        for b, f in observed:
            low, high = ratio.min(), ratio.max()
            for _ in range(60):
                r = (low+high)/2
                residual = math.exp(b) - r*math.exp(f)
                residual += op(rest[:, :, 0] - r*rest[:, :, 1], axis=1).sum()
                if residual > 0:
                    low = r
                else:
                    high = r
            gains.append(f-b+math.log((low+high)/2))
        limits.append(op(gains))
    return limits


def envelope(data, models):
    bounds = []
    checked = 0
    for a, b in zip(predict(data, 0, models), predict(data, U, models)):
        lo, hi = extremes(a, b)
        ix = np.flatnonzero((a != b).any(1))
        if len(ix) <= 8:
            values = []
            z = a.copy()
            for mask in product([0, 1], repeat=len(ix)):
                for i, bit in zip(ix, mask):
                    z[i] = b[i] if bit else a[i]
                values.append(np.diff(logp(z))[0])
            assert max(abs(lo-min(values)), abs(hi-max(values))) < 1e-10
            checked += 1
        bounds.append([lo, hi])
    lo, hi = np.mean(bounds, axis=0)
    print(f'entry-wise gain [{lo:+.8f}, {hi:+.8f}], exhaustive sets {checked}')
    return lo, hi


def changes(data):
    n = sum(len(s.ages) for s in data)
    events = np.cumsum([0] + [len(s.ages) for s in data[:-1]])
    a, b, c = (matrix(data, v) for v in ('original', 'strict', DELAY))
    print('events, risk entries:', len(events), n)
    for name, mask in [('any at cutoff', (a != b).any(1)), ('onset at cutoff', a[:,0] != b[:,0]),
                       ('recent end', b[:,1] != c[:,1]), ('older ends', b[:,2] != c[:,2])]:
        print(name, 'changed events and entries:', mask[events].sum(), mask.sum())
    for flag in (0, 1):
        m = b[events, 0] == flag
        print('strict cue', flag, 'events', m.sum(),
              'recent end 0->1', sum(m & (c[events,1] > b[events,1])),
              '1->0', sum(m & (c[events,1] < b[events,1])))


def analyse(data, full=True):
    changes(data)
    if full:
        old_models = folds(data, 'original')
        original = score(data, 'original', old_models, 'original')
        if len(data) == 959:
            obs = sum(s.original[0][0] for s in data)
            expected = sum(np.mean([x[0] for x in s.original]) for s in data)
            print(f'cue events {obs}, equal-risk expectation {expected:.6f}')
            assert obs == 262 and abs(expected-135.9031) < 1e-4
            assert abs(original.mean()-.06543156) < 1e-7
        score(data, 'strict', folds(data, 'strict'), 'strict')
        score(data, DELAY, old_models, 'test-only .25')
        score(data, 'omit', folds(data, 'omit'), 'no A ends')
        span = sweep(data, old_models)
        low, a, high, b = span['all']
        print(f'common gain [{low:+.8f}, {high:+.8f}] first at {a/U:.16f}, {b/U:.16f} s')
        outer = envelope(data, old_models)
        assert outer[0] <= low+1e-10 and outer[1] >= high-1e-10
    refit = score(data, DELAY, folds(data, DELAY), 'refit .25')
    shift = score(data, 'shift', folds(data, 'shift'), 'shift')
    if full:
        dates = np.array([s.date for s in data])
        print('date n original common_min common_max refit shift')
        for day in sorted(set(dates)):
            m = dates == day
            print(day, m.sum(), *(f'{v:+.7f}' for v in (
                original[m].mean(), span[day][0], span[day][2], refit[m].mean(), shift[m].mean())))
        return min(low, refit.mean(), refit.mean()-shift.mean())


def main(root):
    same_past()
    co = cohort(root)
    data = design(co)
    margin = analyse(data)
    print('\nWithout March 2')
    reduced = analyse([s for s in data if s.date != LARGEST])
    print('\nAdditional duplicate and shared-click screens')
    analyse(design(cohort(root, screened=True)), full=False)
    print('\nPost hoc: supply provisional ends only from rows classified complete')
    print('Incomplete A rows:', sum(not r['complete'] for _, rows in co[2].values() for r in rows))
    restricted = design(co, complete_only=True)
    changes(restricted)
    score(restricted, DELAY, folds(restricted, DELAY), 'complete only')
    gate = min(margin, reduced)
    print('Decision:', 'pass' if gate > 1e-9 else 'fail' if gate < -1e-9 else 'inconclusive')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
