"""One-second forecast of an outside role after two active roles."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
from math import log1p
from pathlib import Path
from statistics import median
import sys
from typing import NamedTuple

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import coda_pairs

T = 10**7
FILES = {'S19A': 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
         'S01': 'S01/sperm-whale-dialogues.csv'}
OFFSETS = np.arange(1, 20, 2) / 20
NAMES = ['Rate', 'History', 'Activity', 'Separate', 'Joint', 'Opposed', 'Reverse']


class Mark(NamedTuple):
    key: tuple
    line: int
    role: int
    times: tuple
    weak: bool

    @property
    def t(self):
        return self.times[0]


def tick(v):
    return round(Decimal(v or '0') * T)


def read(root, source):
    rel = FILES[source]
    path = root / rel
    digest = sha256(path.read_bytes()).hexdigest()
    pins = (ROOT / 'experiments/inputs.sha256').read_text().splitlines()
    if [digest, rel] not in [s.split() for s in pins]:
        raise ValueError(rel)
    blocks = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            key = (r.get('Tag', r['REC'][:6]), r['REC'], r.get('Bout', ''))
            gaps = [tick(r['ICI'+str(j)]) for j in range(1, 41 if source == 'S19A' else 29)]
            ticks = tuple(accumulate((g for g in gaps if g > 0), initial=tick(r['TsTo'])))
            weak = (not r.get('Focal', 'ok') or len(ticks) != int(r['nClicks'])
                    or any(g < 150000 for g in gaps[:len(ticks)-1]))
            blocks[key].append(Mark(key, i, int(r['Whale']), ticks, weak))
    for rows in blocks.values():
        rows.sort(key=lambda m: (m.t, m.line))
    print(source, sum(map(len, blocks.values())), 'rows', len(blocks), 'blocks')
    return blocks


def clock(times):
    if not times:
        return 0, np.zeros(10)
    gaps = [b-a for a, b in pairwise(times[-4:])]
    period = median(gaps) / T if gaps else 4.4
    return period, np.exp(-2 * (OFFSETS - times[-1] / T - period)**2)


def prefix(rows, t):
    past = [m for m in rows if m.t < t]
    recent = [m for m in past if m.t >= t - 7*T]
    pair = frozenset(m.role for m in recent)
    if len(pair) != 2:
        return 'roles'
    if len({m.t for m in recent}) != len(recent):
        return 'tie'
    outside = [m for m in past if m.role not in pair]
    if any(t - 7*T <= c < t for m in outside for c in m.times):
        return 'active'
    a = recent[-1].role
    b, = pair - {a}
    hist = defaultdict(list)
    for m in past:
        if m.t >= t - 30*T:
            hist[m.role].append(m.t - t)
    other = [m for m in outside if m.t >= t - 30*T]
    prior = outside[-1].role if outside else None
    age = (t-other[-1].t) / T if other else 30
    # 0..7 history, 8..10 pooled activity, 11..20 separate roles, 21..22 products.
    x = [log1p(v) for v in ((t-past[0].t)/T, len(recent), sum(map(len, hist.values())),
                             len(other), len({m.role for m in other}), age)]
    x.extend([int(bool(outside)), clock(hist[prior])[1].mean()])
    x.extend(log1p(v) for v in ((t-recent[-1].t)/T, (recent[-1].t-recent[-2].t)/T,
                                sum(m.t > t-T for m in recent)))
    peaks = []
    for r in (a, b):
        period, peak = clock(hist[r])
        peaks.append(peak)
        x.extend([log1p(-hist[r][-1]/T), log1p(sum(m.role == r for m in recent)),
                  log1p(period), int(len(hist[r]) >= 2), peak.mean()])
    u, v = peaks
    x.extend([(u*v).mean(), (u*v[::-1]).mean()])
    assert len(x) == 23
    return pair, prior, tuple(x)


class Issue(NamedTuple):
    key: tuple
    t: int
    pair: frozenset
    prior: int | None
    x: tuple
    target: Mark | None
    kind: str
    intervening: bool
    edge: bool
    weak: bool

    @property
    def group(self):
        day = self.key[0][2:5]
        return {'091': '090', '134': '133'}.get(day, day)


def issues(blocks, offset=0):
    out, flow = [], Counter()
    for key, rows in blocks.items():
        starts = [m.t for m in rows]
        last = max(m.times[-1] for m in rows)
        first = -((offset - starts[0]) // T)*T + offset + 7*T
        if first > last:
            flow['short block'] += 1
        for t in range(first, last+1, T):
            flow['ticks'] += 1
            j = bisect_left(starts, t)
            k = bisect_left(starts, t+T)
            info = prefix(rows[:j], t)
            if isinstance(info, str):
                flow[info] += 1
                continue
            pair, prior, x = info
            visible = [m._replace(times=tuple(c for c in m.times if c < t)) for m in rows[:j]]
            assert info == prefix(visible + [Mark(key, -1, -1, (t,), False)], t)
            z = next((m for m in rows[j:k] if m.role not in pair), None)
            kind = ('none' if z is None else 'back' if any(m.role == z.role for m in rows[:j])
                    else 'first')
            window = rows[bisect_left(starts, t-7*T):k]
            weak = any(m.weak for m in window) or any(
                a.role != b.role and any(abs(c-d) <= 20000 for c in a.times for d in b.times)
                for a, b in combinations(window, 2))
            edge = t+T > last
            out.append(Issue(key, t, pair, prior, x, z, kind, z is not None and z != rows[j], edge, weak))
            flow['issued'] += 1
            if edge:
                flow['edge'] += 1
                flow['edge positive'] += int(z is not None)
    print('flow', offset, flow)
    return out


def other_tags(blocks, scored):
    matches = coda_pairs.other('S19A')
    index = {m.line: m for rows in blocks.values() for m in rows}
    labels, linked = Counter(), set()
    for q in scored:
        if q.target is None:
            continue
        for line in sorted(matches.get(q.target.line, ())):
            m = index[line]
            linked.add(q.target.line)
            t = m.t - (q.target.t - q.t)
            rows = blocks[m.key]
            enough = rows[0].t <= t-7*T
            active = any(v.role == m.role and any(t-7*T <= c < t for c in v.times) for v in rows)
            p = prefix(rows, t)
            eligible = enough and not isinstance(p, str) and m.role not in p[0]
            labels[enough, active, eligible] += 1
            print('match', q.target.line, line, 'history active outside', enough, active, eligible)
    print('linked', len(linked), labels)


def fit(x, y, cols, sign=0):
    data = np.column_stack([np.ones(len(y)), x[:, cols]])
    def objective(b):
        z = data @ b
        grad = data.T @ (expit(z) - y)
        grad[1:] += 2*b[1:]
        return np.logaddexp(0, z*(1-2*y)).sum() + b[1:] @ b[1:], grad
    bounds = [(None, None)] * data.shape[1]
    if sign:
        bounds[-1] = (0, None) if sign > 0 else (None, 0)
    result = minimize(objective, np.zeros(data.shape[1]), jac=True, method='L-BFGS-B',
                      bounds=bounds, options={'maxiter': 2000, 'ftol': 1e-14, 'gtol': 1e-8})
    assert result.success, result.message
    b = result.x
    return lambda v: expit(b[0] + v[:, cols] @ b[1:]), b[-1]


def rank(rows, p, y):
    strata = defaultdict(list)
    for i, e in enumerate(rows):
        if not y[i]:
            strata[e.key, e.pair, e.prior is not None].append(i)
    scores = np.full_like(p, np.nan)
    for i, e in enumerate(rows):
        if y[i] and (ids := strata[e.key, e.pair, e.prior is not None]):
            diff = p[i] - p[ids]
            scores[i] = ((diff > 1e-12) + .5 * (abs(diff) <= 1e-12)).mean(axis=0)
    return scores


def panel(name, rows, details=False):
    x = np.asarray([q.x for q in rows])
    y = np.asarray([int(q.target is not None) for q in rows])
    g = np.asarray([q.group for q in rows])
    print('\nPANEL', name, len(rows), int(y.sum()), Counter(q.kind for q in rows),
          'intervening', sum(q.intervening for q in rows),
          'latest', sum(q.target is not None and q.target.role == q.prior for q in rows))
    p = np.full((len(y), len(NAMES)), np.nan)
    alarms = np.zeros_like(p, dtype=bool)
    slopes = {}
    for d in np.unique(g):
        train = g != d
        if len(set(y[train])) < 2:
            print('abstain', d, sum(~train))
            continue
        p[~train, 0] = y[train].mean()
        for j, (n, sign) in enumerate([(8, 0), (11, 0), (21, 0), (22, 1),
                                       (22, -1), (21, 1)], 1):
            cols = list(range(n)) + ([22] if j == 6 else [])
            pred, slope = fit(x[train], y[train], cols, sign)
            p[~train, j] = pred(x[~train])
            alarms[~train, j] = p[~train, j] > np.quantile(pred(x[train]), .9)
            if j == 4:
                slopes[d] = round(slope, 5)
    valid = np.isfinite(p[:, 0])
    if not valid.any():
        return
    err = (p - y[:, None])**2
    log = -np.log(np.where(y[:, None], p, 1-p))
    days = np.unique(g[valid])
    def by_day(v, mask=valid):
        return np.array([v[mask & (g == d)].mean(axis=0) for d in np.unique(g[mask])])
    print('score', by_day(err).mean(0))
    print('log', by_day(log).mean(0))
    gain = by_day(err)[:, 3] - by_day(err)[:, 4]
    print('gain', gain.mean(), 'omit', (gain.sum()-gain)/(len(days)-1) if len(days)>1 else '-')
    print('alarms', alarms.sum(0), 'hits', alarms[y == 1].sum(0), 'false', alarms[y == 0].sum(0),
          'miss', (y[valid] == 1).sum() - alarms[y == 1].sum(0))
    ranks = rank(rows, p, y)
    for kind in ('all', 'first', 'back'):
        mask = np.array([q.kind == kind or kind == 'all' for q in rows]) & (y == 1) & valid
        ok = mask & np.isfinite(ranks[:, 0])
        print('rank', kind, sum(mask), sum(ok), len(np.unique(g[ok])),
              by_day(ranks, ok).mean(0) if ok.any() else '-')
    if details:
        for d in days:
            m = g == d
            print('group', d, m.sum(), y[m].sum(), sum(q.kind == 'first' for q in rows if q.group == d),
                  alarms[m,4].sum(), alarms[m & (y == 1),4].sum(), slopes[d], err[m].mean(0))
        for i, q in enumerate(rows):
            if y[i] or alarms[i, 4]:
                print('case', q.key, q.t/T, sorted(q.pair), q.kind, q.target.line if y[i] else '-',
                      (q.target.t-q.t)/T if y[i] else '-', q.intervening,
                      'alarm', int(alarms[i, 4]), 'prob', p[i, 3:5], 'rank', ranks[i, 4])
    return p, alarms, ranks


def main(root):
    blocks = read(root, 'S19A')
    issued = issues(blocks)
    scored = [q for q in issued if not q.edge]
    panel('main', scored, True)
    other_tags(blocks, scored)
    panel('partial', issued)
    panel('no061', [q for q in scored if q.group != '061'])
    tags = {min(k[0] for k in blocks if k[0][2:5] == day) for day in {k[0][2:5] for k in blocks}}
    panel('one', [q for q in scored if q.key[0] in tags])
    panel('offset', [q for q in issues(blocks, T//2) if not q.edge])
    # Features 14 and 19 mark measured periods for A and B.
    panel('two', [q for q in scored if q.x[14] and q.x[19]])
    panel('strict', [q for q in scored if q.group not in ('061', '119', '090')
                     and q.key[0] not in ('sw078c', 'sw133b') and not q.weak])
    panel('S01', [q for q in issues(read(root, 'S01')) if not q.edge])


if __name__ == '__main__':
    np.set_printoptions(precision=9, linewidth=170)
    main(Path(sys.argv[1]))
