"""T-1010. Audit simultaneous separation after scoring. Never feed future A to a model."""
import argparse
import csv
import runpy
from collections import defaultdict
from itertools import product
from pathlib import Path

import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE/'buzz_vertical_retreat.py'))
P = runpy.run_path(str(HERE/'buzz_retreat_pressure.py'))
C = runpy.run_path(str(HERE/'buzz_retreat_coverage.py'))


def geometry(a0, a1, b0, b1):
    gap = abs(b0-a0)
    return abs(b1-a1)-gap, abs(b0-a1)-gap


def classify(r, g, h):
    # Improvement of the gap must require movement by B for this event.
    return int(r and g >= 10 and h < 10)


def stats(r, g, h):
    known = np.isfinite(g) & np.isfinite(h)
    return np.array([len(r), r.sum(), known.sum(), (r & known).sum(),
                     (r & (g >= 10)).sum(), (r & (g <= 0)).sum(),
                     (r & (h >= 10)).sum(), (r & (g >= 10) & (h < 10)).sum(),
                     (~r & (g >= 10)).sum()], dtype=int)


def summarize(rows, label, key='g', passive='h', omit=False):
    for group in [*sorted({r['group'] for r in rows}), '*']:
        sample = [r for r in rows if group == '*' or (r['group'] == group) != omit]
        r = np.array([v['R'] for v in sample], dtype=bool)
        g, h = [np.array([v[k] for v in sample]) for k in (key, passive)]
        tally = stats(r, g, h)
        print(label, group, *tally)
    return tally


def two_times(t, z, s, limit):
    # Bracket both boundaries. An exact vertex needs no interpolation.
    for u in (s, s+60):
        k = np.searchsorted(t, u)
        if k >= len(t) or (t[k] != u and (k == 0 or t[k]-t[k-1] > limit)):
            return None
    return np.interp([s, s+60], t, z)


def norway(folder):
    tags = M['load_tags'](folder, True)
    source = C['checked'](folder/'Appendix-B.pdf', P['SHA256'])
    with pymupdf.open(source) as doc:
        plots = P['panels'](doc, tags, M['LATE'], P['DETAIL'])
    by_row = {(k, r.row): r for k, v in tags.items() for r in v}
    clock = {(k, r.tick): r for k, v in tags.items() for r in v}
    coarse = {k: (np.array([r.tick for r in v])/10, np.array([r.depth for r in v]))
              for k, v in tags.items()}
    with (folder/'cases.csv').open() as f:
        cases = list(csv.DictReader(f))
    results = []
    for case in cases:
        a, b = case['caller'], case['recipient']
        b0, b1 = [by_row[b, int(case[k])] for k in ('decision_row', 'followup_row')]
        cue = by_row[a, int(case['cue_row'])]
        t = b0.tick/10
        s = 1 if b0.depth > clock[a, cue.tick+600].depth else -1
        r = int(s*(b1.depth-b0.depth) >= 10)
        if (b0.tick != int(case['tick']) or b1.tick-b0.tick != 600 or
                r != int(case['retreat']) or cue.mark != int(case['mark'])):
            raise ValueError('Check the original cases.csv first')
        row = dict(group=case['group'], A=a, B=b, cue=cue.row, decision=b0.row,
                   mark=int(cue.mark), R=r, prior=P['movement'](plots, case),
                   p=float(case['p']), updated=float(case['updated_p']))
        bins = [v for v in tags[a] if b0.tick-600 < v.tick < b1.tick]
        row['baseline_A'] = int(sum(
            min(v.tick+600, b1.tick)-max(v.tick, b0.tick)
            for v in bins if v.baseline) == 600)

        def gaps(depth):
            if depth is None:
                return np.nan, np.nan
            return geometry(*depth, b0.depth, b1.depth)

        for shift, suffix in [(0, ''), (-3, '_early'), (3, '_late')]:
            values = (two_times(x, y, t+shift, 6.1) for x, y in plots.get(a, []))
            depths = next((v for v in values if v is not None), None)
            row['g'+suffix], row['h'+suffix] = gaps(depths)
            if not shift:
                # A depth perturbation of 5 m at each end changes g or h by at most 10.
                row['strict'] = classify(r, row['g'], row['h']) if depths is not None else ''
                row['start_side'] = s*(b0.depth-depths[0]) if depths is not None else np.nan
                row['end_side'] = s*(b1.depth-depths[1]) if depths is not None else np.nan
        row['g_minute'], row['h_minute'] = gaps(two_times(*coarse[a], t, 60.001))
        results.append(row)
    if len(results) != 128 or sum(v['R'] for v in results) != 21:
        raise ValueError('Expected the checked 2019 forecasts')
    return results


def scores(rows):
    by_date = defaultdict(list)
    for row in rows:
        by_date[row['group']].append(row)
    def loss(v, y):
        p = np.array([v['p'], v['updated']])
        return -np.log(p if y else 1-p)

    covered, bounds = {}, {}
    for day, sample in by_date.items():
        seen = [v for v in sample if v['strict'] != '']
        for mark in (1, 0):
            part = [v for v in seen if v['mark'] == mark]
            print(day, 'mark', mark, 'covered, R, strict', len(part),
                  sum(v['R'] for v in part), sum(v['strict'] for v in part))
        if seen:
            covered[day] = np.mean([[loss(v, v[k]) for k in ('R', 'strict')]
                                    for v in seen], axis=0).ravel()
        limits = []
        for v in sample:
            options = [v['strict']] if v['strict'] != '' else [0, v['R']]
            gains = [p-q for p, q in (loss(v, y) for y in options)]
            limits.append([min(gains), max(gains)])
        bounds[day] = np.mean(limits, axis=0)
        print('loss and full gain bounds', day, covered.get(day), bounds[day])

    for omit in ['none', *sorted(by_date)]:
        def avg(d):
            return np.mean([x for k, x in d.items() if k != omit], axis=0)
        print('omit', omit, 'covered losses', avg(covered), 'full bounds', avg(bounds))


def allowed(v, strict, perturb, mask):
    if not v['R']:
        return [0]
    if mask and not v['baseline_A']:
        return [0, 1]
    result = set()
    for suffix in ('', '_early', '_late') if perturb else ('',):
        g, h = v['g'+suffix], v['h'+suffix]
        if not np.isfinite(g):
            return [0, 1]
        radius = 10 if perturb else 0
        # Outer bound. g and h share the same A endpoints.
        if g-radius < 10 or (strict and h+radius >= 10):
            result.add(0)
        if g+radius >= 10 and (not strict or h-radius < 10):
            result.add(1)
    return sorted(result)


def challenge(rows):
    groups = sorted({v['group'] for v in rows})
    for strict in (True, False):
        for perturb, mask in [(False, False), (True, False), (True, True)]:
            summary = np.zeros(3)
            lower = upper = 0
            for day in groups:
                sample = [v for v in rows if v['group'] == day]
                for v in sample:
                    options = allowed(v, strict, perturb, mask)
                    lower += min(options)
                    upper += max(options)
                    p, q = v['p'], v['updated']
                    diff = np.log(q/(1-q))-np.log(p/(1-p))
                    # Saved log loss and derivative at zero are affine in the label.
                    saved = [np.log((1-q)/(1-p)) + y*diff for y in options]
                    slope = max((y-p)*diff/M['CUE_WEIGHT'] for y in options)
                    summary += np.array([min(saved), max(saved), slope])/len(sample)/len(groups)
            print('strict, perturb, mask', strict, perturb, mask,
                  'possible count', lower, upper, 'gain bounds, max slope', summary)


def given_count(rows):
    # Coefficient k in the product of (1 + odds_i z) sums all k-subset weights.
    for perturb in (False, True):
        bounds = []
        for day in sorted({v['group'] for v in rows}):
            sample = [v for v in rows if v['group'] == day]
            opts = [allowed(v, True, perturb, False) for v in sample]
            odds = np.array([[v[k]/(1-v[k]) for k in ('p', 'updated')] for v in sample])
            coeff = np.zeros((1+sum(map(max, opts)), 2))
            coeff[0] = 1
            for pair in odds:
                coeff[1:] += pair*coeff[:-1]
            saved = []
            for y in product(*opts):
                old, new = (np.log(coeff[sum(y)]) - y @ np.log(odds))/len(y)
                saved.append(old-new)
            bounds.append((min(saved), max(saved)))
        print('conditional on count, perturb', perturb, 'bounds', np.mean(bounds, axis=0))


def check_plots(rows):
    summarize(rows, 'Norway')
    summarize(rows, 'omit', omit=True)
    for suffix in ('_early', '_late', '_minute'):
        summarize(rows, suffix, 'g'+suffix, 'h'+suffix)
    covered = [v for v in rows if v['strict'] != '']
    both = [v for v in covered if np.isfinite(v['g_minute']) and v['R']]
    print('coarse strict disagreements on common R',
          [v['cue'] for v in both if v['strict'] != classify(1, v['g_minute'], v['h_minute'])],
          'out of', len(both))
    for label, fn in [
            ('prior below 3 m', lambda v: v['prior'] < 3),
            ('already', lambda v: v['prior'] >= 3),
            ('prior missing', lambda v: not np.isfinite(v['prior']))]:
        subset = [v for v in covered if fn(v)]
        if subset:
            summarize(subset, label)
    for v in rows:
        if v['R']:
            print('R', v['group'], v['A'], v['cue'], v['B'], v['decision'], v['mark'],
                  *(round(v[k], 2) for k in ('g', 'h', 'g_early', 'g_late', 'g_minute', 'prior',
                                              'start_side', 'end_side')))
    print('R with g <= 0 even allowing 5 m each end', sum(v['R'] and v['g'] <= -10 for v in rows))
    scores(rows)
    challenge(rows)
    given_count(rows)


def dominica(folder):
    main, grids = [], defaultdict(list)
    for a, b, delta, anchors in C['clocks'](folder):
        tracks = {k: C['track'](folder, k) for k in (a, b)}
        for shift in (-1, 0, 1):
            offsets = {a: 0, b: delta+shift}
            for phase in range(60):
                t, z = C['grid'](tracks, offsets, phase)
                cases = list(C['windows'](t, z))
                if not shift and not phase:
                    if sorted(cases) != sorted(C['recount'](t, z)):
                        raise ValueError('Different minute selector')
                data = []
                for x, y, sec, r in cases:
                    i = (sec-int(t[0]))//60
                    g, h = geometry(*z[x][i:i+2], *z[y][i:i+2])
                    data.append((r, g, h))
                    if not shift and not phase:
                        main.append(dict(group=a[:3], A=x, B=y, t=sec, R=r, g=g, h=h,
                                         strict=classify(r, g, h),
                                         inside=int(anchors[0] <= sec-300 and sec+60 <= anchors[1]),
                                         prior_ok=C['motion'](tracks, offsets, [(x, y, sec, r)])[0]))
                r, g, h = np.asarray(data, dtype=float).reshape(-1, 3).T
                grids[shift, phase].append(stats(r.astype(bool), g, h))
    if len(main) != 147 or sum(v['R'] for v in main) != 33:
        raise ValueError('Unexpected Dominica pressure census')
    summarize(main, 'Dominica')
    summarize(main, 'omit', omit=True)
    for criterion in ('inside', 'prior_ok'):
        summarize([v for v in main if v[criterion]], criterion)
    for shift in (-1, 0, 1):
        m = np.stack([np.sum(grids[shift, phase], axis=0) for phase in range(60)])
        print('shift', shift, 'phase zero', m[0], 'min', m.min(0), 'max', m.max(0))
        ratio = m[:, 7]/m[:, 1]
        print('strict/R range', ratio.min(), ratio.max(), 'majority grids', sum(ratio > .5))
    return main


def save(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    print('Columns: n, R, covered, covered R, R widening, R nonincrease, R passive, strict, widening without R')
    save(args.folder/'gap-dominica.csv', dominica(args.folder))
    test = norway(args.folder)
    check_plots(test)
    save(args.folder/'gap-norway.csv', test)
