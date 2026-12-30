"""T-3849. Two retrospective questions in check-plan.md."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rise import DATES, HERE, U, end, fmt, link, trace, verify


def continuing(t, marks):
    boundaries = marks.searchsorted(t+np.array([540, 570, 600])*U)
    counts = []
    for left, right in zip(boundaries, boundaries[1:]):
        gaps = np.diff(marks[left:right])
        counts.append(np.count_nonzero((gaps >= U//4) & (gaps <= 5*U//2)))
    return sum(n >= 10 for n in counts), int(boundaries[0] == boundaries[2])


def after(cases, tags):
    print('Rise without end: date n B_runs both one neither no_marks')
    rows = [c for c in cases if c.rise and not c.row.y]
    for day in ['all', *DATES.values()]:
        group = [c for c in rows if day == 'all' or c.day == day]
        bins, empty = Counter(), 0
        for c in group:
            b, run, m, _ = c.key
            marks = tags[b][run-1].t
            t = marks[marks.searchsorted(marks[0]+m*60*U)]
            n, missed = continuing(t, marks)
            bins[n] += 1
            empty += missed
        print(day, len(group), len({c.key[:2] for c in group}), bins[2], bins[1], bins[0], empty)


def cross_tab(cases):
    # Descriptive tabulation after the checks, no new selection or fitting.
    print('E and R by date: neither rise_only end_only both')
    for date in DATES.values():
        counts = Counter((c.row.y, c.rise) for c in cases if c.day == date)
        print(date, counts[0, 0], counts[0, 1], counts[1, 0], counts[1, 1])
    rows = [c for c in cases if c.rise and not c.row.y]
    print('Rise only without prior step', sum(c.quiet for c in rows),
          'without wide match', sum(not c.row.wide_copy for c in rows))


def predict(cases):
    groups = np.array([c.row.block for c in cases])
    y = np.array([c.rise for c in cases])
    w = end.weights([c.row for c in cases])
    own = np.array([c.row.own+c.b for c in cases])
    recent = np.array([c.row.recent for c in cases])
    older = np.array([c.row.displaced for c in cases])
    models = [own, np.column_stack((own, recent)), np.column_stack((own, older))]
    p = np.empty((len(cases), len(models)))
    for block in np.unique(groups):
        hold = groups == block
        for k, x in enumerate(models):
            p[hold, k] = end.fit(x, y, w, ~hold)[0]
    return {c.key: (c, prob) for c, prob in zip(cases, p, strict=True)}


def score(name, pairs):
    pairs = list(pairs)
    p = np.array([prob for _, prob in pairs])
    y = np.array([c.rise for c, _ in pairs])[:, None]
    w = end.weights([c.row for c, _ in pairs])
    losses = np.average((p-y)**2, weights=w, axis=0)
    print(name, len(y), fmt(losses), f'{losses[0]-losses[1]:+.8f}',
          *np.sum((p >= .5) != y, axis=0))


def run(data):
    verify(HERE/'inputs.sha256', data, 11)
    tags = end.read(data/'clall.txt')
    traces = {tag: trace(data, tag) for tag in tags if tag[:8] in DATES}
    models = {}
    for sign, label in [(0, 'base'), (-1, 'earlier'), (1, 'later')]:
        rows = end.select(tags, sign)
        cases = link(tags, rows, end.forecasts(rows)[0], traces, sign)
        if sign == 0:
            after(cases, tags)
            cross_tab(cases)
        models[label] = predict(cases)
    base = models['base']
    print('sample n Own +recent +older saving_vs_Own misses(3)')
    score('all', base.values())
    for d in DATES.values():
        score(d, (v for v in base.values() if v[0].day == d))
    for g in sorted({c.row.block for c, _ in base.values()}):
        score(g, (v for v in base.values() if v[0].row.block == g))
        score('drop-'+g, (v for v in base.values() if v[0].row.block != g))
    score('no_prior_step', (v for v in base.values() if v[0].quiet))
    score('no_wide_copy', (v for v in base.values() if not v[0].row.wide_copy))
    keys = sorted(set.intersection(*(set(model) for model in models.values())))
    for label, model in models.items():
        score('common-'+label, (model[k] for k in keys))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions on')
    run(Path(sys.argv[1]))
