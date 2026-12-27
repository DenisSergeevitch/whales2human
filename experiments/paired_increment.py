"""Within-tag ranking replay for paired-increment-plan.md."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from statistics import mean
from typing import NamedTuple
import runpy
import sys

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, window = ctx['q'], ctx['D'], ctx['window']
MODELS = ('primary', 'slowdown', 'subtract', 'current_bonus', 'previous')


def sign(x):
    return (x > 0) - (x < 0)


def stretch(mark):
    return mark.gaps[3] > mark.gaps[2]


def proximity(old, new, limit):
    if old is None:
        return 'wrap'
    if any(a.start >= b.start or a.end > b.start for a, b in zip(old, new)):
        return 'overlap'
    if any(b.start-a.start > limit for a, b in zip(old, new)):
        return 'distant'
    return 'local'


class Case(NamedTuple):
    line: int
    t: int
    previous: bool
    current: bool
    b: float
    c: float
    y: float

    def forecasts(self, bonus):
        slow = sign(self.c)*(D(self.b)-D(self.c))
        bump = bonus*self.previous
        return slow+bump, slow, slow-bump, slow+bonus*self.current, int(self.previous)

    @property
    def loss(self):
        return sign(self.c)*(D(self.c)-D(self.y))


def cohort(tag, links, depth, means=False, dt=0, limit=10):
    old = None
    counts = Counter()
    for a, bmark in sorted(links, key=lambda p: (p[1].start, p[1].line)):
        t = ctx['tick'](bmark)+dt
        h = tuple(window(depth, t-lag, means) for lag in (100, 50, 0))
        assert h == tuple(window(depth[:t+1], t-lag, means) for lag in (100, 50, 0))
        w, b, c = h
        y = window(depth, t+50, means)
        prev = stretch(old[1]) if old else None
        print('link B A_line B_line A_start A_end B_start B_end flags_A_B t w b c y',
              tag, a.line, bmark.line, a.start, a.end, bmark.start, bmark.end,
              stretch(a), stretch(bmark), t, w, b, c, y,
              'prior_A_B', *(m.line for m in old or ()), 'prior_flag', prev)
        if stretch(a) != stretch(bmark):
            status = 'disagree'
        elif None in h:
            status = 'missing_history'
        elif y is None:
            status = 'missing_target'
        elif not b or not c:
            status = 'zero'
        else:
            status = proximity(old, (a, bmark), limit)
            old = a, bmark
        print('status', tag, bmark.line, status)
        counts[status] += 1
        if status == 'local':
            case = Case(bmark.line, t, prev, stretch(bmark), b, c, y)
            print('case', tag, case, 'w', w)
            yield case
    print('cohort', tag, len(links), dict(counts))


def accuracy(delta, outcome):
    return Fraction(1 + sign(delta)*sign(outcome), 2)


def comparisons(tag, cases, separation=50, match=False):
    excluded = Counter()
    for a, b in combinations(cases, 2):
        if sign(a.c) != sign(b.c):
            excluded['direction'] += 1
        elif a.previous == b.previous:
            excluded['flag'] += 1
        elif abs(a.t-b.t) < separation:
            excluded['ticks'] += 1
        elif match and abs(abs(D(a.c))-abs(D(b.c))) > D(.5):
            excluded['magnitude'] += 1
        else:
            x, y = (a, b) if a.previous else (b, a)
            key = tag, x.line, y.line
            yield key, (x, y)
    print('pair_exclusions', tag, dict(excluded))


def gain(scores):
    return scores[0]-scores[1]


def score(pairs, bonus):
    orders = {k: tuple(sign(u-v) for u, v in zip(x.forecasts(bonus), y.forecasts(bonus)))
              for k, (x, y) in pairs.items()}
    changed = sum(o[0] != o[1] for o in orders.values())
    print('ceiling changed total fraction', changed, len(pairs),
          changed/len(pairs) if pairs else None)
    for k, (x, y) in pairs.items():
        delta = x.loss-y.loss
        scores = tuple(accuracy(o, delta) for o in orders[k])
        changed_order = orders[k][0] != orders[k][1]
        print('pair B stretched other', *k, 'delta', delta, 'orders', *orders[k],
              'scores', *scores, 'errors', *(1-s for s in scores),
              'changed', changed_order, 'gain', gain(scores))
        yield k, (scores, changed_order)


def average(rows):
    return tuple(map(mean, zip(*rows)))


def by_date(rows):
    groups = defaultdict(dict)
    for k, v in rows.items():
        groups[k[0][:3]][k] = v
    return groups


def metrics(rows):
    return average(s for s, _ in rows.values())


def summary(label, rows, scores):
    counts = [Counter(k[i] for k in rows) for i in (1, 2)]
    changes = Counter(sign(gain(s)) for s, changed in rows.values() if changed)
    print(label, 'pairs', len(rows), 'distinct_true_false', *map(len, counts),
          'reuse', *(dict(c) for c in counts), 'changed fixes harms neutral',
          sum(changes.values()), changes[1], changes[-1], changes[0],
          'mean', *map(float, scores), 'gain', float(gain(scores)) if scores else None)


def report(rows, tags):
    for tag in tags:
        group = {k:v for k,v in rows.items() if k[0] == tag}
        summary('tag '+tag, group, metrics(group))
    groups = by_date(rows)
    dates = {d: metrics(g) for d, g in groups.items()}
    for d in sorted({tag[:3] for tag in tags}):
        summary('date '+d, groups[d], dates.get(d, ()))
    overall = average(dates.values())
    summary('overall', rows, overall)
    for date in groups:
        kept = {k:v for k,v in rows.items() if k[0][:3] != date}
        summary('omit '+date, kept, average(v for d,v in dates.items() if d != date))
    gains = list(map(gain, dates.values()))
    if gains:
        hits = sum(sum(g*s for g, s in zip(gains, signs)) >= sum(gains)
                   for signs in product((-1, 1), repeat=len(gains)))
        print('date_flips_at_least_observed', hits, 'of', 2**len(gains))
    return overall, dates


def deletions(rows):
    for line in sorted({i for k in rows for i in k[1:]}):
        kept = {k:v for k,v in rows.items() if line not in k[1:]}
        scores = average(metrics(g) for g in by_date(kept).values())
        value = gain(scores) if scores else None
        print('drop B', line, 'pairs', len(kept), 'gain', value)
        yield value


def verdict(rows, overall, dates, checks, drops):
    balanced = sum(all(len({k[i] for k in group}) >= 2 for i in (1, 2))
                   for group in by_date(rows).values())
    if balanced < 2 or len(rows) < 20 or sum(ch for _, ch in rows.values()) < 5:
        return 'insufficient'
    primary, slow, subtract, current, previous = overall
    if primary <= max(slow, subtract):
        return 'retire'
    if (gain(overall) >= Fraction(1, 50) and primary > max(current, previous)
            and all(gain(v) > 0 for v in dates.values())
            and all(v is not None and v > 0 for v in drops)
            and all(len(ds) >= 2 and gain(scores) > 0 for scores, ds in checks)):
        return 'candidate'
    return 'inconclusive'


def later_lines(marks, t):
    return [m.line for m in marks if t < 10*m.start <= t+50]


def replay(calls, data, bonus=.10, clock=.5, separation=50, match=False, **options):
    pairs, local = {}, {}
    for x, y, offset in q['PAIRS']:
        print('tags', x, y)
        links = q['links'](calls[x], calls[y], D(offset), D(clock))
        for tag in (x, y):
            directed = [(b, a) if tag == x else (a, b) for a, b in links
                        if (a if tag == x else b).role == 'B']
            cases = list(cohort(tag, directed, data[tag], **options))
            local.update(((tag, c.line), c) for c in cases)
            pairs.update(comparisons(tag, cases, separation, match))
    rows = dict(score(pairs, D(bonus)))
    scores, dates = report(rows, calls)
    used = {line for _, a, b in rows for line in (a, b)}
    later = Counter()
    for (tag, line), c in local.items():
        print('forecast B line', tag, line, *c.forecasts(D(bonus)), 'loss', c.loss)
        starts = later_lines(calls[tag], c.t)
        print('later B line used count lines', tag, line, line in used, len(starts), *starts)
        later[line in used, c.previous, len(starts)] += 1
    print('local', len(local), 'used', len(used), 'later_histogram_used_flag_count', dict(later))
    return rows, local, scores, dates


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    print('verified ticks', {tag: len(v) for tag, v in data.items()})
    print('score order', *MODELS)
    print('scenario main')
    rows, local, scores, dates = replay(calls, data)
    drops = list(deletions(rows))
    valid = [v for v in drops if v is not None]
    if valid:
        print('deletion range', float(min(valid)), float(max(valid)))
    checks = []
    for opts in (dict(bonus=.05), dict(bonus=.20), dict(means=True), dict(dt=-5), dict(dt=5), dict(clock=.1),
                 dict(limit=5), dict(limit=20), dict(separation=100), dict(match=True)):
        print('scenario', opts)
        pairs, cases, result, groups = replay(calls, data, **opts)
        checks.append((result, groups))
        for label, old, new in [('local', local, cases), ('pairs', rows, pairs)]:
            print(label, 'lost', sorted(old.keys()-new.keys()), 'added', sorted(new.keys()-old.keys()))
        print('changed previous', sorted(k for k in local.keys() & cases.keys()
                                         if local[k].previous != cases[k].previous))
    print('verdict', verdict(rows, scores, dates, checks, drops))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
