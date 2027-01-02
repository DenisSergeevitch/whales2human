"""Audit of #5595. python3 -I experiments/turn-memory/analysis.py DATA"""
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/next-caller-form"
PINS = {
    PARENT / "score.py": "6321424420c447f8fa69c78ff8f0596427eb801084b84efd416a69d26810caf7",
    ROOT / "tools/coda_pairs.py": "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b",
    ROOT / "tools/coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
for file, digest in PINS.items():
    if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError("Different parent input: " + file.name)
sys.path[:0] = [str(PARENT), str(ROOT / "tools")]
import score as parent


def compare(a, b):
    return float(a > b) + .5 * (a == b)


def group(values, witnesses):
    """Columns are change, decision score, incoming state, line number."""
    n = len(values)
    yes = [r for r in values if r[0]]
    no = [r for r in values if not r[0]]
    cells = defaultdict(list)
    for y, score, h, line in values:
        cells[h].append(score)
    null = {(h, k): (.5 if h == k else
            sum(compare(s, t) for s in a for t in b) / len(a) / len(b))
            for h, a in cells.items() for k, b in cells.items()}
    obs = expected = same = matches = 0
    for _, a, h, i in yes:
        for _, b, k, j in no:
            c = compare(a, b)
            obs += c
            expected += null[h, k]
            if h == k:
                same += c
                matches += 1
                witnesses.setdefault(c, (i, j, h, round(float(a), 5), round(float(b), 5)))

    # Independent calculation: in each state replace the label by its
    # mean. The sum of ranks of positives then gives the expected U.
    ranks = rankdata([v[1] for v in values])
    counts = Counter(v[2] for v in yes)
    offset = len(yes) * (len(yes) + 1) / 2
    raw = sum(r * y for r, (y, _, h, i) in zip(ranks, values)) - offset
    ref = sum(r * counts[h] / len(cells[h])
              for r, (_, s, h, i) in zip(ranks, values)) - offset
    assert abs(raw - obs) < 1e-7 and abs(ref - expected) < 1e-7
    pairs = len(yes) * len(no)
    return np.array([pairs, pairs / n, obs / n, expected / n, matches,
                     matches / n, same / n, n if pairs else 0, int(pairs > 0)])


def attainable(groups):
    """Post hoc feasibility check. Pair high ranks with changes or repeats."""
    lo = hi = den = 0
    for v in groups.values():
        n = len(v)
        pos = sum(y for y, *_ in v)
        den += pos * (n - pos) / n
        offset = pos * (pos + 1) / 2
        lo -= offset / n
        hi -= offset / n
        strata = defaultdict(list)
        ranks = rankdata([r[1] for r in v])
        for rank, (y, s, h, _) in zip(ranks, v):
            strata[h].append((rank, y))
        for sample in strata.values():
            size = sum(y for _, y in sample)
            rr = sorted(r for r, _ in sample)
            lo += sum(rr[:size]) / n
            hi += sum(rr[::-1][:size]) / n
    print(f'post hoc attainable AUC {lo/den:.6f} to {hi/den:.6f}')


def totals(x):
    pairs, weight, obs, null, count, sw, same, used, k = x
    if not weight:
        return 'no comparisons'
    conditional = f'{same / sw:.6f}' if sw else '-'
    return (f'{int(used):4d} {int(k):3d} {int(pairs):6d} {weight:9.4f} '
            f'{obs / weight:.6f} {null / weight:.6f} {(obs-null)/weight:+.6f} '
            f'{int(count):6d} {conditional}')


def score(rows, y, scores, mode='both', show=False):
    by_group = defaultdict(list)
    flow = Counter()
    states = Counter()
    for r, label, s in zip(rows, y, scores):
        a, b = r['prev'], r['next']
        if mode == 'omit061b' and r['tag'] == 'sw061b':
            flow['omit061b'] += 1
        elif a is None:
            flow['no previous'] += 1
        elif not (a['bout'] == r['bout'] == b['bout']):
            flow['different bout'] += 1
        elif a['t'] >= r['t']:
            flow['previous tied'] += 1
        elif b['t'] <= r['t'] + r['d']:
            flow['next by end'] += 1
        else:
            diff = int(a['whale'] != r['whale'])
            overlap = int(a['t'] + a['d'] > r['t'])
            state = (diff,) if mode == 'role' else (diff, overlap)
            states[state, int(label)] += 1
            by_group[r['day'], r['own']].append((label, s, state, r['line']))
            flow['retained'] += 1
    day = defaultdict(lambda: np.zeros(9))
    witness = {}
    for (d, key), v in by_group.items():
        day[d] += group(v, witness)
    all_days = sum(day.values(), np.zeros(9))
    if show:
        attainable(by_group)
        print('ordered exclusions / retained', dict(flow))
        print('state, next change : rows', sorted(states.items()))
        print('date        used   k  pairs    weight observed control  gain    matched within')
        for d in sorted(day):
            print(d, totals(day[d]))
        print('same-state witnesses: change line, repeat line, state, scores')
        for c, item in sorted(witness.items()):
            print(f'{float(c):.1f}', item)
    return all_days, sum(v[1] > 0 for v in day.values())


def fit(rows, full=False):
    y = np.array([r['next']['whale'] != r['whale'] for r in rows], int)
    x = parent.table(rows, 'timing without R')
    s, _ = parent.forecast(x, y, np.array([r['day'] for r in rows]))
    assert np.isfinite(s).all()
    if full:
        check = parent.within_auc(rows, y, s)['mean']
        print(f'strict rows {len(rows)}, within AUC {check:.8f}')
        assert abs(check - .53724) <= .0001
    result, n = score(rows, y, s, show=full)
    if full:
        print('primary   ', totals(result))
        for mode in ('role', 'omit061b'):
            print(mode.ljust(10), totals(score(rows, y, s, mode)[0]))
    return result, n


def main():
    for state, expected in [(0, 1.), (1, .5)]:
        toy = group([(1, 1., 1, 3), (0, 0., state, 5)], {})
        assert toy[2] / toy[1] == 1 and toy[3] / toy[1] == expected
    raw = parent.load(Path(sys.argv[1]))
    for j, r in enumerate(raw):
        r['prev'] = raw[j-1] if j and r['rec'] == raw[j-1]['rec'] else None
    with_next = [r for r in raw if r['next']]
    rows = parent.clean(with_next)
    print('input, with next, strict', len(raw), len(with_next), len(rows))
    primary, n = fit(rows, True)
    gains = [(primary[2] - primary[3]) / primary[1]] if n >= 2 else []
    print('Deleting whole dates and fitting again')
    for day in sorted({r['day'] for r in rows}):
        drop, nd = fit([r for r in rows if r['day'] != day])
        print(day, totals(drop))
        if nd >= 2:
            gains.append((drop[2] - drop[3]) / drop[1])
    if len(gains) != 14:
        print('Insufficient support')
        return
    verdict = 'stable' if min(gains) >= .02 else 'below' if max(gains) < .02 else 'unresolved'
    print(f'full and refits {min(gains):+.6f} to {max(gains):+.6f}, target +.020000: {verdict}')
    print('Rank-sum checks and synthetic contrasts passed.')


if __name__ == '__main__':
    main()
