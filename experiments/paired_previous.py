"""Exploratory replay of paired-previous-plan.md. Redirect stdout for the audit."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, window = ctx['q'], ctx['D'], ctx['window']
MODELS = ('base', 'current', 'cyclic', 'local', 'local_current', 'primary')
KINDS = ('wrap', 'overlap', 'distant', 'local')


class Case(NamedTuple):
    tag: str
    a: object
    b: object
    t: int
    h: tuple
    flag: bool
    kind: str = 'wrap'
    previous: bool = False

    @property
    def date(self):
        return self.tag[:3]


def ordered(rows, limit):
    rows = sorted(rows, key=lambda r: (r.b.start, r.b.line))
    for i, r in enumerate(rows):
        old = rows[i-1]
        clocks = ((old.a, r.a), (old.b, r.b))
        kind = 'wrap'
        if i:
            if any(x.start >= y.start or x.end > y.start for x, y in clocks):
                kind = 'overlap'
            elif any(y.start-x.start > limit for x, y in clocks):
                kind = 'distant'
            else:
                kind = 'local'
        print('predecessor B line old_A old_B gaps_A_B', r.tag, r.b.line,
              old.a.line, old.b.line, *(y.start-x.start for x, y in clocks), kind)
        yield r._replace(kind=kind, previous=old.flag)


def cohort(calls, data, means=False, dt=0, clock=.5, limit=10):
    for x, y, offset in q['PAIRS']:
        print('pair', x, y, offset)
        links = q['links'](calls[x], calls[y], D(offset), D(clock))
        for caller, tag in ((x, y), (y, x)):
            rows, lost = [], Counter()
            depth = data[tag]
            for u, v in links:
                a, b = (u, v) if caller == x else (v, u)
                if a.role != 'A':
                    continue
                t = ctx['tick'](b)+dt
                flags = [m.gaps[3] > m.gaps[2] for m in (a, b)]
                h = tuple(window(depth[:k+1], k, means) for k in (t-100, t-50, t))
                future = window(depth, t+50, means)
                if flags[0] != flags[1]:
                    reason = 'discordant'
                elif None in h:
                    reason = 'history'
                elif future is None:
                    reason = 'followup'
                elif not h[1] or not h[2]:
                    reason = 'zero'
                else:
                    rows.append(Case(tag, a, b, t, h+(future,), flags[0]))
                    continue
                lost[reason] += 1
                print('excluded A B lines t flags history y reason', caller, tag,
                      a.line, b.line, t, flags, h, future, reason)
            print('B eligible excluded', tag, len(rows), dict(lost))
            yield from ordered(rows, limit)


def features(r, earlier):
    b, c = r.h[:2] if earlier else r.h[1:3]
    return abs(c) < .5 or b*c < 0, r.flag, r.previous, r.kind == 'local'


def event(r, earlier):
    c, y = r.h[1:3] if earlier else r.h[2:4]
    return c*y < 0


def predict(train, key, weight):
    risk, flag, previous, local = key
    pool = [(k, e) for k, e in train if k[0] == risk]

    def cell(match):
        events = [e for k, e in pool if match(k)]
        return sum(events), len(events)

    cells = [cell(lambda k: True), cell(lambda k: k[1] == flag),
             cell(lambda k: k[2] == previous)]
    cells += ([cell(lambda k: k[3]), cell(lambda k: k[3] and k[1] == flag),
               cell(lambda k: k[3] and k[2] == previous)] if local else [(0, 0)]*3)
    s, n = cells[0]
    p = F(2*s+1, 2*n+2)
    return [p]+[(r+weight*p)/(m+weight) for r, m in cells[1:]], cells


def later(r, marks):
    return [(m.line, str(m.start)) for m in marks if r.t < 10*m.start <= r.t+50]


def average(vectors):
    return tuple(sum(col, F())/len(col) for col in zip(*vectors))


def report(label, groups):
    scores = average(groups)
    gains = [v[0]-v[5] for v in groups]
    flips = sum(sum(x*s for x, s in zip(gains, signs)) >= sum(gains)
                for signs in product((-1, 1), repeat=len(groups)))
    assert sum(scores[6:]) == scores[1]-scores[2]
    print(label, 'Brier', *map(float, scores[:6]), 'gain', float(scores[0]-scores[5]),
          'current_minus_cyclic', float(scores[1]-scores[2]), 'parts', *map(float, scores[6:]),
          'sign_flip', F(flips, 2**len(groups)))
    return scores


def score(rows, calls, weight, earlier=False):
    print('target', 'earlier' if earlier else 'future', 'models', *MODELS, 'parts', *KINDS)
    dates = {}
    for date in sorted({r.date for r in rows}):
        train = [(features(r, earlier), event(r, earlier)) for r in rows if r.date != date]
        vectors, wins, counts = [], Counter(), Counter()
        for r in rows:
            if r.date != date:
                continue
            prefix = r.h[:2 if earlier else 3]
            key = features(r._replace(h=prefix), earlier)
            pred, cells = predict(train, key, weight)
            changed = r._replace(h=prefix+(prefix[-1] if event(r, earlier) else -prefix[-1],))
            assert event(changed, earlier) != event(r, earlier)
            assert predict(train, features(changed, earlier), weight)[0] == pred
            actual = event(r, earlier)
            loss = [(p-actual)**2 for p in pred]
            vectors.append(loss+[(loss[1]-loss[2])*(r.kind == k) for k in KINDS])
            if r.kind == 'local':
                wins['win' if loss[5] < loss[0] else 'tie' if loss[5] == loss[0] else 'loss'] += 1
            starts = later(r, calls[r.tag])
            counts.update({'events': actual, 'later_cases': bool(starts), 'starts': len(starts),
                           r.kind: 1})
            print('case B', r.tag, 'A_line_start_end', r.a.line, r.a.start, r.a.end,
                  'B_line_start_end', r.b.line, r.b.start, r.b.end, 't', r.t, r.kind,
                  'flag previous risk', r.flag, r.previous, key[0], 'w b c y', *r.h,
                  'train_events_n', cells, 'forecast', *map(str, pred), 'event', actual,
                  'errors', *map(str, loss), 'later_B_line_start', starts)
        print('date', date, 'n', len(vectors), dict(counts), 'local_vs_base', dict(wins))
        dates[date] = report(date, [average(vectors)])
    overall = report('overall', list(dates.values()))
    for omit in dates:
        report('omit '+omit, [v for d, v in dates.items() if d != omit])
    return overall, dates


def verdict(rows, scores, dates, earlier_gain, reruns):
    local = [r for r in rows if r.kind == 'local']
    flags = Counter(r.previous for r in local)
    days = {r.date for r in local}
    if len(local) < 30 or len(days) < 2 or min(flags[False], flags[True]) < 5:
        return 'insufficient'
    base, current, _, status, same, primary = scores[:6]
    gain = base-primary
    if primary >= min(base, status, same):
        return 'retire'
    if (gain >= base/20 and gain > earlier_gain and primary < current
            and all(dates[d][0] > dates[d][5] for d in days) and all(g > 0 for g in reruns)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    reruns = []
    for name, weight, opts in [('main', 10, {}), ('means', 10, dict(means=True)),
            ('early', 10, dict(dt=-5)), ('late', 10, dict(dt=5)), ('tight', 10, dict(clock=.1)),
            ('light', 2, {}), ('heavy', 50, {}), ('short', 10, dict(limit=5)),
            ('long', 10, dict(limit=20))]:
        print('scenario', name, 'weight', weight, opts)
        rows = list(cohort(calls, data, **opts))
        print('membership', len(rows), Counter((r.kind, r.previous) for r in rows))
        scores, dates = score(rows, calls, weight)
        prior, _ = score(rows, calls, weight, True)
        print('result', name, 'gain', float(scores[0]-scores[5]), 'earlier', float(prior[0]-prior[5]))
        if name == 'main':
            nominal = rows, scores, dates, prior[0]-prior[5]
        else:
            reruns.append(scores[0]-scores[5])
    print('verdict', verdict(*nominal, reruns))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
