"""Replay paired-calibration-plan.md. Dates are 2015 day-of-year codes."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import sys
from typing import NamedTuple

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
D, quiet = ctx['D'], ctx['q']
DATES = tuple(x[:3] for x, _, _ in quiet['PAIRS'])
MODELS = 'p q pooled fixed raised rotation'.split()


class Case(NamedTuple):
    tag: str
    a: object
    b: object
    t: int
    flag: bool
    history: tuple
    y: float
    rotated: bool = False

    @property
    def date(self):
        return self.tag[:3]

    @property
    def key(self):
        return self.a.line, self.b.line


def rotate(rows):
    ordered = sorted(rows, key=lambda z: (z.b.start, z.b.line))
    return [z._replace(rotated=ordered[i-1].flag) for i, z in enumerate(ordered)]


def cohort(calls, data, dt=0, means=False, limit='.5'):
    rows = []
    for x, y, offset in quiet['PAIRS']:
        print('tags', x, y)
        links = quiet['links'](calls[x], calls[y], D(offset), D(limit))
        for tag in (x, y):
            kept, losses = [], Counter()
            for u, v in links:
                a, b = (u, v) if tag == y else (v, u)
                if b.role != 'B':
                    continue
                flag = b.gaps[3] > b.gaps[2]
                t = ctx['tick'](b)+dt
                depth = data[tag]
                h = tuple(ctx['window'](depth[:t+1], t-k, means) for k in (100, 50, 0))
                target = ctx['window'](depth, t+50, means)
                if flag != (a.gaps[3] > a.gaps[2]):
                    reason = 'disagree'
                elif None in h:
                    reason = 'history'
                elif 0 in h[1:]:
                    reason = 'zero'
                elif target is None:
                    reason = 'followup'
                else:
                    kept.append(Case(tag, a, b, t, flag, h, target))
                    continue
                losses[reason] += 1
                print('exclude', tag, a.line, b.line, reason)
            print('B excluded kept', tag, dict(losses), len(kept))
            rows.extend(rotate(kept))
    return rows


def classify(z, earlier=False, threshold=0):
    b, c, y = z.history if earlier else (*z.history[1:], z.y)
    return abs(c) < .5 or b*c < 0, c*y < 0 and abs(y) >= threshold


def fit(train, weight=10, log=False):
    # (risk, event, flag, rotated) from other dates only.
    cells = {}
    for high, flag in product((False, True), repeat=2):
        group = [z for z in train if z[0] == high]
        n, s = len(group), sum(z[1] for z in group)
        p = F(2*s+1, 2*n+2)
        estimates = []
        for index in (2, 3):
            sub = [z for z in group if z[index] == flag]
            m, r = len(sub), sum(z[1] for z in sub)
            if log:
                print('train column high flag n s m r', index, high, flag, n, s, m, r)
            estimates.append((r+weight*p)/(m+weight))
        cells[high, flag] = p, *estimates
    pooled = F(2*sum(z[1] for z in train)+1, 2*len(train)+2)

    def predict(high, flag, rotated):
        p, q, _ = cells[high, flag]
        fixed = F(4 if high else 1, 10)
        return p, q, pooled, fixed, fixed+F(flag, 10), cells[high, rotated][2]
    return predict


def fold(records, date, weight, log=False):
    predict = fit([r for d, r in records if d != date], weight, log)
    return [predict(h, f, rot) for d, (h, _, f, rot) in records if d == date]


def average(scores):
    return tuple(sum(col)/len(col) for col in zip(*scores))


def gain(score):
    return score[0]-score[1]


def report(label, score):
    print(label, *map(float, score), 'gain', float(gain(score)), 'exact', str(gain(score)))


def later(z, marks):
    return [(m.line, str(m.start)) for m in marks if z.t < 10*m.start <= z.t+50]


def evaluate(rows, calls, earlier=False, weight=10, threshold=0):
    print('earlier', earlier, 'weight', weight, 'threshold', threshold)
    records = [(z.date, (*classify(z, earlier, threshold), z.flag, z.rotated)) for z in rows]
    scores, all_errors, totals = {}, [], Counter()
    for date in DATES:
        print('test', date)
        forecasts = fold(records, date, weight, log=True)
        flipped = [(d, (h, not e, f, r) if d == date else rec)
                   for d, rec in records for h, e, f, r in [rec]]
        assert forecasts == fold(flipped, date, weight)
        errors, counts = [], Counter(dict(win=0, tie=0, loss=0))
        for z, pred in zip((z for z in rows if z.date == date), forecasts, strict=True):
            high, event = classify(z, earlier, threshold)
            loss = tuple((p-event)**2 for p in pred)
            errors.append(loss)
            starts = later(z, calls[z.tag])
            counts['flag'] += z.flag
            counts['event'] += event
            counts['flag_event'] += z.flag and event
            counts['later'] += bool(starts)
            counts['win' if gain(loss) > 0 else 'loss' if gain(loss) < 0 else 'tie'] += 1
            print('case', z.tag, *z.key, z.a.start, z.a.end, z.b.start, z.b.end,
                  z.t, z.flag, z.rotated, *z.history, z.y, high, event,
                  *map(str, pred), *map(str, loss), starts)
        print('counts', date, len(errors), dict(counts))
        totals.update(counts)
        if errors:
            scores[date] = average(errors)
            report(date, scores[date])
            all_errors.extend(errors)
    print('total', len(all_errors), dict(totals))
    if len(scores) != len(DATES):
        return None, scores
    overall = average(list(scores.values()))
    report('equal_dates', overall)
    report('pooled_calls', average(all_errors))
    for omit in scores:
        report('omit_'+omit, average([s for d, s in scores.items() if d != omit]))
    gains = list(map(gain, scores.values()))
    print('flips >= observed', sum(sum(a*b for a, b in zip(signs, gains)) >= sum(gains)
                                   for signs in product((-1, 1), repeat=len(gains))), 'of', 2**len(gains))
    return overall, scores


def verdict(rows, overall, earlier, checks):
    counts = Counter((z.date, z.flag) for z in rows)
    if any(not counts[d, f] for d in DATES for f in (0, 1)) or any(
            sum(counts[d, f] for d in DATES) < 20 for f in (0, 1)):
        return 'insufficient'
    p, q, pooled, fixed, raised, rotation = overall
    if q >= min(p, pooled, rotation):
        return 'retire'
    if (gain(overall) >= p/20 and gain(overall) > gain(earlier)
            and q < min(fixed, raised) and all(s and gain(s) > 0 for s in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    print('case B A_line B_line A_start A_end B_start B_end t flag rotated w b c y high event',
          *MODELS, *('error_'+m for m in MODELS), 'later_lines_starts')
    print('scores', *MODELS, 'train column 2=flag 3=rotated')
    for name, options in [('main', {}), ('means', dict(means=True)), ('early', dict(dt=-5)),
                          ('late', dict(dt=5)), ('tight', dict(limit='.1')),
                          ('light', dict(weight=2)), ('heavy', dict(weight=50)),
                          ('minimum', dict(threshold=.1))]:
        print('scenario', name)
        params = {k: options.pop(k) for k in ('weight', 'threshold') if k in options}
        rows = cohort(calls, data, **options)
        keys = {z.key for z in rows}
        score, dates = evaluate(rows, calls, **params)
        prior, _ = evaluate(rows, calls, earlier=True, **params)
        if name == 'main':
            original, baseline, overall, earlier = rows, keys, score, prior
            checks = list(dates.values())
        else:
            print('lost', sorted(baseline-keys), 'added', sorted(keys-baseline))
            checks.append(score)
    print('verdict', verdict(original, overall, earlier, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
