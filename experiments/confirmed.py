"""Rebuild the #413 interval comparison and gate the companion features."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
import xlrd

S = 10**9
Q = S // 4
EARLY = ('106a', '114b', '119a', '061b', '078a', '085a', '090a')
LATE = ('103a', '140', '143')
BANDS = Q * np.array([0, 1, 2, 4, 8, 16])
RETAG = 'dswp-2014-2016-retagged-maor-2025.csv'


def recordings(folder, later, earlier=EARLY):
    pins = {path: sha for sha, path in (line.split() for line in
            Path(__file__).with_name('inputs.sha256').read_text().splitlines())}
    pins[RETAG] = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    data = defaultdict(list)
    lost = Counter()

    def checked(name):
        p = folder / name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == pins[name], name
        return p

    def ns(t):
        return round(float(t) * S)

    for name in ['S01/sperm-whale-dialogues.csv'] + ([RETAG] if later else []):
        with checked(name).open(encoding='utf-8-sig', newline='') as src:
            for i, row in enumerate(csv.DictReader(src), 2):
                day = row.get('Tag', row['REC'][:6])[2:]
                if day not in (('103a',) if name == RETAG else earlier):
                    continue
                times = [ns(row['TsTo'])]
                for j in range(1, int(row['nClicks'])):
                    times.append(times[-1] + ns(row[f'ICI{j}']))
                data[day, row['REC']].append((times, int(row['Whale']), i))
    if later:
        sheets = [p for p in pins if p.startswith('S04/') and p.endswith('.xls')]
        assert len(sheets) == 27
        for name in sheets:
            sheet = xlrd.open_workbook(str(checked(name))).sheet_by_index(0)
            if set(sheet.col_values(1)[1:]) != {0, 1}:
                lost['sheets'] += 1
                lost['sheet series'] += sheet.nrows - 1
                continue
            for i in range(1, sheet.nrows):
                r = sheet.row_values(i)
                times = [ns(x) for x in r[4:] if x != '']
                data[name[6:9], Path(name).stem].append((times, int(r[1]), i+1))
    out = {}
    for key, raw in sorted(data.items()):
        g = sorted((x for x in raw if len(x[0]) >= 2), key=lambda x: x[0][0])
        lost['short'] += len(raw) - len(g)
        assert all(min(np.diff(t)) > 0 for t, _, _ in g)
        if len(set(r for _, r, _ in g)) < 2 or max(x[-1] for x, _, _ in g)-g[0][0][0] < 28*S:
            lost['other recordings'] += 1
            lost['other series'] += len(g)
        else:
            out[key] = g
    print('excluded', dict(lost))
    return out


def counts(age, visible=True):
    return np.log1p(np.column_stack([((age >= lo) & (age < hi) & visible).sum(1)
                                    for lo, hi in zip(BANDS, BANDS[1:])]))


def features(groups, wait):
    blocks, keys = [], []
    for (day, rec), calls in groups.items():
        first = calls[0][0][0]
        for role in sorted({r for _, r, _ in calls}):
            own = [(t, i) for t, r, i in calls if r == role]
            others = [t for t, r, _ in calls if r != role]
            marks = np.concatenate(others)
            a = np.array([u[0] for u in others])
            release = np.array([u[1]+S//10 for u in others]) if wait is None else a+wait
            b = np.array([t[0] for t, i in own])
            for j, ((current, i), (nxt, h)) in enumerate(zip(own, own[1:])):
                origin = b[j]
                t = np.arange(origin, min(b[j+1], origin+10*S), Q)
                k = np.arange(len(t))
                y = t+Q >= b[j+1]
                assert len(k) and y.sum() <= 1
                close = (np.abs(marks[:, None] - np.array(current+nxt)) <= 2000000).any()
                clean = not close and rec not in ('sw140b_Coda_27', 'sw143a_Coda_8')
                keys.extend((day, rec, role, i, h, int(ix), int(hit), clean)
                            for ix, hit in zip(k, y))
                age = t[:, None]-a
                visible = t[:, None] >= release
                past = np.clip(np.diff(b[max(0,j-3):j+1])/S, .25, 30)
                history = [np.full(len(t), np.log(past[-1]) if j else 0),
                           np.full(len(t), j == 0)]
                for clock, mask in [(t[:, None]-b, True), (age, visible)]:
                    for length in (5, 30):
                        history.append(np.log1p(((clock >= 0) & (clock < length*S) & mask).sum(1)))
                near = (visible & (abs(a-origin) <= S)).any(1)
                # The older comparison proxies an A ending by A start plus one second.
                delta = age+Q//2-S
                delayed = (visible & (delta > 10*Q) & (delta <= 14*Q)).any(1)
                pace = np.zeros((len(t), 6))
                if j:
                    ratio = ((k+.5)/4)[:, None] / [past[-1], np.median(past)]
                    pace[:, :2] = np.exp(-8*np.log(ratio)**2)
                    pace[:, 2:4] = ratio > 1
                    pace[:, 4] = min(2, np.ptp(np.log(past)))
                    pace[:, 5] = pace[:, 1]*pace[:, 4]
                continuing = counts(t[:, None]-S//10-current[1:])
                since = np.log1p((visible & (a >= origin)).sum(1))
                blocks.append(np.column_stack([
                    np.ones(len(k)), np.eye(40)[k], *history, near, delayed, pace,
                    continuing, since, t-first >= 30*S, counts(age, visible),
                    counts(t[:, None]-release)]))
    return keys, np.vstack(blocks)


def fit(x, y):
    """Newton updates for logistic loss plus half the squared non-intercept norm."""
    beta = np.zeros(x.shape[1])
    ridge = np.eye(len(beta))
    ridge[0, 0] = 0
    for _ in range(60):
        prob = 1/(1+np.exp(-(x @ beta)))
        grad = x.T @ (prob-y) + ridge @ beta
        if np.max(abs(grad)) < 1e-8:
            return beta
        hessian = (x.T * (prob*(1-prob))) @ x + ridge
        beta -= np.linalg.solve(hessian, grad)
    raise RuntimeError('Newton iteration failed')


def evaluate(keys, x, later, omit=False):
    day, _, _, _, _, k, y, _ = map(np.array, zip(*keys))
    matrices = [x[:, :-10], x[:, :-5], np.column_stack((x[:, :-10], x[:, -5:]))]
    losses = np.zeros((len(day), 3))
    for held in (['later'] if later else EARLY):
        test = np.isin(day, LATE) if later else day == held
        train = ~test & (day != '061b' if omit else True)
        for column, m in enumerate(matrices):
            if column == 2 and np.array_equal(m, matrices[1]):
                losses[test, 2] = losses[test, 1]
                continue
            beta = fit(m[train], y[train])
            losses[test, column] = np.logaddexp(0, (1-2*y[test]) * (m[test] @ beta))
            if column == 1 and later and not omit:
                coeff = beta
    panels = LATE if later else EARLY
    for label, valid in [('all', day != ''), ('one', np.array([a[2]==1 for a in keys])),
                         ('screen', np.array([a[2]==1 and a[-1] for a in keys]))]:
        rows = []
        for d in panels:
            mask = valid & (day == d)
            n = sum(k[mask] == 0)
            mean = losses[mask].sum(0) / n
            rows.append(mean)
            print(label, d, n, sum(mask), y[mask].sum(), *np.round(mean, 7),
                  'gain', round(mean[0]-mean[1], 7))
        arr = np.array(rows)
        gain = arr[:, 0]-arr[:, 1]
        left = (gain.sum()-gain)/(len(rows)-1)
        print('mean', label, *np.round(arr.mean(0), 8), 'gain', round(gain.mean(), 8),
              'omit', round(min(left), 7), round(max(left), 7))
    if not omit:
        a = np.flatnonzero(k == 0)
        totals = np.add.reduceat(losses, a, axis=0)
        idx = np.flatnonzero(np.isin(day[a], panels))
        order = idx[np.argsort(totals[idx, 0]-totals[idx, 1])]
        for j in [*order[:2], *order[-2:]]:
            print('case', *keys[a[j]][:5], keys[a[j]][-1], *np.round(totals[j], 7))
    if later and not omit:
        return coeff, losses


def rotate(keys, x, coeff, losses):
    dy, _, _, _, _, k, y, _ = map(np.array, zip(*keys))
    groups = defaultdict(list)
    weights = np.zeros(len(y))
    for i, (day, rec, role, *rest) in enumerate(keys):
        if day in LATE:
            groups[day, rec, role].append(i)
    for d in LATE:
        weights[dy == d] = 1/(len(LATE)*sum((dy == d) & (k == 0)))
    base = weights @ losses[:, 0]
    observed = weights @ (losses[:, 0]-losses[:, 1])
    fixed = x[:, :-10] @ coeff[:-5]
    contribution = x[:, -10:-5] @ coeff[-5:]
    rng = np.random.default_rng(425)
    placebo = np.full(999, base)
    for indices in groups.values():
        u = np.array(indices)
        n = len(u)
        shift = rng.integers(1, n, size=999) if n > 1 else np.zeros(999, dtype=int)
        # One circular shift per role-recording. Scalar loss for each possible shift.
        values = [np.logaddexp(0, (1-2*y[u])*(fixed[u]+np.roll(contribution[u], s))).sum()
                  for s in range(n)]
        placebo -= weights[u[0]]*np.array(values)[shift]
    print('rotate', len(groups), observed, np.quantile(placebo, [0, .5, .95, 1]),
          (1+sum(placebo >= observed))/1000)


if __name__ == '__main__':
    later = '--later' in sys.argv
    groups = recordings(Path(sys.argv[1]), later)
    for d in (EARLY+LATE if later else EARLY):
        g = [v for (day, rec), v in groups.items() if d == day]
        print('scope', d, len(g), sum(map(len, g)),
              sum(len(t) for r in g for t, _, _ in r),
              sum(len({role for _, role, _ in r}) for r in g))
    for name, wait in [('instant', 0), ('confirmed', None), ('constant', S//2)]:
        keys, x = features(groups, wait)
        print('gate', name)
        out = evaluate(keys, x, later)
        if name == 'confirmed' and later:
            rotate(keys, x, *out)
            print('gate', 'omit061b')
            evaluate(keys, x, later, True)
