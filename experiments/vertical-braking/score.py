"""Frozen T01 forecast of speed in the wearer's pre-call travel direction."""
import argparse
import csv
import os
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, takewhile
from pathlib import Path
from runpy import run_path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

INCOMING = Path(__file__).resolve().parents[1] / "incoming"
SOURCE = run_path(str(INCOMING / "score.py"))
DEV, LATER, ridge = (SOURCE[k] for k in ("DEV", "LATER", "ridge"))
D = Decimal


def stream(call):
    gaps = takewhile(lambda x: x > 0, call.gaps[:max(0, call.n-1)])
    return accumulate(gaps, initial=call.t)


@dataclass
class Case:
    call: object
    wearer: str
    x: object
    y: float
    repeat: float
    sign: int
    before: float
    span: float
    earlier: object
    minus: object
    plus: object
    continued: bool
    competing_later: bool


def select(root):
    calls, ids, disputed = SOURCE["calls_by_tag"](root, DEV + LATER)
    cases = []
    for tag in DEV + LATER:
        fs, vals = SOURCE["sensors"](root, tag)
        if tag in LATER:
            deep = np.flatnonzero(vals[:, 0] > 5)
            vals = vals[:deep[-1]+1] if len(deep) else vals[:0]
        depth, pitch = vals[:, 0], vals[:, 2]
        seq = sorted(calls[tag], key=lambda c: (c.t, c.row))
        marks = sorted((u, c.row) for c in seq for u in stream(c))
        times = [u for u, _ in marks]
        role_starts = [[c.t for c in seq if c.other == role and c.row not in disputed]
                       for role in (False, True)]
        rec_starts = defaultdict(list)
        for c in seq:
            if c.row not in disputed:
                rec_starts[c.rec].append(c.t)
        counts = Counter(rows=len(seq), excerpts=len(rec_starts))

        def index(t):
            return int(t * fs)

        def slope(end, length):
            block = depth[index(end-length):index(end)+1]
            steps = np.arange(len(block)) - (len(block)-1)/2
            return np.dot(steps, block) / np.dot(steps, steps) * float(fs)

        def history(t, rec, sensor_shift=D(0)):
            a, q = t+sensor_shift, t+sensor_shift+1
            start, stop = index(a-15), index(q)
            if a < 15 or stop >= len(depth):
                return None
            if not np.isfinite(depth[start:stop+1]).all() or not np.isfinite(pitch[start:stop+1]).all():
                return None
            before = slope(a-D('.1'), 2)
            s = 1 if before >= 0 else -1
            repeat = s * slope(q, 2)
            group = rec_starts[rec]
            count = bisect_left(group, t)
            age = float(t-group[0]) if count else 0.
            x = [s, depth[stop], pitch[stop], repeat, s*slope(q-2, 2),
                 s*slope(q-4, 2), s*slope(q, 8), abs(before),
                 s*(pitch[stop]-pitch[index(q-2)]), s*(pitch[stop]-pitch[index(q-8)]),
                 *SOURCE["past"](role_starts, t), np.log1p(age), np.log1p(count)]
            return x, repeat, s, abs(before)

        def outcome(t, sign, sensor_shift=D(0)):
            q = t+1+sensor_shift
            stop = index(q+5)
            if stop >= len(depth) or not np.isfinite(depth[index(q):stop+1]).all():
                return None
            return sign * slope(q+5, 4)

        def comp(t, row, future=False):
            a, b = ((bisect_right(times, t+1), bisect_right(times, t+6)) if future else
                    (bisect_left(times, t-D('.1')), bisect_right(times, t+1)))
            return any(j != row for _, j in marks[a:b])

        def alternative(t, rec, shift=D(0)):
            h = history(t, rec, shift)
            if h is None or h[3] < .1:
                return None
            y = outcome(t, h[2], shift)
            return None if y is None else (*h, y)

        ready = D('-Infinity')
        for call in seq:
            t, rec = call.t, call.rec
            a, b = call.gaps[:2]
            if not call.other or call.row in disputed:
                counts['wearer_or_disputed'] += 1
                continue
            if call.n < 3 or min(a, b) < D('.015') or a+b > 1:
                counts['prefix'] += 1
                continue
            if comp(t, call.row):
                counts['competition'] += 1
                continue
            h = history(t, rec)
            if h is None:
                counts['history'] += 1
                continue
            x, repeat, s, before = h
            if before < .1:
                counts['slow_before'] += 1
                continue
            if t < ready:
                counts['spacing'] += 1
                continue
            ready = t+6
            y = outcome(t, s)
            if y is None:
                counts['followup'] += 1
                continue
            counts['scored'] += 1
            counts['descent' if s > 0 else 'rise'] += 1
            cases.append(Case(call, ids[tag], x, y, repeat, s, before, float(a+b),
                              alternative(t-8, rec), alternative(t, rec, D('-.1')),
                              alternative(t, rec, D('.1')),
                              any(u > t+1 for u in stream(call)), comp(t, call.row, True)))

        # Reconstruct every scored issue with a prefix-only view of both streams.
        for case in (c for c in cases if c.call.tag == tag):
            c = case.call
            truncated = [(u, p.row) for p in seq if p.t <= c.t+1
                         for u in takewhile(lambda time: time <= c.t+1, stream(p))]
            assert not any(row != c.row and u >= c.t-D('.1') for u, row in truncated)
            prior_by_role = [[p.t for p in seq if p.t < c.t and p.row not in disputed
                              and p.other == flag] for flag in (False, True)]
            earlier_rec = [p.t for p in seq if p.t < c.t and p.row not in disputed
                           and p.rec == c.rec]
            assert case.x[-6:-2] == SOURCE['past'](prior_by_role, c.t)
            assert case.x[-2:] == [np.log1p(float(c.t-earlier_rec[0]) if earlier_rec else 0.),
                                  np.log1p(len(earlier_rec))]
        print(tag, dict(counts))
    return cases


def fit(cases, override=None, drop=None, cue_override=None):
    j = range(len(cases)) if override is None else [i for i, c in enumerate(cases)
                                                   if getattr(c, override) is not None]
    group = [cases[i] for i in j if cases[i].call.tag != drop]
    values = [(c.x, c.repeat, c.sign, c.before, c.y) if override is None
              else getattr(c, override) for c in group]
    x = np.asarray([v[0] for v in values])
    repeat = np.asarray([v[1] for v in values])
    y = np.asarray([v[4] for v in values])
    cue = np.log([c.span for c in group]) if cue_override is None else cue_override
    return group, x, y, repeat, cue


def splits(group):
    tags = np.asarray([c.call.tag for c in group])
    ids = np.asarray([c.wearer for c in group])
    dev = np.isin(tags, DEV)
    for tag in DEV + LATER:
        test = tags == tag
        if np.any(test):
            train = dev & ~test & (ids != ids[test][0])
            if np.any(train):
                yield tag, train, test


def predictions(group, x, y, cue, history=True):
    pred = np.full((2, len(group)), np.nan)
    for _, train, test in splits(group):
        if history:
            pred[0, test] = ridge(x, y, train, test)[0]
        pred[1, test] = ridge(np.column_stack((x, cue)), y, train, test)[0]
    return pred


def losses(group, y, models, panel):
    tags = np.asarray([c.call.tag for c in group])
    return np.asarray([np.mean((models[:, tags == tag] - y[tags == tag])**2, axis=1)
                       for tag in panel if np.any(tags == tag)])


def compare(label, data):
    group, x, y, repeat, cue = data
    pred = predictions(group, x, y, cue)
    result = []
    for panel in (DEV, LATER):
        values = losses(group, y, np.vstack((repeat, pred)), panel).mean(axis=0)
        result.append(values)
        print(label, panel[0], 'repeat/history/sound MSE', *values,
              'percent saved', 100*(values[1]-values[2])/values[1])
    return pred, result


def run(cases, source_csv, out):
    group, x, y, repeat, cue = fit(cases)
    pred, result = compare('primary', (group, x, y, repeat, cue))
    earlier = np.array([c.call.tag in DEV for c in group])
    beta = ridge(np.column_stack((x, cue)), y, earlier, earlier)[1]
    print('earlier slope', beta)
    support = {}
    for tag in DEV + LATER:
        ix = [j for j, c in enumerate(group) if c.call.tag == tag]
        if not ix:
            continue
        span = np.ptp([group[i].span for i in ix])
        support[tag] = len(ix) >= 5 and span >= .05
        print('date', tag, 'n/span spread/support', len(ix), span, support[tag],
              'repeat/history/sound MSE', *np.mean((np.vstack((repeat, pred))[:, ix]-y[ix])**2, axis=1))
    print('support overall and dates earlier/later', len(group),
          sum(support.get(t, False) for t in DEV), sum(support.get(t, False) for t in LATER))
    for panel in (DEV, LATER):
        omit = []
        for tag in panel:
            g, tx, ty, _, tc = fit(cases, drop=tag)
            m = losses(g, ty, predictions(g, tx, ty, tc), panel).mean(axis=0)
            omit.append(m[0]-m[1])
            print('delete', tag, 'savings', omit[-1])
        se = np.sqrt((len(omit)-1)*np.var(omit))
        print('jackknife', panel[0], min(omit), max(omit), se)

    by_rec = defaultdict(list)
    for i, c in enumerate(group):
        if earlier[i]:
            by_rec[c.call.tag, c.call.rec].append(i)
    varying = {key[0] for key, ix in by_rec.items() if len(ix) > 1 and np.ptp(cue[ix]) > 0}
    rng = np.random.default_rng(13853)
    above = 0
    for _ in range(999):
        moved = cue.copy()
        for key in sorted(by_rec):
            ix = by_rec[key]
            moved[ix] = np.roll(cue[ix], rng.integers(len(ix)))
        shifted = predictions(group, x, y, moved, history=False)
        loss = losses(group, y, shifted[1:], DEV).mean()
        above += loss <= result[0][2] + 1e-12
    print('rotation varying dates and tail', len(varying), (above+1)/1000)

    common = [c for c in group if c.earlier is not None]
    compare('real matched to before', fit(common))
    compare('before', fit(common, 'earlier'))
    for variant in ('minus', 'plus'):
        compare(variant, fit(cases, variant))

    gains = (pred[0]-y)**2 - (pred[1]-y)**2
    no_brake = np.asarray([c.repeat >= c.before-.03 for c in group])
    for label, subset in [('not already braking', no_brake), ('rising', np.asarray([c.sign < 0 for c in group])),
                          ('descending', np.asarray([c.sign > 0 for c in group]))]:
        for panel in (DEV, LATER):
            g = [c for c, keep in zip(group, subset) if keep]
            m = losses(g, y[subset], pred[:, subset], panel)
            print(label, panel[0], sum(subset[i] and c.call.tag in panel for i, c in enumerate(group)),
                  'MSE', *m.mean(axis=0))
    for panel in (DEV, LATER):
        subset = sorted((c for c in group if c.call.tag in panel), key=lambda c: c.span)
        cut = len(subset)//2
        for label, side in (('shorter half', subset[:cut]), ('longer half', subset[cut:])):
            print(panel[0], label, len(side), 'continuing/other after issue',
                  sum(c.continued for c in side), sum(c.competing_later for c in side))

    linked = run_path(str(INCOMING/'audit.py'))['paired']
    link_rows = [{c.call.row: (y[i], *pred[:, i]) for i, c in enumerate(group)
                  if c.call.tag in panel} for panel in (DEV, LATER)]
    linked(source_csv, *link_rows)
    with out.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle, lineterminator='\n')
        writer.writerow(('tag', 'row', 'rec', 'span', 'sign', 'before', 'observed', 'repeat',
                         'history', 'sound', 'gain'))
        for i, c in enumerate(group):
            writer.writerow((c.call.tag, c.call.row, c.call.rec, c.span, c.sign, c.before,
                             y[i], repeat[i], *pred[:, i], gains[i]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    run(select(args.root), args.root/'retag.csv', args.out)
