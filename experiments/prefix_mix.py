"""T03: does seeing both Galapagos code letters by click 3 predict click 6?"""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite, log
from pathlib import Path

import numpy as np

PIN = '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'
MODELS = ('timing', 'prefix', 'full', 'rotation', 'third', 'third+prefix')


@dataclass(frozen=True)
class Coda:
    row: int
    day: str
    seq: str
    gaps: tuple
    unknown: bool

    @property
    def mixed(self):
        return len(set(self.seq[:3])) > 1

    @property
    def full(self):
        return len(set(self.seq)) > 1

    @property
    def long(self):
        return len(self.gaps) >= 5


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError('Unexpected S03 SHA-256')
    with path.open(encoding='utf-8-sig', newline='') as handle:
        mismatches = total = 0
        for line, r in enumerate(csv.DictReader(handle), 2):
            seq = r['autovpkcodastr']
            total += 1
            mismatches += ((r['autovbycoda'] == '?') != (len(set(seq)) > 1))
            raw = [r[f'ICI{j}'] for j in range(1, 26)]
            gaps = tuple(float(x) for x in raw if x)
            if len(gaps)+1 != len(seq):
                raise ValueError(f'Inconsistent lengths at line {line}')
            if (len(seq) < 3 or set(seq)-set('ai') or not all(raw[:len(gaps)])
                    or not all(isfinite(g) and g > 0 for g in gaps)):
                print('exclude', line)
                continue
            yield Coda(line, r['date'], seq, gaps, r['autovbycoda'] == '?')
        print('input rows, classification mismatches', total, mismatches)


def design(data):
    blocks = defaultdict(list)
    for r in data:
        blocks[r.day, r.seq[0]].append(r)
    shifted = {r.row: g[i-1].mixed for g in blocks.values() for i, r in enumerate(g)}
    print('rotated flags changed', sum(shifted[r.row] != r.mixed for r in data))
    result = []
    for r in data:
        x, y = map(log, r.gaps[:2])
        base = (x, y, x*x, x*y, y*y, r.seq[0] == 'i')
        third = base+(r.seq[2] == 'i',)
        result.append((r.day, r.long, [base, base+(r.mixed,), base+(r.full,),
                                      base+(shifted[r.row],), third, third+(r.mixed,)]))
    return result


def logistic(x, y, q):
    x, q = np.asarray(x, float), np.asarray(q, float)
    keep = np.ptp(x, axis=0) > 0
    m, s = x[:, keep].mean(0), x[:, keep].std(0)
    x = np.column_stack((np.ones(len(x)), (x[:, keep]-m)/s))
    q = np.column_stack((np.ones(len(q)), (q[:, keep]-m)/s))
    beta = np.zeros(x.shape[1])
    penalty = np.diag(np.r_[0., np.ones(len(beta)-1)])
    for _ in range(80):
        p = np.exp(-np.logaddexp(0, -x@beta))
        grad = x.T@(p-y) + penalty@beta
        if np.max(np.abs(grad)) < 1e-9:
            break
        hess = (x.T * (p*(1-p))) @ x + penalty
        beta -= np.linalg.solve(hess, grad)
    else:
        raise ArithmeticError('Logistic fit did not converge')
    return np.exp(-np.logaddexp(0, -q@beta)), beta[-1] if keep[-1] else 0.


def hazard(train):
    # Exposure ends at the first different letter or click three.
    out = {}
    for first in 'ai':
        subset = [r for r in train if r.seq[0] == first]
        switches = sum(r.mixed for r in subset)
        exposed = sum(1+int(r.seq[1] == first) for r in subset)
        out[first] = (1+switches)/(2+exposed)
    return out


def fmt(xs):
    return ' '.join(f'{x:.9f}' for x in xs)


def panel(train, test, details):
    # 'test' absent means leave one development date out.
    data = train if test is None else train+test
    dates = sorted({r.day for r in (train if test is None else test)})
    features = design(data)
    fitted, cases, by_day = [], [], []
    for day in dates:
        use = [i for i, r in enumerate(train) if r.day != day]
        hold = [i for i, r in enumerate(data) if r.day == day]
        hazard_by_letter = hazard([data[i] for i in use])
        pred = []
        for j in range(len(MODELS)):
            p, slope = logistic([features[i][2][j] for i in use],
                                np.array([features[i][1] for i in use], float),
                                [features[i][2][j] for i in hold])
            pred.append(p)
            if j == 1:
                fitted.append(slope)
        pred = np.array(pred).T
        loss = np.mean((pred - np.array([data[i].long for i in hold])[:, None])**2, axis=0)
        by_day.append(loss)
        print('day', day, 'n', len(hold), 'long', sum(data[i].long for i in hold),
              'mixed', sum(data[i].mixed for i in hold), 'gain', fmt([loss[0]-loss[1]]))
        for i, probs in zip(hold, pred):
            r = data[i]
            h = hazard_by_letter[r.seq[0]]
            expected = (1-(1-h)**2, 1-(1-h)**len(r.gaps))
            cases.append((r, expected))
            if details:
                print('case', r.day, r.row, int(r.long), int(r.mixed), int(r.full),
                      fmt(probs), fmt(expected))
    y = np.array([r.long for r in train], float)
    x = [v[2][1] for v in features[:len(train)]]
    _, slope = logistic(x, y, x)
    print('training slope', fmt([slope]), 'fold range', fmt([min(fitted), max(fitted)]))
    losses = np.array(by_day)
    print('Brier', *MODELS, fmt(losses.mean(0)))
    for b, j in ((0, 1), (0, 2), (0, 3), (4, 5)):
        g = losses[:, b]-losses[:, j]
        omit = (g.sum()-g)/(len(g)-1)
        print('gain', MODELS[j], fmt([g.mean()]), 'wins', int(sum(g > 0)), 'of', len(g),
              'omit-range', fmt([min(omit), max(omit)]))
    print('classification mismatch', sum(r.full != r.unknown for r, _ in cases))
    print('rows, clicks, mixed at 3', len(cases), sum(len(r.seq) for r, _ in cases),
          sum(r.mixed for r, _ in cases))
    means = []
    for flag in (False, True):
        group = [(r, exp) for r, exp in cases if r.long == flag]
        vals = [(int(r.mixed), int(r.full), *exp) for r, exp in group]
        print('short' if not flag else 'long', len(group), 'prefix full expected3 expectedAll',
              fmt(np.sum(vals, axis=0)))
        means.append(np.mean(vals, axis=0))
    print('long minus short', fmt(means[1]-means[0]))


def where(calls):
    # Descriptive partition, added after the development result.
    counts = np.zeros((2, 4), int)
    at_five = np.zeros((2, 2), int)
    for r in calls:
        change = next((j for j, v in enumerate(r.seq, 1) if v != r.seq[0]), None)
        group = 3 if change is None else int(change > 3) + int(change > 5)
        counts[int(r.long), group] += 1
        if len(r.seq) >= 5:
            at_five[int(r.long), int(group < 2)] += 1
    if not counts.sum(1).all():
        raise ValueError('No long/short contrast')
    rates = counts/counts.sum(axis=1, keepdims=True)
    diff = (rates[1]-rates[0])[:3]
    return counts, at_five, diff


def diagnose(rows):
    counts, five, diff = where(rows)
    for i in (0, 1):
        print('long', i, 'by3 4-5 6+ never', *counts[i],
              'at5 uniform mixed', *five[i])
    print('difference components', fmt(diff), 'full', fmt([diff.sum()]))
    for omit in sorted({r.day for r in rows}):
        d = where([r for r in rows if r.day != omit])[2]
        print('omit', omit, 'components', fmt(d), 'full', fmt([d.sum()]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv', type=Path)
    ap.add_argument('--details', action='store_true')
    ap.add_argument('--later', action='store_true')
    args = ap.parse_args()
    data = list(read(args.csv))
    days = sorted({r.day for r in data})
    dev = [r for r in data if r.day in days[:12]]
    later = [r for r in data if r.day in days[12:]]
    print('development')
    panel(dev, None, args.details)
    diagnose(dev)
    if args.later:
        print('later')
        panel(dev, later, args.details)
        diagnose(later)
        # Pooled descriptive arithmetic only, after both scores are fixed.
        print('all scored, pooled')
        counts, _, diff = where(data)
        print('first change by3 4-5 6+ never, short and long', counts.tolist())
        print('difference components', fmt(diff), 'full', fmt([diff.sum()]))
    selected = dev+later if args.later else dev
    keys = Counter((r.gaps, r.seq) for r in selected)
    print('repeated vectors', sum(n-1 for n in keys.values()))
    if len(keys) < len(selected):
        unique = {}
        for r in sorted(selected, key=lambda c: c.row):
            unique.setdefault((r.gaps, r.seq), r)
        reduced = [r for r in dev if r in unique.values()]
        print('first appearance only')
        panel(reduced, None, False)
        if args.later:
            panel(reduced, [r for r in later if r in unique.values()], False)


if __name__ == '__main__':
    main()
