"""Exploratory replay of paired-recent-plan.md. All displacements in metres."""
from collections import Counter
from itertools import product
from math import ceil, fsum
from pathlib import Path
import runpy
from statistics import mean
import sys

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D, window = ctx['q'], ctx['D'], ctx['window']


def history(A, B, ja, jb, t, means):
    shift = t - jb + 50
    return dict(a=window(A, ja, means), b=window(B, jb, means),
                c=window(B, t, means), pre_a=window(A, ja-shift, means),
                pre_c=window(B, t-shift, means))


def forecasts(a, b, c, pre_a, pre_c, previous, short, cap):
    def step(x, z):
        return x + max(-cap, min(cap, z-x))

    s = step(c, a)
    return dict(c=c, step=s, zero=step(c, 0), own=step(c, b), stale=b,
                stale_step=step(b, a), rotated=step(c, previous),
                short_only=s if short else c, other_only=c if short else s,
                pre_c=pre_c, pre_step=step(pre_c, pre_a))


def freeze(A, B, pairs, dt=0, dj=0, means=False, cap=.10):
    kept = []
    losses = Counter()
    for u, v in sorted(pairs, key=lambda p: (p[1].start, p[1].line)):
        prior = ctx['predecessor'](pairs, u, v)
        t = ctx['tick'](v) + dt
        ja, jb = (ceil(10*(m.start-D('.8'))) - 1 + dj for m in (u, v))
        h = history(A, B, ja, jb, t, means)
        assert h == history(A[:ja+1], B[:t+1], ja, jb, t, means)
        assert h['b'] == window(B[:jb+1], jb, means)
        case = dict(lines=(u.line, v.line), short=bool(prior),
                    prior=tuple(m.line for m in prior) if prior else None,
                    ja=ja, jb=jb, t=t, history=h)
        missing = [k for k, x in h.items() if x is None]
        # Check follow-up coverage only, before rotating eligible calls.
        if t < -1 or t+50 >= len(B) or not ctx["np"].isfinite(B[t+1:t+51]).all():
            missing.append('target')
        if missing:
            losses.update(missing)
            print('loss', case, missing)
        else:
            kept.append(case)
    for i, case in enumerate(kept):
        prev = kept[i-1]
        case['previous_lines'] = prev['lines']
        case['pred'] = forecasts(**case['history'], previous=prev['history']['a'],
                                 short=case['short'], cap=cap)
    print('linked eligible lost missing_windows', len(pairs), len(kept),
          len(pairs)-len(kept), dict(losses))
    return kept


def score(case, B, marks, means):
    t = case['t']
    y = window(B, t+50, means)
    later = [m.line for m in marks if t < 10*m.start <= t+50]
    errors = {k: abs(p-(case['history']['b'] if k.startswith('pre_') else y))
              for k, p in case['pred'].items()}
    print('case', case, 'later_lines', later, 'y', y, 'errors', errors,
          'gain', errors['c']-errors['step'])
    return errors, later


def average(rows):
    return {k: mean(r[k] for r in rows) for k in rows[0]}


def gain(r):
    return r['c'] - r['step']


def report(groups):
    dates = {d: average(rows) for d, rows in groups.items() if rows}
    if not dates:
        print('empty')
        return {}, None
    overall = average(list(dates.values()))
    for d, r in dates.items():
        rest = [v for k, v in dates.items() if k != d]
        print('date', d, len(groups[d]), r, 'gain', gain(r))
        if rest:
            omitted = average(rest)
            print('omit', d, omitted, 'gain', gain(omitted))
    rows = [r for group in groups.values() for r in group]
    for k in overall:
        baseline = 'pre_c' if k.startswith('pre_') else 'c'
        wins = sum(r[k] < r[baseline] for r in rows)
        ties = sum(r[k] == r[baseline] for r in rows)
        print('WTL', k, 'vs', baseline, wins, ties, len(rows)-wins-ties)
    gains = list(map(gain, dates.values()))
    tail = sum(fsum(s*x for s, x in zip(signs, gains)) >= fsum(gains)
               for signs in product((-1, 1), repeat=len(gains)))
    print('overall', len(rows), overall, 'gain', gain(overall),
          'pre_gain', overall['pre_c']-overall['pre_step'],
          'one_sided_tail', tail, '/', 2**len(gains))
    return dates, overall


def verdict(counts, r, checks):
    if len(counts) != 3 or min(counts) < 5:
        return 'insufficient'
    if r['step'] >= min(r['c'], r['zero'], r['own']):
        return 'retire'
    if (gain(r) >= r['c']/20 and gain(r) > r['pre_c']-r['pre_step']
            and r['step'] < min(r['rotated'], r['stale_step'])
            and all(x and gain(x) > 0 for x in checks)):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    print('verified ticks', {tag: len(p) for tag, p in data.items()})
    for name, options in [('main', {}), ('cap', dict(cap=.05)), ('means', dict(means=True)),
                          ('t-', dict(dt=-5)), ('t+', dict(dt=5)), ('j-', dict(dj=-5)),
                          ('j+', dict(dj=5)), ('tight', {})]:
        print('scenario', name, options)
        issues = []
        for x, y, offset in q['PAIRS']:
            print('pair', x, y)
            links = q['links'](calls[x], calls[y], D(offset), D(.1 if name == 'tight' else .5))
            for a, b in ((x, y), (y, x)):
                print('direction', a, b)
                pairs = [(u, v) if a == x else (v, u) for u, v in links]
                directed = [(u, v) for u, v in pairs if u.role == 'A']
                for case in freeze(data[a], data[b], directed, **options):
                    issues.append(dict(A=a, B=b, **case))
        print('cutoffs checked, frozen', len(issues))
        flags = {c['lines']: c['short'] for c in issues}
        if name == 'main':
            original = flags
        print('lost', sorted(original.keys()-flags.keys()), 'added', sorted(flags.keys()-original.keys()),
              'reclassified', sorted(k for k in flags if k in original and flags[k] != original[k]))
        rows = []
        for case in issues:
            b = case['B']
            errors, later = score(case, data[b], calls[b], name == 'means')
            rows.append((b[:3], case['short'], errors, len(later)))
        for flag in (None, True, False):
            subset = [r for r in rows if flag is None or r[1] == flag]
            groups = {x[:3]: [e for d, _, e, _ in subset if d == x[:3]] for x, _, _ in q['PAIRS']}
            print('short', flag, 'counts', {d: len(g) for d, g in groups.items()},
                  'with_later', sum(n > 0 for *_, n in subset), 'later_starts', sum(r[3] for r in subset))
            dates, overall = report(groups)
            if flag is None:
                if name == 'main':
                    counts, primary = [len(g) for g in groups.values()], overall
                    checks = list(dates.values())
                else:
                    checks.append(overall)
    print('verdict', verdict(counts, primary, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
