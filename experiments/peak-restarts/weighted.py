"""Post hoc. Can any choice of reset phases remove the difference? See weighted.md."""
import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as base  # same input checks, local events and projected times


def optimum(weighted, allowed):
    """Return maximum weight and earliest maximizing phase in [0, PERIOD)."""
    if not allowed:
        raise ValueError('no restart phase accommodates the observed pairs')
    steps = defaultdict(lambda: [F(0), F(0)])
    for region, weight in weighted:
        for left, right in base.intersect(region, allowed):
            steps[left][0] += weight
            steps[right][1] += weight
    best = level = F(0)
    phase = min(x for x, _ in allowed)
    for x, (begin, end) in sorted(steps.items()):
        # Evaluate closed ties before removing the arcs ending here.
        level += begin
        if level > best:
            best, phase = level, x
        level -= end
    assert level == 0 and 0 <= phase < base.PERIOD
    assert any(a <= phase <= b for a, b in allowed)
    assert best == sum(w for region, w in weighted if any(a <= phase <= b for a, b in region))
    return best, phase


def collect(root):
    export = base.Exports(None, None)
    minutes, allowed = base.load(root, export)
    records = {mode: defaultdict(list) for mode in 'MS'}
    must = {mode: dict(allowed) for mode in 'MS'}
    for t, _, event, pairs in base.opportunities(minutes, export):
        for mode in records:
            arms = {'C': [], 'W': []}
            for r, arm, h, k in base.coverage(t, mode, pairs):
                key = t // 600, r
                n = int(h > 0) + int(k > 0)
                region = None
                if arm == 'C':
                    pad = base.MODES[mode][-1] + 15
                    p, q = sorted(x.time for x in pairs[r])
                    region = base.arc(p-pad, q+pad)
                    # Require every actual close double, including any unmatched one.
                    if n == 2:
                        must[mode][key] = base.intersect(must[mode][key], region)
                        assert must[mode][key]
                arms[arm].append((key, n, region))
            if arms['C'] and arms['W']:
                records[mode][base.evening(t)].append((event, arms))
    return records, must


def optimize(mode, groups, must, out):
    # A sensor-file belongs to just one night. Optimize using weights within
    # that night. Dividing by the number of included nights commutes with max.
    daily = {}
    seen = set()
    for day, events in sorted(groups.items()):
        stats = Counter()
        by_sensor = defaultdict(list)
        for event, arms in events:
            for side, visits in arms.items():
                weight = F(1, len(events)*len(visits))
                for key, n, region in visits:
                    stats[side+'any'] += weight * (n >= 1)
                    stats[side+'half'] += weight * F(n, 2)
                    stats[side+'both'] += weight * (n == 2)
                    if side == 'C':
                        by_sensor[key].append((region, weight))
        assert not seen.intersection(by_sensor)
        seen.update(by_sensor)
        stats['cap'] = F(0)
        for key, trials in sorted(by_sensor.items()):
            top, phase = optimum(trials, must[key])
            stats['cap'] += top
            if out is not None:
                out.writerow([mode, day, *key, len(trials), base.ms(phase), top, top/len(groups)])
        assert stats['Cboth'] <= stats['cap'] <= 1
        for side in 'CW':
            assert 2*stats[side+'half'] == stats[side+'any'] + stats[side+'both']
        for metric in ('both', 'any', 'half'):
            stats['d'+metric] = stats['W'+metric] - stats['C'+metric]
        stats['floor'] = stats['Wboth'] - stats['cap']
        daily[day] = stats
    return daily


def describe(values):
    return ' '.join(str(x) for x in values) + ' | ' + ' '.join(f'{float(x):.8f}' for x in values)


def report(groups, daily, columns):
    print('subset events', *columns, '| decimal rates')
    for d in daily:
        print(d, len(groups[d]), describe([daily[d][col] for col in columns]))
    deleted = []
    for omit in [None, *daily]:
        days = [d for d in daily if d != omit]
        scores = [mean(daily[d][col] for d in days) for col in columns]
        print('all' if omit is None else 'omit-'+omit, sum(len(groups[d]) for d in days), describe(scores))
        if omit is not None:
            deleted.append(scores)
    for fn in (min, max):
        print('omit-'+fn.__name__, '-', describe([fn(x) for x in zip(*deleted)]))


def run(root, out=None):
    # The primary reader's own summaries appear in score.txt.
    with redirect_stdout(io.StringIO()):
        records, must = collect(root)
    if out is not None:
        out.writerow('mode night f r n phase_ms maximum_night_weight maximum_full_weight'.split())
    print('Post hoc. C close, W wide, d wide minus close, cap allowed close, floor wide minus cap.')
    for mode, groups in records.items():
        print(f'\n{mode} double coverage')
        daily = optimize(mode, groups, must[mode], out)
        report(groups, daily, ['Cboth', 'Wboth', 'dboth', 'cap', 'floor'])
        if mode == 'M':
            print('\nM at least one, then half the number of hit windows')
            report(groups, daily, ['Cany', 'Wany', 'dany', 'Chalf', 'Whalf', 'dhalf'])


def tests():
    arc, whole = base.arc, base.WHOLE
    assert optimum([(arc(-2, 0), F(1, 3)), (arc(0, 4), F(1, 4))], whole) == (F(7, 12), 0)
    trials = [(arc(0, 2), F(1, 2)), (arc(3, 5), F(1, 7)), (arc(5, 7), F(1, 8))]
    assert optimum(trials, whole) == (F(1, 2), 0)
    assert optimum(trials, arc(3, 10)) == (F(15, 56), 5)
    assert optimum(trials, arc(10, 11)) == (F(0), 10)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path, help='experiments/who-clicks')
    ap.add_argument('--phases', type=Path, help='optional local CSV with one optimizer per sensor-file')
    args = ap.parse_args()
    if not __debug__:
        raise RuntimeError('please enable assertions')
    tests()
    if args.phases:
        with args.phases.open('w', encoding='ascii', newline='') as stream:
            run(args.folder, csv.writer(stream))
    else:
        run(args.folder)
