"""Exploratory replay of paired-crossing-plan.md. Dates are 2015 day numbers."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D = ctx['q'], ctx['D']
models = ('base', 'cue', 'always', 'opposite', 'rotation')
names = models + tuple('early_'+n for n in models)


def history(data, t, means):
    return tuple(ctx['window'](data, t-i, means) for i in (100, 50, 0))


def forecast(w, b, c, flag, rotated, step):
    def schedule(previous, current):
        base = 40 if abs(current) < .5 or previous*current < 0 else 10
        return tuple(F(base+step*f, 100) for f in (False, flag, True, not flag, rotated))
    return schedule(b, c) + schedule(w, b)


def freeze(calls, data, dt=0, means=False, limit=.5, step=10):
    groups, losses = defaultdict(list), Counter()
    for x, y, offset in q['PAIRS']:
        print('tags', x, y)
        for u, v in q['links'](calls[x], calls[y], D(offset), D(limit)):
            if u.role != 'A':
                u, v, x_tag, tag = v, u, y, x
            else:
                x_tag, tag = x, y
            key = x_tag, u.line, tag, v.line
            flag, other = (m.gaps[-1] > m.gaps[-2] for m in (u, v))
            t = ctx['tick'](v)+dt
            h = history(data[tag], t, means)
            reason = ('disagree' if flag != other else 'history' if None in h else
                      'zero_b' if not h[1] else 'zero_c' if not h[2] else None)
            if reason:
                losses[tag, reason, flag, other] += 1
                print('excluded', key, reason, flag, other, t, h)
            else:
                groups[tag].append((v.start, v.line, key, u.start, v.end, t, h, flag))
    print('exclusions B reason A_flag B_flag', dict(losses))
    issues = {}
    for tag, group in groups.items():
        group.sort()
        for i, (start, _, key, a_start, end, t, h, flag) in enumerate(group):
            rotated = group[i-1][-1]
            p = forecast(*h, flag, rotated, step)
            short = history(data[tag][:t+1], t, means)
            assert short == h and forecast(*short, flag, rotated, step) == p
            issues[key] = a_start, start, end, t, h, flag, rotated, p
    print('truncated histories checked', len(issues))
    return issues


class Row(NamedTuple):
    date: str
    flag: bool
    event: bool
    early: bool
    pred: tuple
    errors: tuple


def reversal(c, y, minimum):
    return c*y < 0 and abs(y) >= minimum


def score(issues, calls, data, means=False, minimum=0):
    rows, missing, later = {}, Counter(), Counter()
    print('case A A_line B B_line A_start B_start B_end t flag rotated w b c',
          *('p_'+n for n in names), 'y event early_event', *('err_'+n for n in names),
          'later_B_lines_and_starts')
    for key, (a, start, end, t, h, flag, rotated, p) in issues.items():
        tag = key[2]
        y = ctx['window'](data[tag], t+50, means)
        if y is None:
            missing[tag, flag] += 1
            print('missing_y', key, t, flag, h, *map(float, p))
            continue
        _, b, c = h
        event, early = reversal(c, y, minimum), reversal(b, c, minimum)
        errors = tuple((v-int(event if i < 5 else early))**2 for i, v in enumerate(p))
        rows[key] = Row(tag[:3], flag, event, early, p, errors)
        marks = [(m.line, str(m.start)) for m in calls[tag] if t < 10*m.start <= t+50]
        later[flag, bool(marks)] += 1
        print('case', *key, a, start, end, t, flag, rotated, *h, *map(float, p),
              y, event, early, *map(float, errors), marks)
    print('missing_y B flag', dict(missing), 'later flag present', dict(later))
    return rows


def average(values):
    return tuple(sum(col)/len(col) for col in zip(*values))


def gain(e):
    return e[0]-e[1]


def report(rows):
    dates = defaultdict(list)
    for r in rows:
        dates[r.date].append(r)
    daily = {d: average(r.errors for r in group) for d, group in dates.items()}
    print('errors', *names, 'gain early_gain')

    def show(label, e):
        print(label, *map(float, e), float(gain(e)), float(gain(e[5:])))

    for d, group in [*dates.items(), ('pooled', rows)]:
        for i in (0, 5):
            cells, wins = Counter(), Counter()
            for r in group:
                cells[r.flag, float(r.pred[i]), r.early if i else r.event] += 1
                g = gain(r.errors[i:])
                wins['win' if g > 0 else 'loss' if g < 0 else 'tie'] += 1
            print(d, models[1] if not i else 'early', len(group), 'flag risk event',
                  dict(cells), dict(wins))
        show(d, average(r.errors for r in group))
    for d in daily:
        if len(daily) > 1:
            show('omit '+d, average(e for date, e in daily.items() if date != d))
    overall = average(daily.values())
    show('equal dates', overall)
    gains = list(map(gain, daily.values()))
    hits = sum(sum(s*g for s, g in zip(signs, gains)) >= sum(gains)
               for signs in product((-1, 1), repeat=len(gains)))
    print('one-sided sign flips', hits, 'of', 2**len(gains))
    return overall, gains


def verdict(rows, e, checks):
    if (len({(r.date, r.flag) for r in rows}) != 6 or
            min(sum(r.flag == f for r in rows) for f in (False, True)) < 20):
        return 'insufficient'
    if gain(e) <= 0 or e[1] >= min(e[2:4]):
        return 'retire'
    if (20*gain(e) >= e[0] and gain(e) > gain(e[5:]) and e[1] < e[4]
            and all(g > 0 for g in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    for label, options in [('main', {}), ('means', dict(means=True)), ('t-', dict(dt=-5)),
                           ('t+', dict(dt=5)), ('tight', dict(limit=.1)),
                           ('half', dict(step=5)), ('threshold', {})]:
        print('scenario', label)
        issues = freeze(calls, data, **options)
        rows = score(issues, calls, data, label == 'means', .1 if label == 'threshold' else 0)
        e, daily = report(list(rows.values())) if rows else (None, [])
        if label == 'main':
            original, overall, checks = rows, e, daily
        else:
            print('lost', sorted(original.keys()-rows.keys()), 'added', sorted(rows.keys()-original.keys()))
            checks.append(gain(e) if e else 0)
    print('verdict', verdict(list(original.values()), overall, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
