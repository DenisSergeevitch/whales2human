"""T-3849. Evaluate a fixed last-click forecast on continuous pressure."""
import csv
import hashlib
import itertools
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
U = 1_000_000
DATES = dict(zip(('sw14_119', 'sw15_061', 'sw15_078', 'sw15_090', 'sw15_091'),
                 ('2014-04-29', '2015-03-02', '2015-03-19', '2015-03-31', '2015-04-01')))


def verify(path, root, n):
    pins = path.read_text().splitlines()
    if len(pins) != n:
        raise ValueError(path)
    for pin in pins:
        sha, name = pin.split()
        with (root/name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != sha:
                raise ValueError(f'Unexpected version of {name}')


verify(HERE/'repo.sha256', ROOT, 4)
sys.path.insert(0, str(HERE.parent/'paired-hunt-pace'))
import score as end  # T-3348. Only after checking the pinned revision.

OFFSETS = {key+s: round(x*U) for key, (suffixes, offsets) in end.CLOCK.items()
           for s, x in zip(suffixes, offsets, strict=True)}


def trace(data, tag, correct=True):
    mat = loadmat(data/'S06'/(tag+'prh10.mat'), variable_names=['fs', 'p'])
    assert mat['fs'].item() == 10
    p = mat['p'].ravel().astype(float)
    time = np.arange(len(p), dtype=np.int64) * 100_000
    on, off = end.LIMITS[tag[-4:]]
    good = (time >= (on+30)*U) & (time < (off-30)*U) & np.isfinite(p)
    with (HERE.parent/'pressure-faults/faults.csv').open() as f:
        for r in csv.DictReader(f):
            if tag == r['tag']:
                left, right = [round(float(r[k])*U) for k in ('start_s', 'end_s')]
                good &= (time < left-U) | (time > right+U)
    if tag == 'sw15_091a' and correct:
        time[time >= 6432*U] += 11_230_000
    return time[good]+OFFSETS[tag], p[good]


def window(series, t, lo, hi):
    times, depths = series
    a, b = times.searchsorted([t+lo*U, t+hi*U])
    if b-a != 10*(hi-lo):
        return None
    return depths[a:b]


def features(h):
    medians = np.median(h.reshape(12, 300), axis=1)
    return [medians[-1], *(medians[:-1]-medians[-1])]


def risen(current, future):
    return int(np.all(np.median(future[-600:].reshape(2, 300), axis=1) <= current-100))


@dataclass
class Check:
    row: end.Row
    b: list
    a: list
    quiet: bool
    rise: int
    fixed: np.ndarray
    fitted: np.ndarray | None = None

    @property
    def key(self):
        return (*self.row.issue, self.row.tag_a)

    @property
    def day(self):
        return DATES[self.key[0][:8]]


def check_parent(rows, forecasts):
    outcome = np.array([r.y for r in rows])
    losses = np.average((forecasts-outcome[:, None])**2, axis=0, weights=end.weights(rows))
    assert (len(rows), len({r.issue for r in rows}), outcome.sum()) == (777, 708, 194)
    assert max(abs(losses-[.096694, .108139, .107229, .108130])) < 1e-6
    print('Original issues 708, pairs 777, endings 194. Losses', fmt(losses))


def link(tags, rows, preds, traces, sign):
    kept, flow = [], Counter()
    for row, pred in zip(rows, preds, strict=True):
        b, run, k = row.issue
        if b not in traces:
            flow['outside'] += 1
            continue
        a = row.tag_a
        train = tags[b][run-1].t
        tick = train[0]+k*60*U
        t = train[train.searchsorted(tick)]
        assert tick <= t <= tick+5*U
        pre = window(traces[b], t, -360, 0)
        sender = window(traces[a], t-(90+3*sign)*U, -360, 0)
        after = window(traces[b], t, 0, 600)
        reason = ('B_history' if pre is None else 'A_history' if sender is None else
                  'follow_up' if after is None else 'scored')
        flow[reason+('+' if row.recent > 0 else '-')] += 1
        if reason == 'scored':
            b0, a0 = features(pre), features(sender)
            quiet = np.min(np.diff(np.median(pre.reshape(6, 600), axis=1))) > -20
            kept.append(Check(row, b0, a0, quiet, risen(b0[0], after), pred))
    assert len(kept) == len({r.key for r in kept})
    print('Selection', sign, len(rows), *[f'{k}={v}' for k, v in sorted(flow.items())])
    return kept


def pressure_fit(cases):
    y = np.array([c.rise for c in cases])
    groups = np.array([c.row.block for c in cases])
    weight = end.weights([c.row for c in cases])
    b = np.array([c.row.own+c.b for c in cases])
    side = np.array([c.row.partner+c.a+[abs(c.b[0]-c.a[0])] for c in cases])
    both = np.column_stack([b, side])
    p = np.empty((len(y), 4))
    for block in np.unique(groups):
        hold = groups == block
        if len(set(y[~hold])) < 2:
            print('Pressure refit unsupported', block)
            return
        for j, x in enumerate([b, both,
                               np.column_stack([both, [c.row.recent for c in cases]]),
                               np.column_stack([both, [c.row.displaced for c in cases]])]):
            p[hold, j] = end.fit(x, y, weight, ~hold)[0]
    for c, pred in zip(cases, p, strict=True):
        c.fitted = pred


def fmt(v):
    return ' '.join(f'{x:.8f}' for x in v)


def arrays(cases, kind):
    fitted = kind == 'fit'
    p = np.array([c.fitted if fitted else c.fixed for c in cases])
    y = np.array([c.row.y if kind == 'end' else c.rise for c in cases])
    return p, y, end.weights([c.row for c in cases])


def report(label, cases, kind='rise', detail=False):
    if not cases or (kind == 'fit' and cases[0].fitted is None):
        print(label, kind, 'unsupported')
        return
    p, y, w = arrays(cases, kind)
    loss = np.average((p-y[:, None])**2, axis=0, weights=w)
    gain = loss[1]-loss[2]
    bad = (p >= .5) != y[:, None]
    print(label, kind, len(y), len({c.key[:2] for c in cases}), int(y.sum()), fmt(loss),
          f'{gain:+.8f}', f'{100*gain/loss[1]:+.3f}%', *bad.sum(axis=0),
          (bad[:, 2] & ~bad[:, 1]).sum(), (~bad[:, 2] & bad[:, 1]).sum())
    if detail:
        delta = (p[:, 1]-y)**2 - (p[:, 2]-y)**2
        group = np.array([c.row.block for c in cases])
        means = [np.average(delta[group == g], weights=w[group == g]) for g in np.unique(group)]
        draws = [np.mean(b) for b in itertools.product(means, repeat=len(means))]
        print('Block gains', fmt(means), 'resamples', len(draws),
              'central 95%', fmt(np.percentile(draws, [2.5, 97.5])))
        for j in (np.argmin(delta), np.argmax(delta)):
            print('Extreme', *cases[j].key, y[j], fmt(p[j]), f'{delta[j]:+.8f}')
    return gain


def identity(cases, change):
    p, e, w = arrays(cases, 'end')
    r = np.array([c.rise for c in cases])
    diff = 2*(p[:, 2]-p[:, 1])*(r-e)
    assert abs(np.average(diff, weights=w)-change) < 1e-12
    print('End rise count gain_change_contribution')
    for i, j in itertools.product(range(2), repeat=2):
        keep = (e == i) & (r == j)
        print(i, j, int(keep.sum()), f'{(w[keep] @ diff[keep])/w.sum():+.8f}')
    print('Change', f'{change:+.8f}', 'rise-positive B runs',
          len({c.key[:2] for c in cases if c.rise}))


def ledger(cases, path):
    with path.open('x', newline='') as f:
        writer = csv.writer(f)
        writer.writerow('B run minute A run_A block recent older quiet wide end rise own both speed old '
                        'p_own p_both p_speed p_old'.split())
        for c in cases:
            row = c.row
            direct = c.fitted if c.fitted is not None else ['']*4
            writer.writerow([*c.key, row.run_a, row.block, row.recent, row.displaced, int(c.quiet),
                             int(row.wide_copy), row.y, c.rise, *c.fixed, *direct])


def describe(cases):
    print('label outcome n runs positives Own Both Recent Displaced gain relative% misses(4) new rescued')
    original = report('all', cases, 'end', True)
    new = report('all', cases, 'rise', True)
    report('all', cases, 'fit', True)
    identity(cases, new-original)
    for day in DATES.values():
        group = [c for c in cases if c.day == day]
        for k in ('end', 'rise', 'fit'):
            report(day, group, k)
    for block in sorted({c.row.block for c in cases}):
        group = [c for c in cases if c.row.block != block]
        for k in ('end', 'rise', 'fit'):
            report('drop-'+block, group, k)
    counts = Counter(c.row.block for c in cases)
    print('Largest block', counts.most_common(1)[0][0], max(counts.values()))
    for name, rule in [('no_prior_step', lambda c: c.quiet),
                       ('no_wide_copy', lambda c: not c.row.wide_copy),
                       ('no_April1', lambda c: c.day != '2015-04-01')]:
        group = [c for c in cases if rule(c)]
        for kind in ('end', 'rise', 'fit'):
            report(name, group, kind)


def compare(panels):
    index = {k: {c.key: c for c in v} for k, v in panels.items()}
    common = sorted(set.intersection(*(set(v) for v in index.values())))
    for k, panel in index.items():
        group = [panel[key] for key in common]
        print('Clock', k, 'total', len(panel), 'common', len(common),
              'changed sign', sum((c.row.recent > 0) != (index['base'][c.key].row.recent > 0)
                                  for c in group), 'changed R',
              sum(c.rise != index['base'][c.key].rise for c in group))
        report(k, group, 'end')
        report(k, group)


def run(data, folder):
    verify(HERE/'inputs.sha256', data, 11)
    if folder.resolve().is_relative_to(ROOT):
        raise ValueError('Use a new private output directory outside the checkout')
    folder.mkdir()
    end.test()
    tags = end.read(data/'clall.txt')
    rows = end.select(tags)
    p = end.forecasts(rows)[0]
    check_parent(rows, p)
    traces = {tag: trace(data, tag) for tag in tags if tag[:8] in DATES}
    base = link(tags, rows, p, traces, 0)
    pressure_fit(base)
    ledger(base, folder/'private.csv')
    describe(base)
    other = dict(traces)
    other['sw15_091a'] = trace(data, 'sw15_091a', False)
    compare({'base': base, 'no_skip': link(tags, rows, p, other, 0)})
    panels = {'base': base}
    for sign, name in [(-1, 'earlier'), (1, 'later')]:
        shifted = end.select(tags, sign)
        panels[name] = link(tags, shifted, end.forecasts(shifted)[0], traces, sign)
    compare(panels)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions on')
    run(*(Path(s) for s in sys.argv[1:]))
