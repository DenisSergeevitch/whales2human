"""Independent reconstruction using the written rules and the T-2712 issue definition."""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import acos, asinh, fsum, inf, log, log1p
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.special import expit


ORDER = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 134a'.split()
POOLS = {'091b': '090a', '100b': '097a'}
FOLDER = Path('experiments/behaviour-labels')


@dataclass(frozen=True)
class Marks:
    key: int
    tag: str
    day: str
    block: tuple
    role: str
    count: int
    times: tuple
    gaps: tuple

    @property
    def start(self):
        return self.times[0]

    @property
    def full(self):
        return len(self.times) == self.count

    def three(self, until=inf):
        return len(self.times) >= 3 and self.times[2] < until

    def contrast(self):
        first, second = self.gaps[:2]
        return float((second - first) / (second + first))

    def opening(self):
        return log((float(self.gaps[0]) + float(self.gaps[1])) / 2)


def checked(file, digest):
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected content in {file.name}')
    return file


def tables(root):
    temp = defaultdict(list)
    path = root / 'S19A' / 'dswp-2014-2016-retagged-maor-2025.csv'
    expected = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    with checked(path, expected).open(encoding='utf-8-sig', newline='') as stream:
        for line, row in enumerate(DictReader(stream), 2):
            n = int(row['nClicks'])
            times = [float(row['TsTo'])]
            gaps = []
            for index in range(1, n):
                delta = Decimal(row.get(f'ICI{index}') or '0')
                if not delta.is_finite() or delta <= 0 or delta > 1:
                    break
                gaps.append(delta)
                times.append(times[-1] + float(delta))
            key = row['Tag'][2:]
            block = row['REC'], row['Bout']
            role = {'0.0': 'A', '1.0': 'B', '': '?'}[row['Focal']]
            # In this release the same March/May date may be numeric or Hebrew.
            day = row['Date'].replace('מרץ', '03').replace('מאי', '05')
            temp[key].append(Marks(line, key, day, block, role, n,
                                   tuple(times), tuple(gaps)))
    for records in temp.values():
        records.sort(key=lambda m: (m.start, m.key))
    return temp


def conflicts(by_tag):
    sets = defaultdict(list)
    for records in by_tag.values():
        for m in records:
            if m.role == 'B' and m.full:
                sets[m.day, m.count].append(m)
    both = set()
    for batch in sets.values():
        for j, first in enumerate(batch):
            for second in batch[:j]:
                if first.tag == second.tag:
                    continue
                if all(abs(x - y) <= Decimal('0.002') for x, y in zip(first.gaps, second.gaps)):
                    both.update((first.key, second.key))
    return both


def instruments(root, tag):
    with (FOLDER / 'deployments.csv').open(newline='', encoding='utf-8') as f:
        bounds, = [r for r in DictReader(f) if r['tag'].endswith('_' + tag)]
    lines = (FOLDER / 'inputs.sha256').read_text(encoding='ascii').splitlines()
    (digest, name), = [s.split() for s in lines if bounds['tag'] + 'prh' in s]
    arrays = loadmat(checked(root / 'S06' / name, digest), variable_names=['fs', 'A', 'p'])
    hz = float(arrays['fs'].item())
    p = arrays['p'].ravel()
    v = arrays['A']
    assert len(p) == len(v)
    begin = int(bounds['on_whale_s'])
    end = min(int(bounds['off_whale_s']), (len(p) - 1) / hz)
    return begin, end, hz, p, v


def movement(start, hz, pressure, acceleration):
    lo = max(0, int((start - 12) * hz))
    hi = int(start * hz) + 1
    time = np.arange(lo, hi) / hz
    for delta in (-0.5, 0.5, 0.0):
        levels, unit = [], []
        for j in range(10):
            edge = start + delta - 11 + j
            use = (time >= edge) & (time < edge + 1)
            z = pressure[lo:hi][use]
            if not len(z) or not np.all((z >= -5) & (z <= 1300)):
                return None
            levels.append(z.mean())
            vec = acceleration[lo:hi][use].mean(axis=0)
            mag = np.linalg.norm(vec)
            if not 0.5 <= mag <= 1.5:
                return None
            unit.append(vec / mag)
    angles = [acos(np.clip(a @ b, -1, 1)) for a, b in zip(unit, unit[1:])]
    return asinh(levels[9] / 10), (levels[9] - levels[0]) / 9, log1p(fsum(angles))


def deadlines(series, devices, totals):
    """Sweep A starts once. An issued deadline holds even if its target fails."""
    on, off, hz, p, v = devices
    last = -inf
    for cue in series:
        if cue.role != 'A':
            continue
        totals['A'] += 1
        s = cue.start
        d = s + 1
        if not cue.three(d):
            totals['short'] += 1
            continue
        if any(x.key != cue.key and x.start < d and x.times[-1] >= s
               and any(s <= t < d for t in x.times) for x in series):
            totals['overlap'] += 1
            continue
        previous = next((x for x in reversed(series) if x.role == 'B' and x.start < s), None)
        if (previous is None or previous.block != cue.block or previous.start < on or
                previous.start < s - 60 or not previous.three(s)):
            totals['prior'] += 1
            continue
        if s - 11.5 < on or d + 12 > off:
            totals['off'] += 1
            continue
        if s - 11.5 < 3 or (cue.tag == '078a' and s - 0.5 >= 3998.1 and s - 11.5 <= 4000.1):
            totals['error'] += 1
            continue
        motion = movement(s, hz, p, v)
        if motion is None:
            totals['instrument'] += 1
            continue
        if d <= last + 10 and not any(x.role == 'B' and last <= x.start < d for x in series):
            totals['locked'] += 1
            continue
        last = d
        totals['sent'] += 1
        history = [x for x in series if x.role != '?' and x.block == cue.block
                   and max(on, s - 60) <= x.start < s]
        yield cue, previous, motion, history


def returns(candidates, series, disputed, totals):
    for cue, prior, motion, history in candidates:
        d = cue.start + 1
        target = next((m for m in series if m.role == 'B' and m.start >= d), None)
        if target is None or target.start > d + 10:
            totals['absent'] += 1
        elif target.start < d + 0.25:
            totals['early'] += 1
        elif target.block != cue.block:
            totals['block'] += 1
        elif not target.three():
            totals['missing'] += 1
        elif disputed.intersection((target.key, prior.key)):
            totals['dispute'] += 1
        elif not (prior.full and target.full):
            totals['partial'] += 1
        else:
            totals['clean'] += 1
            yield cue, prior, motion, history, target, True
            continue
        yield cue, prior, motion, history, target if target and target.start <= d + 10 else None, False


def select(root):
    labels = tables(root)
    disputed = conflicts(labels)
    sample, totals = [], Counter()
    for tag in ORDER:
        devices = instruments(root, tag)
        planned = list(deadlines(labels[tag], devices, totals))
        sample.extend(returns(planned, labels[tag], disputed, totals))
    assert totals['sent'] == len(sample) == 287
    assert len({target.key for *_, target, use in sample if use}) == totals['clean'] == 161
    print('Labels', sum(map(len, labels.values())), 'disputed', len(disputed))
    print('Gates', ' '.join(f'{k}={n}' for k, n in totals.items()))
    return sample


def assemble(sample):
    full, path = [], []
    for cue, prior, motion, history, target, clean in sample:
        s = cue.start
        recent = [x for x in history if x.start >= s - 30]
        counts = Counter(x.role for x in recent)
        means = [x.opening() for x in recent if x.three(s)] or [prior.opening()]
        visible = [t for t in cue.times if t < s + 1]
        full.append((prior.opening(), log1p(s - prior.start), log1p(counts['B']),
                     log1p(counts['A']), fsum(means) / len(means), *motion,
                     prior.contrast(), cue.opening(), abs(cue.contrast()),
                     len(visible), visible[-1] - s, np.sign(cue.contrast())))
        # Values of -1 mark unreached stages, including no L for excluded starts.
        path.append((int(target is not None), int(clean) if target else -1,
                     int(target.contrast() > 0) if clean else -1))
    return np.array(full), np.array(path)


def binary(features, labels, training, testing):
    use = training & (labels >= 0)
    x = features[use]
    if not len(x):
        return np.zeros(testing.sum()), 0.
    sd = x.std(axis=0)
    sd[sd < 1e-10] = 1.
    design = np.column_stack((np.ones(len(features)), (features - x.mean(axis=0)) / sd))
    z = design[use]
    beta = np.zeros(z.shape[1])
    penalty = np.diag([0.1] + [10.] * features.shape[1])
    y = labels[use]
    for _ in range(100):
        p = expit(z @ beta)
        score = z.T @ (y - p) - penalty @ beta
        hessian = z.T @ ((p * (1 - p))[:, None] * z) + penalty
        if abs(score).max() < 1e-10:
            break
        beta += np.linalg.solve(hessian, score)
    else:
        raise ArithmeticError('Newton iteration did not converge')
    return design[testing] @ beta, beta[-1]


def cross_fit(features, path, groups):
    logits = np.zeros((*path.shape, 2))
    slopes = []
    for group in dict.fromkeys(groups):
        test = groups == group
        for stage in range(3):
            for j, columns in enumerate((features[:, :-1], features)):
                pred, slope = binary(columns, path[:, stage], ~test, test)
                logits[test, stage, j] = pred
            if stage == 2:
                slopes.append(slope)
    return logits, np.array(slopes)


def bits(logits, path):
    losses = np.logaddexp(0., (1 - 2 * path[:, :, None]) * logits) / log(2.)
    losses[path == -1] = 0.
    return losses


def average(values, groups):
    return np.mean([values[groups == g].mean(axis=0) for g in dict.fromkeys(groups)], axis=0)


def fmt(v):
    return ' '.join(f'{n:+.11f}' for n in v)


def main(root):
    sample = select(root)
    features, path = assemble(sample)
    print('Paths unlisted unresolved clean_nonlengthening clean_lengthening',
          (path[:, 0] == 0).sum(), (path[:, 1] == 0).sum(),
          (path[:, 2] == 0).sum(), (path[:, 2] == 1).sum())
    tags = np.array([r[0].tag for r in sample])
    groups = np.array([POOLS.get(t, t) for t in tags])
    logits, slopes = cross_fit(features, path, groups)
    loss = bits(logits, path)
    diff = loss[:, :, 0] - loss[:, :, 1]
    gains = average(diff, groups)
    joint = diff.sum(axis=1)
    whole = average(loss, groups).sum(axis=0)
    print('Joint losses base extended', fmt(whole))
    print('Gains R U L total R+L', fmt([*gains, gains.sum(), gains[0] + gains[2]]))
    print('Positive L coefficients', int((slopes > 0).sum()), 'of', len(slopes))
    for stage, name in enumerate('RUL'):
        ok = path[:, stage] >= 0
        per = average(loss[ok, stage], groups[ok])
        print('Conditional', name, ok.sum(), len(set(groups[ok])),
              'base extended gain', fmt([*per, per[0] - per[1]]))
    wins = 0
    print('group n R U L total R+L sign_slope')
    for group, slope in zip(dict.fromkeys(groups), slopes):
        keep = groups == group
        r, u, l = diff[keep].mean(axis=0)
        print(group, keep.sum(), fmt([r, u, l, r + u + l, r + l, slope]))
        wins += int(r + u + l > 0)
    print('Group wins', wins)
    for tag in dict.fromkeys(tags):
        keep = tags == tag
        print('Tag', tag, keep.sum(), fmt([joint[keep].mean()]))
    extreme = np.argmax(abs(joint))
    print('Largest absolute change, cue line and bits', sample[extreme][0].key,
          fmt([joint[extreme]]))
    unknown = path[:, 1] == 0
    extra = np.zeros((len(sample), 2))
    for label in range(2):
        alt = path.copy()
        alt[unknown, 2] = label
        cost = bits(logits, alt)
        extra[unknown, label] = cost[unknown, 2, 0] - cost[unknown, 2, 1]
    bounds = average(np.sort(extra, axis=1), groups)
    print('Extra L limits', fmt(bounds))
    print('R+L fixed forecast limits', fmt(bounds + gains[0] + gains[2]))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
