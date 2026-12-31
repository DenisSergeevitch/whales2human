"""Score frozen click-list forecasts on plotted Gulf depth."""
from collections import Counter
from dataclasses import dataclass
import importlib.util
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GULF = 'sw02_254'
U = 1_000_000


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT/name/'score.py')
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


pace = load('paired-hunt-pace')
plot = load('gulf-warning')


def forecasts(train, test):
    rows = train + test
    hold = np.array([r.block == GULF for r in rows])
    assert hold.sum() == len(test) and hold[len(train):].all()
    y = np.array([r.y for r in rows])
    weights = pace.weights(rows)
    own = np.array([r.own for r in rows])
    both = np.column_stack((own, [r.partner for r in rows]))
    models = [own, both, np.column_stack((both, [r.recent for r in rows])),
              np.column_stack((both, [r.displaced for r in rows]))]
    fits = [pace.fit(x, y, weights, ~hold) for x in models]
    return np.column_stack([p for p, _ in fits]), fits[2][1]


@dataclass
class Case:
    row: pace.Row
    p: np.ndarray
    quiet: bool
    rise: float

    @property
    def key(self):
        return self.row.issue + (self.row.tag_a,)


def window(trace, end, seconds):
    t, z = trace
    i, j = t.searchsorted([end-seconds*U, end])
    if j-i == seconds//3:
        return z[i:j]


def link(tags, traces, rows, preds, shift=0, grid=0):
    flow, out = Counter(), []
    for r, p in zip(rows, preds, strict=True):
        b, run, minute = r.issue
        ts = tags[b][run-1].t
        tick = ts[0]+minute*60*U
        t = ts[ts.searchsorted(tick)]
        assert 0 <= t-tick <= 5*U
        ref = t-grid*U
        past = window(traces[b[-1]], ref, 360)
        sender = window(traces[r.tag_a[-1]], ref-(90+shift)*U, 360)
        future = window(traces[b[-1]], ref+600*U, 600)
        reason = ('B' if past is None else 'A' if sender is None else
                  'future' if future is None else 'graded')
        flow[reason] += 1
        if reason == 'graded':
            quiet = np.diff(np.median(past.reshape(6, 20), axis=1)).min() > -20
            change = np.median(past[-10:])-np.median(future[-20:].reshape(2, 10), axis=1)
            out.append(Case(r, p, quiet, change.min()))
    print('coverage', shift, grid, sorted(flow.items()))
    assert len({c.key for c in out}) == len(out)
    return out


def losses(cases, threshold=100):
    target = np.array([c.rise >= threshold if threshold else c.row.y for c in cases])
    pred = np.stack([c.p for c in cases])
    loss = np.average((pred-target[:, None])**2, axis=0, weights=pace.weights([c.row for c in cases]))
    return loss, target


def report(label, cases, threshold=100):
    if not cases:
        print(label, 'empty')
        return
    loss, y = losses(cases, threshold)
    issues = {c.row.issue for c in cases}
    positives = {c.row.issue for c, v in zip(cases, y) if v}
    print(label, len(cases), len(issues), int(y.sum()), len(positives),
          *(f'{x:.8f}' for x in loss), 'percent %.5f' % pace.gain(loss),
          'errors', *((np.stack([c.p for c in cases]) >= .5) != y[:, None]).sum(axis=0))


def detail(cases, tags):
    issues = {c.row.issue: (c.row.y, int(c.rise >= 100)) for c in cases}
    print('end,rise', sorted(Counter(issues.values()).items()))
    # Post-plan attribution using the original issue weights.
    w = pace.weights([c.row for c in cases])
    assert len(issues) == len({(c.row.issue, c.row.y, c.rise) for c in cases})
    total = 0
    for pair in sorted(set(issues.values())):
        ix = [i for i, c in enumerate(cases) if issues[c.row.issue] == pair]
        sample = [cases[i] for i in ix]
        gain = sum(w[i]*((cases[i].p[1]-pair[1])**2-(cases[i].p[2]-pair[1])**2)
                   for i in ix)
        total += gain
        print('contribution', pair, len(sample), '%.9f' % gain)
    loss, _ = losses(cases)
    assert np.isclose(total, loss[1]-loss[2])
    discordant = [key for key, pair in issues.items() if pair == (0, 1)]
    last = 0
    for b, k, minute in discordant:
        ts = tags[b][k-1].t
        t = ts[ts.searchsorted(ts[0]+minute*60*U)]
        last += int(ts.searchsorted(t+600*U) > ts.searchsorted(t+540*U))
    print('rise only, runs, final minute with mark', len(discordant),
          len({key[:2] for key in discordant}), last)
    for suffix in 'abc':
        report('B'+suffix, [c for c in cases if c.row.issue[0][-1] == suffix])
        report('omitB'+suffix, [c for c in cases if c.row.issue[0][-1] != suffix])
    for b, k in sorted({c.row.issue[:2] for c in cases}):
        report(f'omit{b[-1]}{k}', [c for c in cases if c.row.issue[:2] != (b, k)])
    for pair in ((0, 1), (1, 0), (1, 1), (0, 0)):
        options = [c for c in cases if issues[c.row.issue] == pair]
        if options:
            c = max(options, key=lambda c: abs(c.p[2]-c.p[1]))
            print('example', pair, *c.key, 'rise %.1f' % c.rise,
                  'both %.4f recent %.4f' % tuple(c.p[1:3]))


def main(table, pdf):
    tags = pace.read(table)
    _, dots, _ = plot.read(table, pdf)
    traces = {k: (np.array(sorted(v))*U, np.array([v[t] for t in sorted(v)]))
              for k, v in dots.items()}
    rows = pace.select(tags)
    assert len(rows) == 777 and len({r.issue for r in rows}) == 708
    train = [r for r in rows if r.block != GULF]
    test = [r for r in rows if r.block == GULF]
    pred, slope = forecasts(train, test)
    print('training', len(train), len({r.block for r in train}), 'test', len(test),
          'slope %.8f' % slope)
    original = pace.forecasts(rows)[0]
    assert np.allclose(pred, original[[r.block == GULF for r in rows]], atol=1e-10, rtol=0)
    cases = link(tags, traces, test, pred)
    print('pairs issues positives positive_issues own both recent earlier')
    report('rise', cases)
    report('ending', cases, 0)
    report('quiet', [c for c in cases if c.quiet])
    report('without_b', [c for c in cases if all(x[-1] != 'b' for x in (c.row.issue[0], c.row.tag_a))])
    report('wide_copy_removed', [c for c in cases if not c.row.wide_copy])
    detail(cases, tags)
    for level in (80, 120):
        report(f'rise{level}', cases, level)
    panels = [cases]
    for sign in (-1, 1):
        report(f'grid{60*sign}', link(tags, traces, test, pred, grid=60*sign))
        changed = [r for r in pace.select(tags, sign) if r.block == GULF]
        p, coef = forecasts(train, changed)
        assert np.isclose(coef, slope)
        panel = link(tags, traces, changed, p, shift=60*sign)
        report(f'A{60*sign}', panel)
        panels.append(panel)
    common = set.intersection(*[{c.key for c in group} for group in panels])
    for group, shift in zip(panels, (0, -60, 60)):
        report(f'common{shift}', [c for c in group if c.key in common])


if __name__ == '__main__':
    main(*sys.argv[1:])
