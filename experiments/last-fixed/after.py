"""T-4279. Refit after ending one S19A view and after reselecting a view."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import last
import resample
import windows

MODES = {last.OLDER: 'older seven', 0: 'first', 6: 'seventh'}


def inventories(path):
    rows = windows.table(path, windows.DOMINICA)
    pairs = windows.table(HERE.parents[1]/'tools'/'coda-pairs.csv', windows.REGISTRY, lf=True)
    links = [(int(r['line']), int(r['other_line'])) for r in pairs if r['table'] == 'S19A']
    assert len(rows) == 3933 and len(links) == 461
    groups = defaultdict(list)
    for i, r in enumerate(rows, 2):
        groups[r['Tag']].append((i, Q(r['TsTo']), Q(r['Focal']) if r['Focal'] else None))
    target, = [k for k, g in groups.items() if sum(x == 1 for _, _, x in g) == 50 and
               Counter(x for _, t, x in g if t >= 30625) == {1: 25, 0: 34}]
    late = {i for i, t, _ in groups[target] if t >= 30625}
    assert len(groups[target]) == 105 and len(late) == 59

    def choose(omit):
        counts = defaultdict(Counter)
        for i, r in enumerate(rows, 2):
            if i not in omit:
                counts[windows.calendar(r)][r['Tag']] += 1
        return {d: min(t, key=lambda a: (-t[a], a)) for d, t in counts.items()}

    orig, new = choose(set()), choose(late)
    assert set(orig) == set(new) and len(orig) == 14
    changed, = [d for d in orig if orig[d] != new[d]]
    assert orig[changed] == target
    for name, survey, omit in [('original', orig, set()), ('end', orig, late), ('choose', new, late)]:
        active = set()
        runs = defaultdict(list)
        for i, r in enumerate(rows, 2):
            d = windows.calendar(r)
            if i in omit or survey[d] != r['Tag'] or not r['Bout'].strip():
                continue
            active.add(i)
            runs[d, r['REC'], r['Bout']].append((float(r['TsTo']), i, r))
        assert not any(i in active and j in active for i, j in links)
        print(name, 'rows, altered-day rows, groups', len(active),
              sum(i in active for i, _, _ in groups[survey[changed]]), len(runs))
        out = []
        for (d, _, _), g in sorted(runs.items()):
            g.sort()
            for j in range(8, len(g)):
                window = [r for _, _, r in g[j-8:j+1]]
                starts = [float(r['TsTo']) for r in window]
                durations = [float(r['Duration']) for r in window]
                bands = [windows.band(r['nClicks']) for r in window]
                if None in bands or min(durations) <= 0:
                    continue
                if any(not (0 < starts[i+1]-starts[i] <= 30) or
                       starts[i]+durations[i] >= starts[-1] for i in range(8)):
                    continue
                # Only day and bands enter this primary forecast.
                out.append(windows.Window(d, tuple(bands[:8]), bands[8], (j-8) % 9, False, False))
        if name == 'original':
            with redirect_stdout(io.StringIO()):
                ref = windows.dominica(path)
            assert [(w.day, w.history, w.goal) for w in ref] == [
                (w.day, w.history, w.goal) for w in out]
        yield out


def rational(data, scores):
    """Check all gain ratios using exact training weights for the held day."""
    by = defaultdict(list)
    for i, w in enumerate(data):
        by[tuple(sorted(Counter(w.history[:7]).items())), w.history[7]].append(i)
    bounds = defaultdict(list)
    accepted = set()

    def check(value, lo, hi):
        assert lo/resample.M-1e-12 <= value <= hi/resample.M+1e-12

    for ids in by.values():
        for test in ids:
            query = data[test]
            ref = [data[i] for i in ids if data[i].day != query.day]
            groups = Counter(w.day for w in ref)
            if len(groups) < 2 or len({w.history for w in ref}) < 2:
                continue
            weights = [Q(1, groups[w.day]) for w in ref]
            target = [int(w.goal == query.goal) for w in ref]
            total = sum(v*t for v, t in zip(weights, target))
            centered = [v*(t-total/len(groups))/(total+Q(1, 2)) for v, t in zip(weights, target)]
            assert sum(centered) == 0

            def change(j, band):
                return sum((v for v, w in zip(centered, ref) if w.history[j] == band), Q(0))

            old = query.history[:7]
            ratio = 1+sum(change(j, b) for j, b in enumerate(old))/7
            low, high = resample.log2_range(ratio)
            check(scores[last.OLDER][test, 0], low, high)
            bounds[query.day].append((low, high))
            accepted.add(test)
            for j in (0, 6):
                # Each of the seven bands appears here with its multiplicity.
                logs = [resample.log2_range(1+change(j, b)) for b in old]
                a, b = logs[j]
                check(scores[j][test, 0], a, b)
                l, h = zip(*logs)
                check(scores[j][test, 1], a-Q(sum(h), 7), b-Q(sum(l), 7))
    for arr in scores.values():
        assert accepted == set(np.flatnonzero(np.isfinite(arr[:, 0])))
    resample.exact(bounds)


def evaluate(data):
    out = {}
    groups = defaultdict(list)
    for i, w in enumerate(data):
        groups[w.day].append(i)
    for mode, name in MODES.items():
        score = last.predictions(data, mode, check=True)
        dates, n, daily = last.describe(name, data, score)
        if mode == last.OLDER:
            capture = io.StringIO()
            with redirect_stdout(capture):
                last.decision(data, dates, n, daily)
            for line in capture.getvalue().splitlines()[:3]:
                print(line)
        g, j, t = score.T
        out[mode] = np.column_stack((g, g+j-t))
    rational(data, out)
    return {d: ([data[i] for i in ids], {m: a[ids] for m, a in out.items()})
            for d, ids in groups.items()}


def decompose(old, new):
    assert set(old) == set(new) and len(old) == 14
    for mode, name in MODES.items():
        effects = []
        altered = []
        common = lost = added = revised = 0
        for d in sorted(old):
            rows, left = old[d]
            other, right = new[d]
            x, y = left[mode], right[mode]
            good = np.isfinite(x[:, 0])
            ok = np.isfinite(y[:, 0])
            a, b = x[good].mean(axis=0), y[ok].mean(axis=0)
            if rows != other:
                altered.append((int(good.sum()), int(ok.sum())))
                effects.append([a, b, b-a, np.zeros(2), np.zeros(2)])
                continue
            same = good & ok
            assert same.any()
            a0, b0 = x[same].mean(axis=0), y[same].mean(axis=0)
            common += same.sum()
            lost += (good & ~ok).sum()
            added += (ok & ~good).sum()
            revised += (np.abs(x[same, 0]-y[same, 0]) > 1e-12).sum()
            effects.append([a, b, np.zeros(2), b0-a0, (b-b0)-(a-a0)])
        assert len(altered) == 1
        print(name, 'altered-day counts, common, lost, added, revised',
              *altered[0], common, lost, added, revised)
        a, b, test, fit, eligibility = np.mean(effects, axis=0)
        assert np.max(np.abs(b-a-test-fit-eligibility)) < 1e-13
        for j, label in enumerate(('G', 'vs shuffled')):
            print(label, 'old, new, test, fit, eligibility, only test, only other days',
                  *(f'{x[j]:+.9f}' for x in (a, b, test, fit, eligibility,
                                             a+test, a+fit+eligibility)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    results = [evaluate(data) for data in inventories(Path(sys.argv[1]))]
    for i, name in enumerate(('original to end', 'end to choose')):
        print(name)
        decompose(results[i], results[i+1])
