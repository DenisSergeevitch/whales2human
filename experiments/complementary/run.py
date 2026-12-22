"""Two timing descriptions and a click-three forecast. See plan.md."""
import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'onset-order'))
from score import DEV, MS, read

SEC = 1000 * MS
W = 16 * SEC
OFF = np.arange(128) * (SEC // 8)
NEAR = [4, 8, -4, -8]


def may(root):
    data = {}
    manifest = Path(__file__).parents[1] / 'inputs.sha256'
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith('S04/'):
            continue
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (not set(sheet.col_values(1)[1:]) <= {0, 1}
                or path.stem in {'sw140b_Coda_27', 'sw143a_Coda_8'}):
            print('omit', path.stem, sheet.nrows-1)
            continue
        data[path.stem] = {}
        for k in range(1, sheet.nrows):
            row = sheet.row_values(k)
            t = tuple(round(x*SEC) for x in row[4:] if x != '')
            assert len(t) == row[0] and list(t) == sorted(set(t))
            data[path.stem][k+1] = int(row[1]), t
    return data


def cv(x, wrap=True):
    x = np.sort(x, axis=-1)
    gaps = np.diff(x, axis=-1, append=x[..., :1]+W) if wrap else np.diff(x, axis=-1)
    return gaps.std(axis=-1) / gaps.mean(axis=-1)


def means(rows):
    return np.mean(rows, axis=0)


def show(label, *nums):
    print(label, *[f'{x:.6f}' for x in nums])


def describe(label, by_day, verbose):
    if not by_day:
        print(label, 'empty')
        return
    daily = {}
    for d, rows in sorted(by_day.items()):
        daily[d] = means(rows)
        if verbose:
            show(f'{label} {d} {len(rows)}', *daily[d])
    rows = np.vstack(list(by_day.values()))
    show(f'{label} n={len(rows)} hits={int(sum(rows[:, 0]))} days={len(daily)}',
         *means(list(daily.values())))
    if verbose and len(daily) > 2:
        for omit in [*daily, '078+085']:
            show(f'{label} omit {omit}', *means([v for k, v in daily.items() if k not in omit.split('+')]))


def windows(data, offset=0, details=False):
    fill, pool = defaultdict(list), defaultdict(list)
    counts = Counter()
    for rec, rows in data.items():
        events = sorted((x[0], i, a, x[-1]) for i, (a, x) in rows.items())
        end = max(e[-1] for e in events)
        for t in range(events[0][0]+offset, end-W+1, W):
            counts['full'] += 1
            starts, marks = defaultdict(list), defaultdict(list)
            for s, i, a, u in events:
                if t <= s < t+W:
                    starts[a].append((s-t, i, u-t))
                marks[a].extend(x-t for x in rows[i][1] if t <= x < t+W)
            roles = sorted(a for a in starts if len(starts[a]) >= 3)
            counts['eligible'] += len(roles) >= 2
            for a, b in combinations(roles, 2):
                x, y = np.array(marks[a]), np.array(marks[b])
                flags = ['all']
                if sum(bool(z) for z in marks.values()) == 2:
                    flags.append('two')
                if np.min(abs(x[:, None]-y)) > 2*MS:
                    flags.append('far')
                yp = (y + OFF[:, None]) % W
                z = np.column_stack([np.broadcast_to(x, (len(OFF), len(x))), yp])
                c, lin = cv(z), cv(z, False)
                best = min(cv(x), cv(y))
                r = [int(c[0] < best), cv(x), cv(y), best, c[0], c.mean(), c[NEAR].mean(),
                     min(cv(x, False), cv(y, False)), lin[0], lin.mean()]
                for f in flags:
                    pool[f, rec[2:5]].append(r)
                if details:
                    show(f'pair {rec} {t} {a} {b} {",".join(flags)}', *r)
                for i, j in [(a, b), (b, a)]:
                    shifted = (np.array([p[0] for p in starts[j]]) + OFF[:, None]) % W
                    freq = Counter(p[0] for p in starts[i])
                    for k, ((s, m, u), (v, n, _)) in enumerate(zip(starts[i], starts[i][1:])):
                        if freq[s]+freq[v] > 2 or u >= v or any(p[2] >= s for p in starts[i][:k]):
                            counts['tie/overlap'] += 1
                        elif v-u < SEC//2:
                            counts['short'] += 1
                        else:
                            hit = ((shifted > u) & (shifted < v)).any(axis=1)
                            for f in flags:
                                fill[f, rec[2:5]].append([int(hit[0]), hit.mean(), hit[NEAR].mean()])
                            if details:
                                show(f'gap {rec} {t} {i} {j} {m} {n}', hit[0], hit.mean())
    print('offset', offset/SEC, counts)
    for group, name in [(fill, 'fill'), (pool, 'CV')]:
        for flag in (['all'] if offset else ['all', 'two', 'far']):
            describe(name+' '+flag, {d: v for (f, d), v in group.items() if f == flag},
                     flag == 'all' and not offset)


def features(rows, i):
    a, (s, u, t, *_) = rows[i]
    recent = sorted((xs[0], k, b) for k, (b, xs) in rows.items() if t-W <= xs[0] <= t)
    own = [e for e in recent if e[2] == a]
    other = [e for e in recent if e[2] != a]
    if len(own) < 2 or own[-1][1] != i or own[-2][0] >= s:
        return 'own'
    p, h, _ = own[-2]
    visible = [x for x in rows[h][1] if x <= t]
    if len(visible) < 3 or visible[-1] >= s:
        return 'prior'
    if not other or other[-1][0] >= t:
        return 'other'
    last, j, b = other[-1]
    past = [e for e in other if e[2] == b]
    if len(past) < 2:
        return 'single'
    prev, k, _ = past[-2]
    freq = Counter(e[0] for e in recent)
    if max(freq[v] for v in [p, s, prev, last]) > 1:
        return 'ties'
    base = [(u-s)/SEC, (t-u)/SEC, (s-p)/SEC, len(visible), (visible[-1]-p)/SEC,
            len(own), len(other), (t-last)/SEC]
    return b, h, k, j, base, (last-prev)/SEC


def forecasts(data, shift=0, details=False):
    counts, out = Counter(), []
    for rec, raw in sorted(data.items()):
        rows = {i: (a, tuple(x + shift*(a != 1) for x in xs)) for i, (a, xs) in raw.items()}
        for i, (a, xs) in sorted(rows.items(), key=lambda e: e[1][1][0]):
            if len(xs) < 3:
                counts['short'] += 1
                continue
            t = xs[2]
            f = features(rows, i)
            masked = {k: (b, tuple(x for x in ys if x <= t))
                      for k, (b, ys) in rows.items() if ys[0] <= t}
            assert f == features(masked, i)
            if isinstance(f, str):
                counts[f] += 1
                continue
            b, h, k, j, base, period = f
            future = sorted((ys[0], l) for l, (c, ys) in rows.items() if c == a and ys[0] > t)
            if not future or future[0][0]-t > 8*SEC:
                counts['censored'] += 1
                continue
            v, n = future[0]
            if v <= xs[-1] or (len(future) > 1 and future[1][0] == v):
                counts['ambiguous'] += 1
                continue
            gap = (v-xs[-1])/SEC
            key = (rec, a, b, h, k, j, i, n)
            y = int(xs[-1]-t <= SEC//2 and gap >= .5)
            out.append((key, base, period, y, gap))
            if details:
                print('case', *key, y, gap, period, *base)
    print('clock', shift/MS, len(out), counts)
    return out


def ridge(train, test, y):
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    center = means(train)
    x = (train-center)/scale
    beta = np.linalg.solve(x.T@x + 10*np.eye(x.shape[1]), x.T@(y-y.mean()))
    return y.mean() + ((test-center)/scale)@beta


def design(rows):
    x = np.array([r[1] for r in rows])
    periods = np.array([r[2] for r in rows])
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r[0][:3]].append(i)
    rotated = periods.copy()
    for ix in groups.values():
        rotated[ix] = np.roll(periods[ix], 1)

    def plus(p):
        angle = 2*np.pi*x[:, -1]/p
        return np.column_stack((x, p, np.sin(angle), np.cos(angle)))

    return x, plus(periods), plus(rotated)


def evaluate(rows, ref=None, duration=False, verbose=False, details=False):
    losses = []
    for d in sorted({r[0][0][2:5] for r in rows}):
        test = [r for r in rows if r[0][0][2:5] == d]
        train = ref if ref is not None else [r for r in rows if r[0][0][2:5] != d]
        if duration:
            test, train = ([r for r in data if r[4] >= .5] for data in (test, train))
        if not test or not train:
            print('unscored', d, len(test), len(train))
            continue
        a, b, _ = design(train)
        x, z, placebo = design(test)
        idx = 4 if duration else 3
        y, actual = (np.array([r[idx] for r in data]) for data in (train, test))
        pred = np.column_stack((np.full(len(test), np.median(y) if duration else y.mean()),
                                ridge(a, x, y), ridge(b, z, y), ridge(b, placebo, y)))
        if not duration:
            pred = np.clip(pred, 0, 1)
        errors = abs(pred-actual[:, None]) ** (1 if duration else 2)
        losses.append(means(errors))
        if verbose:
            show(f'{"seconds" if duration else "Brier"} {d} n={len(test)}'
                 f' changed={sum(z[:, -3]!=placebo[:, -3])}', actual.sum(), *losses[-1])
        if details:
            for r, u, v in zip(test, actual, pred):
                show('prediction '+' '.join(map(str, r[0])), u, *v)
    if losses:
        show('MAE' if duration else 'Brier', *means(losses))


def panel(name, data, ref=None, details=False):
    print(name, len(data), sum(map(len, data.values())))
    windows(data, details=details)
    windows(data, W//2)
    rows = forecasts(data, details=details)
    evaluate(rows, ref, verbose=True, details=details)
    evaluate(rows, ref, duration=True, verbose=True, details=details)
    if ref is None:
        for omit in sorted({r[0][0][2:5] for r in rows})+['078+085']:
            print('omit', omit)
            evaluate([r for r in rows if r[0][0][2:5] not in omit.split('+')])
    for shift in (-2*MS, 2*MS):
        evaluate(forecasts(data, shift), ref)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    root = args.root
    dev = panel('S01', read(root/'dialogues.csv', DEV), details=args.details)
    panel('103a', read(root/'roles.csv', ['103a']), dev, args.details)
    panel('May', may(root), dev, args.details)
    alt = read(root/'roles.csv', DEV, retagged=True, collapse_zeros=True)
    for rec in ('sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'):
        print('omit', rec, len(alt.pop(rec)))
    panel('alternate', alt, details=args.details)
