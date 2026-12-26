"""Independent T-2919 checks. Run from the repository root with the input directory."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, groupby
from math import log1p
from pathlib import Path

import numpy as np
import xlrd


PINS = {filename: digest for digest, filename in
        (line.split() for line in Path('experiments/inputs.sha256').read_text().splitlines()
         if line and not line.startswith('#'))}
DECIMAL = 10 ** 22
BINARY = 2 ** 64


def pinned(root, filename):
    file = root / filename
    if sha256(file.read_bytes()).hexdigest() != PINS[filename]:
        raise ValueError('Unexpected hash for ' + filename)
    return file


def read_csv(root, filename):
    with pinned(root, filename).open('r', encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


@dataclass
class Call:
    track: str
    line: int
    role: int
    count: int
    first: int
    last: int
    gaps: tuple
    full: bool
    bad: bool = False
    episode: int = -1

    @property
    def tag(self):
        return self.track[:6]


def ticks(value, scale):
    n, d = value.as_integer_ratio()
    scaled, remainder = divmod(n * scale, d)
    assert remainder == 0
    return scaled


def primary(root):
    dates = {r['codaNUM2018'].strip(): r['Date'].strip().replace('/', '-')
             for r in read_csv(root, 'S01/DominicaCodas.csv')}
    votes = defaultdict(Counter)
    rows = []
    records = read_csv(root, 'S19A/dswp-2014-2016-retagged-maor-2025.csv')
    for i, r in enumerate(records, 2):
        tag = r['Tag']
        key = r['codaNUM2018'].strip().removesuffix('.0')
        if key in dates:
            votes[tag][dates[key]] += 1
        count = int(r['nClicks'])
        start = ticks(Decimal(r['TsTo']), DECIMAL)
        gaps = []
        for j in range(1, min(count, 41)):
            g = Decimal(r[f'ICI{j}'] or '0')
            if g <= 0:
                break
            gaps.append(ticks(g, DECIMAL))
        valid = count <= 40 and len(gaps) + 1 == count
        role = int(float(r['Focal'])) if r['Focal'] else -1
        rows.append(Call(tag, i, role, count, start, start + sum(gaps), tuple(gaps), valid))
    days = {tag: v.most_common(1)[0][0] for tag, v in votes.items()}
    assert all(days[t].endswith('2016') for t in ('sw115b', 'sw133b', 'sw134a'))
    return rows, days, DECIMAL


def may(root):
    days = {'sw140a': '20-05-2018', 'sw140b': '20-05-2018', 'sw143a': '23-05-2018'}
    rows = []
    paths = sorted(file for file in PINS if file.startswith('S04/') and file.endswith('.xls'))
    assert len(paths) == 27
    for rel in paths:
        path = pinned(root, rel)
        table = xlrd.open_workbook(str(path)).sheet_by_index(0)
        chunk = []
        for j in range(1, table.nrows):
            row = table.row_values(j)
            marks = [ticks(x, BINARY) for x in row[4:] if isinstance(x, float)]
            if not marks or row[0] == '':
                continue
            n = int(row[0])
            role = int(row[1]) if row[1] in (0, 1) else -1
            gaps = tuple(y - x for x, y in zip(marks, marks[1:]))
            chunk.append(Call(path.stem, j + 1, role, n, marks[0], marks[-1], gaps,
                              len(marks) == n and n >= 2))
        if any(c.role == -1 for c in chunk):
            for c in chunk:
                c.role = -1
        rows.extend(chunk)
    return rows, days, BINARY


def mark(rows, days, scale):
    possible = defaultdict(list)
    for call in rows:
        possible[days[call.tag], call.count, len(call.gaps)].append(call)
    for bucket in possible.values():
        for a, b in combinations(bucket, 2):
            if a.tag == b.tag or 1 not in (a.role, b.role):
                continue
            if all(abs(x - y) * 500 <= scale for x, y in zip(a.gaps, b.gaps)):
                a.bad = b.bad = True


@dataclass
class Gap:
    call: Call
    length: int
    event: bool
    next_end: int | None = None
    chain: int = -1
    rank: int = 0

    @property
    def cluster(self):
        return self.call.track, self.call.episode


def windows(calls, scale):
    edge, episode = None, -1
    closures = {}
    blocked, flagged = [], []
    for x in calls:
        if edge is None or x.first > edge + 30 * scale:
            episode += 1
            edge = x.last
        edge = max(x.last, edge)
        closures[episode] = edge
        x.episode = episode
        if x.bad:
            flagged.append(x)
        if not x.full:
            if scale == BINARY:
                blocked.append((x.first, x.last + 7 * scale))
            elif x.role == 0:
                blocked.append((x.last, x.last + 7 * scale))
    wearers = [c for c in calls if c.role == 1]
    for x, y in zip(wearers, wearers[1:] + [None]):
        t = x.last
        if not x.full or (y and y.first <= t):
            continue
        if any(m.first <= t and m.last >= t - 60 * scale for m in flagged):
            continue
        if any(a <= t <= b for a, b in blocked):
            continue
        stops = [closures[x.episode], t + 60 * scale]
        stops.extend(f.first for f in flagged if f.first > t)
        stops.extend(a for a, _ in blocked if a > t)
        end = min(stops)
        if end <= t:
            continue
        if y and y.first <= end and not y.bad and y.episode == x.episode:
            yield Gap(x, y.first - t, True, y.last if y.full else None)
        else:
            yield Gap(x, end - t, False)


class History:
    def __init__(self, calls, scale):
        self.s = scale
        self.starts = sorted(r.first for r in calls if r.role == 0)
        self.ends = sorted(r.last for r in calls if r.role == 0 and r.full)
        self.own = sorted(r.last for r in calls if r.role == 1 and r.full and not r.bad)

        def marks(c):
            return accumulate((c.first, *c.gaps))

        bs = sorted(u for c in calls if c.role == 1 for u in marks(c))
        tol = scale // 1000
        self.screened = sorted(c.first for c in calls if c.role == 0 and
                               all(bisect_left(bs, m - tol) == bisect_right(bs, m + tol)
                                   for m in marks(c)))

    def controls(self, t):
        s = self.s
        onset = bisect_right(self.starts, t - s)
        offset = bisect_right(self.ends, t - 2*s)
        return (bisect_right(self.ends, t) > offset,
                log1p(offset - bisect_right(self.ends, t - 60*s)),
                log1p(onset - bisect_right(self.starts, t - 60*s)),
                log1p(bisect_right(self.own, t) - bisect_right(self.own, t - 60*s)))

    def evaluate(self, t):
        a, s = self.starts, self.s
        fifth = s // 5

        def present(lo, hi, starts=a):
            return bisect_right(starts, hi) > bisect_right(starts, lo)

        # H, present, screened, future, shifted H, buffered, older, mirrored.
        return (*self.controls(t), present(t-s, t), present(t-s, t, self.screened),
                present(t, t+s), *self.controls(t-fifth), present(t-s, t-fifth),
                present(t-2*s, t-s-fifth), bisect_left(a, t+s) > bisect_left(a, t+fifth))


def recover(data):
    rows, days, scale = data
    mark(rows, days, scale)
    rows.sort(key=lambda x: (x.track, x.first, x.line))
    histories, spells = {}, []
    for track, g in groupby(rows, key=lambda x: x.track):
        local = list(g)
        histories[track] = History(local, scale)
        spells.extend(windows(local, scale))
    print('rows flagged intervals events', len(rows), sum(x.bad for x in rows),
          len(spells), sum(x.event for x in spells))
    assert (len(spells), sum(x.event for x in spells)) == (
        (1002, 959) if scale == DECIMAL else (258, 248))
    # Link only if the earlier event has a known end at the next retained origin.
    chain = 0
    previous = None
    for x in sorted(spells, key=lambda a: (a.cluster, a.call.last)):
        if previous and previous.cluster == x.cluster and previous.next_end == x.call.last:
            x.rank = previous.rank + 1
        else:
            chain += 1
        x.chain = chain
        previous = x
    return days, histories, spells


@dataclass
class Choice:
    day: str
    case: Gap
    options: list
    design: np.ndarray
    local: np.ndarray
    peers: list
    raw: dict | None = None


def comparisons(days, histories, kept):
    output = []
    for target in kept:
        if not target.event:
            continue
        t = target.length
        rows = [target] + [x for x in kept if x is not target and x.call.tag == target.call.tag
                           and x.length >= t]
        X = np.asarray([histories[x.call.track].evaluate(x.call.last + t) for x in rows],
                       dtype=float)
        local = np.array([x.cluster == target.cluster for x in rows])
        peers = [j for j, x in enumerate(rows) if x.chain == target.chain
                 and abs(x.rank - target.rank) == 1]
        output.append(Choice(days[target.call.tag], target, rows, X, local, peers))
    return output


def estimate(training, columns):
    """Cox fit by differencing each risk set against its event row."""
    lengths = np.array([len(r.design) for r in training])
    index = np.cumsum(lengths) - lengths
    X = np.concatenate([r.design - r.design[0] for r in training])[:, columns].copy()
    theta = np.zeros(X.shape[1])
    for _ in range(40):
        unscaled = np.exp(X @ theta)
        mass = np.add.reduceat(unscaled, index)
        w = unscaled / np.repeat(mass, lengths)
        wx = w[:, None] * X
        centers = np.add.reduceat(wx, index, axis=0)
        grad = centers.sum(axis=0) + theta
        mat = X.T @ wx - centers.T @ centers + np.eye(len(theta))
        if np.max(abs(grad)) < 1e-9:
            coef = np.zeros(training[0].design.shape[1])
            coef[list(columns)] = theta
            return coef
        theta -= np.linalg.solve(mat, grad)
    raise ArithmeticError('Cox fit did not converge')


H = (0, 1, 2, 3)
SHIFT = (7, 8, 9, 10)
MODELS = {
    'history': H, 'onset': H + (4,), 'screen': H + (5,), 'future': H + (6,),
    'both': H + (4, 6), 'early': SHIFT, 'buffer': SHIFT + (11,),
    'older': SHIFT + (12,), 'mirror': SHIFT + (13,),
}


def predict(train, test):
    coefs = {label: estimate(train, cols) for label, cols in MODELS.items()}
    for item in test:
        item.raw = {name: item.design @ coef for name, coef in coefs.items()}


def disjoint(edges):
    """For each chain, optimize cardinality first, then signed total gain."""
    def optimum(path, sign):
        two_back = prev = (0, 0.)
        for k in range(max(path) + 1):
            best = prev
            if k in path:
                best = max(prev, (two_back[0] + 1, two_back[1] + sign * path[k]))
            two_back, prev = prev, best
        return prev

    values = []
    for sign in (-1, 1):
        n, total = np.sum([optimum(v, sign) for v in edges.values()], axis=0)
        values.append(sign * total / n)
    print('Maximum disjoint size and gain limits', int(n), *(f'{x:+.10f}' for x in values))


def decompose(items, label, base='history', cue=4, details=False):
    components, pairs, losses = [], [], []
    edges = defaultdict(dict)
    for r in items:
        # Scores are kept on their natural scale until each subset mass is summed.
        scores = np.array([r.raw[base], r.raw[label]])
        weights = np.exp(scores)
        all_mass = np.log(weights.sum(axis=1))
        episode = np.log(weights[:, r.local].sum(axis=1))
        losses.append(all_mass - scores[:, 0])
        by_offset = [scores[:, 0], scores[:, 0]]
        for j in r.peers:
            x, y = r.case, r.options[j]
            offset = min(x.rank, y.rank) % 2
            pair = np.log(weights[:, 0] + weights[:, j])
            by_offset[offset] = pair
            gain = np.diff(scores[:, 0] - pair).item()
            if details and y.event and y.length > x.length:
                edges[x.chain][min(x.rank, y.rank)] = gain
            pairs.append((gain, y.event and y.length > x.length,
                          r.design[0, cue] - r.design[j, cue], offset, r.day))
        part = np.mean(by_offset, axis=0)
        stages = np.diff([episode - all_mass, part - episode, scores[:, 0] - part],
                         axis=1).ravel()
        assert abs(stages.sum() - (losses[-1][0] - losses[-1][1])) < 1e-11
        components.append(stages)
    cluster, pair, local = np.mean(components, axis=0)
    n = len(pairs)
    gain = np.mean([p[0] for p in pairs])
    assert abs(local - gain * n / (2 * len(items))) < 1e-11
    strict = [g for g, eligible, _, _, _ in pairs if eligible]
    votes = Counter(c for _, eligible, c, _, _ in pairs if eligible)
    print(f'{label}-{base}   total={cluster+pair+local:+.10f} cluster={cluster:+.10f} '
          f'pair={pair:+.10f} local={local:+.10f} contest={gain:+.10f} '
          f'strict={np.mean(strict):+.10f} flag wins/losses={votes[1]}/{votes[-1]}')
    if details:
        disjoint(edges)
        print('Mean loss H, H+A', *(f'{x:.10f}' for x in np.mean(losses, axis=0)))
        print('Contests strict singletons', n, len(strict), 2 * len(items) - n)
        for key, title in ((3, 'offset'), (4, 'date')):
            for v in sorted({p[key] for p in pairs}):
                values = [p[0] for p in pairs if p[key] == v]
                print(title, v, len(values), f'{np.mean(values):+.10f}')


def panel(source, root):
    print(source.__name__)
    data = recover(source(root))
    sets = comparisons(*data)
    observed = sum(r.design[0, 4] for r in sets)
    expected = sum(r.design[:, 4].mean() for r in sets)
    print('O E', int(observed), f'{expected:.9f}')
    target = (262, 135.90) if source is primary else (53, 28.14)
    assert observed == target[0] and abs(expected - target[1]) <= .01
    return sets


def main(root):
    old, may18 = panel(primary, root), panel(may, root)
    for day in sorted({r.day for r in old}):
        predict([r for r in old if r.day != day], [r for r in old if r.day == day])
    predict(old, may18)
    def ll(r, model):
        return r.raw[model][0] - np.logaddexp.reduce(r.raw[model])
    gain = np.mean([ll(r, 'onset') - ll(r, 'history') for r in old])
    print(f'S19A held-out gain {gain:.11f}')
    assert abs(gain - .06543) <= .00002
    for name, sets in [('S19A', old), ('S04', may18)]:
        print(name)
        decompose(sets, 'onset', details=True)
        decompose(sets, 'screen', cue=5)
        decompose(sets, 'buffer', 'early', 11)
        decompose(sets, 'future', cue=6)
        decompose(sets, 'both', 'future', 4)
        decompose(sets, 'both', 'onset', 6)
        decompose(sets, 'older', 'early', 12)
        decompose(sets, 'mirror', 'early', 13)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
