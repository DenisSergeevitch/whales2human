"""Descriptive checks specified after the primary forecast."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
from run import T


def links(blocks, rows):
    pairs = run.coda_pairs.other('S19A')
    aligned = {frozenset([r['line'], r['other_line']]): int(r['together'])
               for r in run.coda_pairs.listed('S19A')}
    index = {v.line: v for block in blocks.values() for v in block}
    supported, stable = set(), set()
    for q in rows:
        a = q.target
        if not a:
            continue
        for line in sorted(pairs.get(a.line, ())):
            b = index[line]
            t = q.t + b.t - a.t
            before = [m for m in blocks[a.key] if m.t < q.t and m.role == a.role]
            after = [m for m in blocks[b.key] if m.t < t and m.role == b.role]
            robust = [m.line for m in after if t-7*T+T//5 <= m.t < t-T//5]
            if robust:
                stable.add(a.line)
            n = aligned[frozenset([a.line, line])]
            print('target', a.line, a.role, line, b.role, n, 'previous lags',
                  (q.t-before[-1].t)/T if before else None,
                  (t-after[-1].t)/T if after else None, 'robust prior', robust)
            for x in blocks[a.key]:
                if not q.t-7*T <= x.t < q.t:
                    continue
                for j in sorted(pairs.get(x.line, ())):
                    z = index[j]
                    if z.key != b.key or not t-7*T <= z.t < t:
                        continue
                    shift = z.t-x.t - (b.t-a.t)
                    clicks = aligned[frozenset([x.line, j])]
                    conflict = x.role != a.role and z.role == b.role
                    if conflict and min(n, clicks) >= 4 and abs(shift) <= T//200:
                        supported.add(a.line)
                    print('prior', x.line, x.role, j, z.role, 'clicks', clicks,
                          'difference ms', shift / 10000, 'conflict', conflict)
    print('stable', sorted(stable), 'four-click witness', sorted(supported))


def common(rows, blocks, alarms, p, reference):
    pool = defaultdict(list)
    for i, q in enumerate(rows):
        if not q.target:
            active = any(q.t <= m.t < q.t+T for m in blocks[q.key])
            pool[q.key, q.pair, q.prior is not None].append((i, active))
    values = defaultdict(list)
    for i, q in enumerate(rows):
        if not q.target:
            continue
        ids = pool[q.key, q.pair, q.prior is not None]
        if any(active for _, active in ids):
            parts = [reference[i, 4]]
            for flag in (True, False):
                dif = [p[i, 4]-p[j, 4] for j, active in ids if active == flag]
                if dif:
                    parts.append(np.mean([1 if d > 1e-12 else 0 if d < -1e-12 else .5 for d in dif]))
            values[q.group].append(parts)
    for n in (2, 3):
        data = [[v[:n] for v in group if len(v) >= n] for group in values.values()]
        daily = [np.mean(day, axis=0) for day in data if day]
        print('common', sum(map(len, data)), len(daily), np.mean(daily, axis=0))
    print('blocks', len({q.key for q in rows}), 'positive blocks', len({q.key for q in rows if q.target}))
    for omit in (False, True):
        for prior in (False, True):
            ids = [i for i, q in enumerate(rows) if (q.prior is not None) == prior
                   and not (omit and q.group == '061')]
            print('omit061', omit, 'prior', prior,
                  Counter((rows[i].kind, int(alarms[i, 4])) for i in ids))
    for alarm in (True, False):
        group = [q for i, q in enumerate(rows) if q.target and alarms[i, 4] == alarm]
        lags = [(q.target.t-q.t)/T for q in group]
        print('alarm', alarm, 'intervening', sum(q.intervening for q in group),
              'lead range', min(lags), max(lags))


def timing(blocks, rows, prob, alarms, reference):
    # Rank by the same scores with different comparison seconds.
    values = np.column_stack([prob[:, [2, 3, 4]], [-np.expm1(q.x[8]) for q in rows]])
    counts = Counter()
    strata = defaultdict(list)
    for i, q in enumerate(rows):
        if q.target:
            window = [m for m in blocks[q.key] if q.t <= m.t < q.t+T]
            counts['multiple'] += sum(m.role not in q.pair for m in window) > 1
            counts['ties'] += any(m.role in q.pair and m.t == q.target.t for m in window)
            counts[q.kind, int(alarms[i, 4])] += 1
        else:
            strata[q.key, q.pair, q.prior is not None].append(i)
        if alarms[i, 3] != alarms[i, 4]:
            print('change', q.key, q.t/T, q.target.line if q.target else '-',
                  'Separate Joint', alarms[i, 3:5], prob[i, 3:5])
    print('counts', counts)
    common(rows, blocks, alarms, prob, reference)
    for mode in ('all', 'incumbent', 'earlier'):
        by = defaultdict(list)
        pairs = 0
        for i, q in enumerate(rows):
            if not q.target:
                continue
            ids = strata[q.key, q.pair, q.prior is not None]
            if mode == 'incumbent':
                ids = [j for j in ids if any(rows[j].t <= m.t < rows[j].t+T for m in blocks[q.key])]
            if mode == 'earlier':
                ids = [j for j in ids if rows[j].t < q.t]
            if ids:
                pairs += len(ids)
                delta = values[i] - values[ids]
                result = ((delta > 1e-12) + .5*(abs(delta) <= 1e-12)).mean(0)
                if mode == 'all':
                    assert np.allclose(reference[i, 2:5], result[:3])
                by[q.group].append(result)
        scores = np.array([np.mean(group, axis=0) for group in by.values()])
        print(mode, 'positives, groups, comparisons', sum(map(len, by.values())),
              len(by), pairs, 'Activity Separate Joint recency', scores.mean(0))
        if len(by) > 1:
            omit = (scores.sum(0)-scores)/(len(by)-1)
            print('omit', omit.min(0), omit.max(0))


if __name__ == '__main__':
    data = run.read(Path(sys.argv[1]), 'S19A')
    cases = [q for q in run.issues(data) if not q.edge]
    links(data, cases)
    timing(data, cases, *run.panel('main', cases))
