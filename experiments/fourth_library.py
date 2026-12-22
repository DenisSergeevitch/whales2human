"""T-887 and T-894. Match ordinary wearer openings outside both test and fit-row dates."""
from collections import Counter
from math import dist, log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fourth_cross as prior
import fourth_cross_check as check

SEC = 10**7


def library(calls, records):
    tags = sorted({c.tag for c in calls})
    votes = Counter(c.tag for c in calls if c.role == 1 and c.gaps and
                    c.identity != 9999 and '_' in c.rec)
    tag = max(tags, key=lambda t: votes[t])
    local = [c for c in calls if c.tag == tag and '_' in c.rec]
    starts = Counter((c.rec, c.start) for c in local)
    donors = []
    for c in local:
        if c.role != 1 or c.identity == 9999 or starts[c.rec, c.start] != 1:
            continue
        if len(c.gaps) < 3 or min(c.gaps[:3]) < SEC//100:
            continue
        copies = (v for v in calls if v.tag != tag and v.role == 1 and len(v.gaps) == len(c.gaps))
        if not any(max(abs(i-j) for i, j in zip(c.gaps, v.gaps)) < SEC//500 for v in copies):
            donors.append(c)
    # Independent parsing and enumeration from the decimal reader.
    viable = [r for r in records if r['wearer'] and r['animal'] != 9999
              and r['g'] and '_' in r['rec']]
    selected = min(tags, key=lambda t: (-sum(v['tag']==t for v in viable), t))
    keys = []
    for r in viable:
        if r['tag'] != selected or len(r['g']) < 3 or 100*min(r['g'][:3]) < SEC:
            continue
        if sum(v['rec']==r['rec'] and v['first']==r['first'] for v in records) != 1:
            continue
        if any(v['tag'] != selected and v['wearer'] and len(v['g']) == len(r['g'])
               and all(500*abs(a-b) < SEC for a, b in zip(v['g'], r['g'])) for v in records):
            continue
        keys.append((r['row'], tuple(r['g'][:3])))
    assert keys == [(c.row, c.gaps[:3]) for c in donors] and donors
    print("library", tag, len(local), len(donors))
    return np.asarray([c.gaps[:3] for c in donors])


def example(t, lookup, rule, donors):
    p, a, b = (lookup[t.rec, row][:3] for row in t.rows)
    tick = 60000 if t.day in prior.MAY else SEC
    lo, m, hi = sorted(p)
    if rule == 'median':
        threshold, cue, x = m, int(a[2] > m), t.base + t.extra
    else:
        threshold, cue = max(b[:2]), int(a[2] > max(a[:2]))
        x = t.base + [log(a[0]/tick), log(a[1]/tick), log(hi/lo),
                      log(a[1]/a[0]), log(b[1]/b[0])]
        x += [int(lo <= v <= hi) for v in (*a[:2], *b[:2])]
    point = [log(v/tick) for v in b[:2]]
    votes = {}
    for d, group in donors.items():
        if t.day == d:
            continue
        distances = np.sum((np.log(group[:, :2]/SEC)-point)**2, axis=1)
        j = np.argmin(distances)
        assert j == min(range(len(group)), key=lambda i:
                        dist(point, [log(v/SEC) for v in group[i, :2]]))
        votes[d] = int(group[j, 2]*tick > threshold*SEC)
    return t, x, int(b[2] > threshold), cue, votes


def assess(rows, rule, mode):
    summary = []
    earlier = {r[0].day for r in rows} - set(prior.MAY)
    for day in sorted(earlier | set(prior.MAY)):
        days = earlier - {day}
        design = []
        for t, x, y, cue, votes in rows:
            available = [v for d, v in votes.items() if d in days]
            assert len(available) == len(days)-int(t.day in days)
            design.append((t, x + [sum(available)/len(available), cue], y))
        train = np.array([r[0].day in days for r in design])
        test = np.array([r[0].day == day for r in design])
        x = np.array([r[1] for r in design])
        y = np.array([r[2] for r in design])
        results = [x[test, -2]]
        for matrix in (np.delete(x, -2, axis=1), x[:, :-1], x):
            fit = prior.fit(matrix, y, train)[0]
            pred = np.clip(fit(matrix[test]), 0, 1)
            alt = check.regression([(i, list(matrix[i]), y[i]) for i in np.flatnonzero(train)], True)[0]
            np.testing.assert_allclose(pred, [alt(list(z)) for z in matrix[test]], atol=1e-10, rtol=0)
            results.append(pred)
        loss = (np.column_stack(results)-y[test, None])**2
        worst = np.argmax(loss[:, 3]-loss[:, 2])
        case = np.flatnonzero(test)[worst]
        t = rows[case][0]
        print("day", mode, rule, day, sum(test), sum(y[test]), *np.round(loss.mean(axis=0), 9))
        print("miss", t.rec, *t.rows, y[case], *np.round(loss[worst], 9))
        if day in earlier:
            summary.append(loss.mean(axis=0))
    a = np.array(summary)
    print("earlier", mode, rule, len(a), *np.round(a.mean(axis=0), 9))
    ix = np.random.default_rng(41887).integers(len(a), size=(9999, len(a)))
    for name, gain in zip(('library', 'withheld'), a.T[[0, 2]]-a.T[3]):
        q = np.quantile(gain[ix].mean(axis=1), [.025, .975])
        omit = (gain.sum()-gain)/(len(gain)-1)
        print(name, sum(gain > 1e-12), *np.round([gain.mean(), *q, min(omit), max(omit)], 9))


def main(table, root):
    data = prior.read(table, root)
    other = {d.isoformat(): v for d, v in check.records(table, root).items()}
    triples = prior.extract(data)
    lookup = {(c.rec, c.row): c.gaps for calls in data.values() for c in calls}
    days = {t.day for t in prior.subset(triples, False)} - set(prior.MAY)
    donors = {d: library(data[d], other[d]) for d in sorted(days)}
    for mode in ('all', 'disjoint'):
        panel = prior.subset(triples, mode == 'disjoint')
        for rule in ('median', 'maximum'):
            assess([example(t, lookup, rule, donors) for t in panel], rule, mode)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
