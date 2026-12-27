"""Replay paired-coast-plan.md on three previously examined dates."""
from collections import Counter
from itertools import product
from math import ceil, fsum
from pathlib import Path
import runpy
from statistics import fmean
import sys
from typing import NamedTuple

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, window = ctx['q'], ctx['D'], ctx['window']
DATES = tuple(x[:3] for x, _, _ in q['PAIRS'])
OFFSETS = (30, 60, 90, 120)
MODELS = ('persist', 'partner', 'always', 'own')


class Forecast(NamedTuple):
    ja: int
    jb: int
    t: int
    a: float
    b: float
    c: float
    flag: bool
    pred: tuple


def forecast(A, B, ja, jb, t, cap, means):
    h = [window(data, k, means) for data, k in ((A, ja), (B, jb), (B, t))]
    if None in h:
        return None
    a, b, c = map(abs, h)

    def brake(prior):
        return c - min(cap, max(0., c-prior))

    return Forecast(ja, jb, t, a, b, c, a < c,
                    (c, brake(a), max(0., c-cap), brake(b)))


def blocked(marks, mark, shift):
    return [m.line for m in marks if mark.start-shift-6 <= m.start <= mark.end-shift+6]


def later(marks, t):
    return [(m.line, str(m.start)) for m in marks if t < 10*m.start <= t+50]


def match(key, u, v, data, calls, *, cap=.10, dt=0, means=False,
          offsets=OFFSETS, agree=False):
    x, _, y, _ = key
    A, B = data[x], data[y]
    ia, ib = (ceil(10*(m.start-D('.8')))-1 for m in (u, v))
    for shift in (0, *offsets):
        ja, jb, t = (k-10*shift for k in (ia, ib, ctx['tick'](v)+dt))
        if shift:
            hits = blocked(calls[x], u, shift), blocked(calls[y], v, shift)
            if any(hits):
                print('reject', *key, shift, 'starts_A_B', *hits)
                continue
        args = ja, jb, t, cap, means
        f = forecast(A, B, *args)
        if f is None:
            print('reject', *key, shift, 'history', ja, jb, t)
        elif shift and agree and f.flag != original.flag:
            print('reject', *key, shift, 'flags', original.flag, f.flag)
        else:
            assert f == forecast(A[:ja+1], B[:t+1], *args)
            if t+50 < len(B) and np.isfinite(B[t+1:t+51]).all():
                if shift:
                    return shift, original, f
                original = f
                continue
            print('reject', *key, shift, 'target', t+50)
        if not shift:
            return None
    return None


class Score(NamedTuple):
    flag: bool
    errors: tuple

    @property
    def gain(self):
        return self.errors[0]-self.errors[1]


def replay(data, calls, limit=.5, **options):
    frozen = {}
    for x, y, offset in q['PAIRS']:
        print('tags', x, y)
        links = q['links'](calls[x], calls[y], D(offset), D(limit))
        for u, v in links:
            a, b = x, y
            if u.role != 'A':
                a, b, u, v = y, x, v, u
            key = a, u.line, b, v.line
            pair = match(key, u, v, data, calls, **options)
            if pair:
                frozen[key] = pair
            else:
                print('unmatched', *key)
    print('cutoffs verified pairs', len(frozen), 'offsets', dict(Counter(p[0] for p in frozen.values())))
    rows = {}
    for key, (shift, call, earlier) in frozen.items():
        b = key[2]
        scores = []
        for seconds, f in ((0, call), (shift, earlier)):
            target = abs(window(data[b], f.t+50, options.get('means', False)))
            s = Score(f.flag, tuple(abs(p-target) for p in f.pred))
            print('case', *key, seconds, *f[:-1], *f.pred, target, *s.errors,
                  s.gain, later(calls[b], f.t))
            scores.append(s)
        rows[key] = (shift, *scores)
    return rows


def average(pairs):
    # Each row is (offset, call score, earlier score).
    return tuple(fmean(values) for values in zip(*(a.errors+b.errors for _, a, b in pairs)))


def contrast(errors):
    return (errors[0]-errors[1]) - (errors[4]-errors[5])


def counts(side):
    return (sum(s.flag for s in side), sum(s.gain > 0 for s in side),
            sum(s.gain == 0 for s in side), sum(s.gain < 0 for s in side))


def report(rows):
    groups = {d: [p for k, p in rows.items() if k[0][:3] == d] for d in DATES}
    dates = {d: average(g) for d, g in groups.items() if g}

    def show(label, keys):
        pairs = [p for d in keys for p in groups[d]]
        errors = tuple(map(fmean, zip(*(dates[d] for d in keys if d in dates))))
        print('summary', label, len(pairs), *(n for i in (1, 2) for n in
              counts([p[i] for p in pairs])), *errors,
              *((errors[0]-errors[1], errors[4]-errors[5], contrast(errors)) if errors else ()))
        return errors

    for d in DATES:
        show(d, [d])
        show('omit_'+d, [other for other in DATES if other != d])
    overall = show('pool', DATES)
    gains = [contrast(e) for e in dates.values()]
    if gains:
        hits = sum(fsum(x*s for x, s in zip(gains, signs)) >= fsum(gains)
                   for signs in product((-1, 1), repeat=len(gains)))
        print('sign flips', hits, '/', 2**len(gains))
    supported = (min(map(len, groups.values())) >= 3 and
                 all(sum(p[i].flag for p in rows.values()) >= 10 for i in (1, 2)))
    return supported, overall, gains


def verdict(supported, errors, dates, checks):
    if not supported:
        return 'insufficient'
    persist, partner, always, own = errors[:4]
    if contrast(errors) <= 0 or partner >= min(persist, always, own):
        return 'retire'
    if persist-partner >= persist/20 and all(g > 0 for g in dates+checks):
        return 'candidate'
    return 'inconclusive'


def status(p):
    return (p[0], *((s.flag, (s.gain > 0)-(s.gain < 0)) for s in p[1:]))


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in ctx['INTERVALS']}
    print('verified ticks', {tag: len(p) for tag, p in data.items()})
    print('case A A_line B B_line earlier_s ja jb t a b c flag', *MODELS, 'target',
          *('err_'+m for m in MODELS), 'gain later_B_line_start')
    print('summary group N call_flag W T L earlier_flag W T L',
          *(side+'_err_'+m for side in ('call', 'earlier') for m in MODELS),
          'call_gain earlier_gain contrast')
    checks = []
    for name, opts in [('main', {}), ('half', dict(cap=.05)), ('means', dict(means=True)),
                       ('t-', dict(dt=-5)), ('t+', dict(dt=5)), ('tight', dict(limit=.1)),
                       ('reverse', dict(offsets=OFFSETS[::-1])), ('agree', dict(agree=True))]:
        print('scenario', name)
        rows = replay(data, calls, **opts)
        result = report(rows)
        if name == 'main':
            original, nominal = rows, result
            continue
        checks.append(contrast(result[1]) if result[1] else 0)
        print('lost', sorted(original.keys()-rows.keys()), 'added', sorted(rows.keys()-original.keys()))
        for k in sorted(original.keys() & rows.keys()):
            if status(original[k]) != status(rows[k]):
                print('changed offset flags signs', *k, status(original[k]), status(rows[k]))
    print('verdict', verdict(*nominal, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
