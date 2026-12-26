"""Exploratory replay of paired-spacing-plan.md on the seven pinned files."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import ceil, fsum
from pathlib import Path
import runpy
import sys

import numpy as np

ctx = runpy.run_path(str(Path(__file__).with_name('paired_context.py')))
q, D = ctx['q'], ctx['D']
MODELS = 'b cue always long_only history proportional rotation pre_b pre_cue'.split()


def sequence(pairs):
    previous = None
    position = 1
    for pair in sorted(pairs, key=lambda p: (p[1].start, p[1].line)):
        gaps = tuple(m.start-old.start for m, old in zip(pair, previous or ()))
        if gaps and min(gaps) > 0 and max(gaps) <= 10 and all(
                old.end <= m.start for old, m in zip(previous, pair)):
            position += 1
            yield pair, position, previous, gaps, max(gaps) <= 5
        else:
            position = 1
            yield pair, position, previous, gaps, None
        previous = pair


@dataclass(frozen=True)
class Case:
    key: tuple
    position: int
    flag: bool
    t: int
    ja: int
    jb: int
    h: tuple
    prior: tuple
    gaps: tuple


def eligible(calls, data, limit=.5, dt=0, dj=0, means=False):
    groups, counts = defaultdict(list), Counter()
    for x, y, offset in q['PAIRS']:
        print('tags', x, y)
        links = q['links'](calls[x], calls[y], D(offset), D(limit))
        for a, b in ((x, y), (y, x)):
            pairs = [(u, v) if a == x else (v, u) for u, v in links]
            A, B = data[a], data[b]
            for (u, v), pos, prior, gaps, flag in sequence(p for p in pairs if p[0].role == 'A'):
                key = a, u.line, b, v.line
                print('link', *key, 'prior_lines', *(m.line for m in prior or ()),
                      'gaps', *gaps, 'A_start_end B_start_end', u.start, u.end, v.start, v.end,
                      'position', pos, 'short', flag)
                if flag is None:
                    counts[b, 'restart'] += 1
                    continue
                t = ctx['tick'](v)+dt
                ja, jb = (ceil(10*(m.start-D('.8')))-1+dj for m in (u, v))
                h = ctx['history'](A, B, ja, jb, means)
                case = Case(key, pos, flag, t, ja, jb, h, tuple(m.line for m in prior), gaps)
                # Screen coverage only. Rotation needs the final scored membership.
                if None in h:
                    status = 'history_loss'
                elif t < -1 or t+50 >= len(B) or not np.isfinite(B[t+1:t+51]).all():
                    status = 'target_loss'
                else:
                    status = 'scored'
                    groups[b, pos].append(case)
                counts[b, flag, status] += 1
                if status != 'scored':
                    print(status, case)
    print('counts B short status', dict(counts), 'linked', sum(counts.values()))
    return groups


def forecast(h, short, rotated, cap):
    a, _, a100, b, _, b100 = h

    def step(x, y):
        return y + max(-cap, min(cap, x-y))

    moved = step(a, b)
    history, proportional = ctx['predictions'](a, b, short, rotated)[:2]
    return (b, moved if short else b, moved, b if short else moved,
            history, proportional, moved if rotated else b,
            b100, step(a100, b100) if short else b100)


def freeze(groups, data, cap, means):
    for group, cases in groups.items():
        mixed = len({c.flag for c in cases}) == 2
        for i, c in enumerate(cases):  # already in B start, line order
            rotated = cases[i-1].flag if mixed else None
            pred = forecast(c.h, c.flag, rotated, cap)
            a, _, b, _ = c.key
            for stop in (c.jb+1, c.t):
                h = ctx['history'](data[a][:c.ja+1], data[b][:stop], c.ja, c.jb, means)
                assert h == c.h and forecast(h, c.flag, rotated, cap) == pred
            yield group, c, rotated, pred


def later(marks, t):
    return [(m.line, str(m.start)) for m in marks if t < 10*m.start <= t+50]


def score(frozen, data, calls, means):
    rows = defaultdict(list)
    print('case A lineA B lineB priorA priorB gapA gapB position short rotated t ja jb a a50 a100 b b50 b100',
          *('pred_'+m for m in MODELS), 'y pre_y', *('err_'+m for m in MODELS))
    for group, c, rotated, pred in frozen:
        y = ctx['window'](data[group[0]], c.t+50, means)
        pre = c.h[4]
        errors = np.abs(np.array(pred) - ([y]*7 + [pre]*2))
        rows[group].append((c.flag, errors))
        print('case', *c.key, *c.prior, *c.gaps, c.position, c.flag, rotated, c.t, c.ja, c.jb,
              *c.h, *pred, y, pre, *errors)
    counts = Counter()
    for group, c, rotated, _ in frozen:
        starts = later(calls[group[0]], c.t)
        print('later', *c.key, 'short', c.flag, 'line_start', starts)
        for subset in (['all', 'mixed'] if rotated is not None else ['all']):
            counts[subset, c.flag, 'cases'] += 1
            counts[subset, c.flag, 'with_later'] += bool(starts)
            counts[subset, c.flag, 'marks'] += len(starts)
    print('later_counts subset short measure', dict(counts))
    return rows


def gain(errors):
    return errors[0]-errors[1]


def summary(label, rows, errors):
    gains = [gain(e) for _, e in rows]
    print(label, len(rows), sum(f for f, _ in rows), sum(not f for f, _ in rows),
          sum(g > 0 for g in gains), gains.count(0), sum(g < 0 for g in gains),
          *errors, gain(errors), gain(errors[-2:]))


def report(rows):
    dates, members = defaultdict(list), defaultdict(list)
    support = Counter()
    print('summary N short long W T L', *MODELS, 'gain pre_gain')
    for (tag, pos), cases in sorted(rows.items()):
        classes = [[e for f, e in cases if f == flag] for flag in (True, False)]
        if not all(classes):
            print('unmixed', tag, pos, 'short long', *map(len, classes))
            continue
        errors = np.mean([np.mean(es, axis=0) for es in classes], axis=0)
        summary(f'group {tag} {pos}', cases, errors)
        day = tag[:3]
        dates[day].append(errors)
        members[day].extend(cases)
        support[day] += 1
    daily = {d: np.mean(es, axis=0) for d, es in dates.items()}
    for d, errors in daily.items():
        summary('date '+d, members[d], errors)
        if len(daily) > 1:
            others = [k for k in daily if k != d]
            summary('omit '+d, [r for k in others for r in members[k]],
                    np.mean([daily[k] for k in others], axis=0))
    cases = [r for group in members.values() for r in group]
    pooled = None
    if daily:
        pooled = np.mean(list(daily.values()), axis=0)
        summary('pooled', cases, pooled)
        gains = list(map(gain, daily.values()))
        hits = sum(fsum(draw) >= fsum(gains) for draw in product(*[(g, -g) for g in gains]))
        print('sign_flips', hits, '/', 2**len(gains))
    return support, len(cases), daily, pooled


def verdict(support, n, daily, pooled, checks):
    if n < 20 or sum(k >= 2 for k in support.values()) < 2:
        return 'insufficient'
    b, cue, always, long_only, history, proportional, rotation, pre_b, pre_cue = pooled
    if cue >= min(b, always, long_only):
        return 'retire'
    if (b-cue >= .05*b and b-cue > pre_b-pre_cue
            and cue < min(history, proportional, rotation)
            and all(e is not None and gain(e) > 0 for e in [*daily.values(), *checks])):
        return 'candidate'
    return 'inconclusive'


def main(root):
    calls = ctx['markers'](root)
    data = {tag: ctx['sensors'](root, tag) for tag in calls}
    checks = []
    for name, options in [('main', {}), ('cap05', {}), ('means', dict(means=True)),
                          ('t-', dict(dt=-5)), ('t+', dict(dt=5)), ('j-', dict(dj=-5)),
                          ('j+', dict(dj=5)), ('tight', dict(limit=.1))]:
        print('scenario', name)
        means = name == 'means'
        groups = eligible(calls, data, **options)
        frozen = list(freeze(groups, data, .05 if name == 'cap05' else .10, means))
        print('cutoff checks passed', len(frozen))
        result = report(score(frozen, data, calls, means))
        membership = {(c.key, c.position, c.flag, rotated is not None) for _, c, rotated, _ in frozen}
        if name == 'main':
            primary, original = result, membership
        else:
            print('lost', sorted(original-membership), 'added', sorted(membership-original))
            checks.append(result[-1])
    print('verdict', verdict(*primary, checks))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
