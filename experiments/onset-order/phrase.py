"""Predict whether the next two returns preserve a shared opening in #1224."""
import argparse
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from random import Random
from statistics import fmean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from advance import Case, form, previous, sample
from score import DEV, MS, contested, groups, read

HORIZONS = (2, 4, 6, 8)


def count_rounds(rows, case):
    a, b = case.a, case.b
    length = 1
    while True:
        limit = min(rows[a][1][0], rows[b][1][0])
        a, b = (previous(rows, rows[i][0], rows[i][1][0]) for i in (a, b))
        if not a or not b:
            return length, 'unknown'
        for i in (a, b):
            t = rows[i][1]
            if len(t) < 5 or t[4] >= limit or any(
                    contested(rows, i, v, case.issue) for v in t[:5]):
                return length, 'unknown'
        if any(form(rows[i][1]) != case.forms[0] for i in (a, b)):
            return length, 'different'
        length += 1


@dataclass(frozen=True)
class Trial:
    c: Case
    length: int
    boundary: str
    next_forms: str
    waits: tuple

    @property
    def tag(self):
        return self.c.tag

    @property
    def cell(self):
        return self.c.forms, self.c.close

    @property
    def result(self):
        if self.c.forms == self.next_forms:
            return 0
        return 1 if self.next_forms in ('RR', 'SS') else 2

    @property
    def delay(self):
        return min((t for t, f in zip(self.waits, self.next_forms)
                    if f != self.c.forms[0]), default=float('inf'))

    def vector(self):
        return tuple(int(self.result == i) for i in range(3)) + tuple(
            int(self.delay <= s*1000*MS) for s in HORIZONS)


def collect(data, shift=0, details=False):
    trials, counts = [], Counter()
    for c in sample(data, shift):
        if c.forms not in ('RR', 'SS'):
            continue
        rows = {i: (r, tuple(t+(shift*MS if r != 1 else 0) for t in ts))
                for i, (r, ts) in data[c.rec].items()}
        n, boundary = count_rounds(rows, c)
        seen = {i: (r, tuple(t for t in ts if t <= c.issue))
                for i, (r, ts) in rows.items() if ts[0] <= c.issue}
        assert (n, boundary) == count_rounds(seen, c)
        status = 'short' if c.status == 'ok' and not c.full else c.status
        counts[c.forms, status, n >= 2] += 1
        if details:
            print('issue', c.rec, c.a, c.b, c.forms, n, boundary, c.targets, status)
        if status != 'ok':
            continue
        returns = [rows[i][1] for i in c.targets]
        waits = tuple(t[0]-c.issue for t in returns)
        trials.append(Trial(c, n, boundary, ''.join(map(form, returns)), waits))
    print('issued by form, status, repeat flag', counts)
    return trials


def distribution(pool):
    return tuple(map(fmean, zip(*(x.vector() for x in pool))))


def forecasts(x, train):
    cell = [z for z in train if z.cell == x.cell]
    vectors = [z.vector() for z in cell]
    base = tuple((4*v+sum(w[j] for w in vectors))/(4+len(cell))
                 for j, v in enumerate(distribution(train)))
    repeat = (1, 0, 0, 0, 0, 0, 0)
    breaks = [z for z in train if z.result]
    exits = distribution(breaks) if breaks else repeat
    update = tuple(v+.2*base[0]*(b-r) for v, b, r in zip(base, exits, repeat))
    rival = tuple(.8*v+.2*r for v, r in zip(base, repeat))
    return base, update, rival, repeat, distribution(train)


def loss(x, prediction):
    squares = [(v-y)**2 for v, y in zip(prediction, x.vector())]
    return squares[0], fmean(squares[3:]), sum(squares[:3])


def rotate(scored):
    blocks = groups(scored, lambda row: (row[0].c.rec, row[0].c.forms))
    sizes = Counter(x.tag for x, _ in scored)
    mixed, choices = 0, []
    for k in sorted(blocks):
        rows = sorted(blocks[k], key=lambda row: (row[0].c.issue, row[0].c.a))
        flags = [x.length >= 2 for x, _ in rows]
        n = len(flags)
        if len(set(flags)) > 1:
            mixed += n
        delta = [(loss(x, p[0])[1]-loss(x, p[1])[1])/sizes[x.tag] for x, p in rows]
        choices.append([sum(d for i, d in enumerate(delta) if flags[(i+j) % n])
                        for j in range(n)])
    rng = Random(1224)
    obs = sum(g[0] for g in choices)
    count = sum(sum(rng.choice(g) for g in choices) >= obs-1e-12 for _ in range(9999))
    print('rotation blocks, mixed rows, tail', len(choices), mixed, (1+count)/10000)


def rounded(values):
    return tuple(round(v, 6) for v in values)


def report(label, test, train, paired=False, full=False, details=False):
    scored = []
    for tag, rows in sorted(groups(test, lambda x: x.tag).items()):
        omit = {'078a', '085a'} if paired and tag in ('078a', '085a') else {tag}
        pool = [x for x in train if x.tag not in omit]
        if not pool:
            print('abstain', tag, len(rows))
            continue
        for x in rows:
            pred = forecasts(x, pool)
            if details:
                print('forecast', tag, x.c.a, x.c.b, x.length, x.c.forms,
                      x.next_forms, 'waits ms', rounded(t/MS for t in x.waits),
                      'base, updated', rounded(pred[0]), rounded(pred[x.length >= 2]))
            scored.append((x, pred))
    if not scored:
        print(label, 'no scores')
        return
    days = groups(scored, lambda r: r[0].tag)
    def metrics(rows, j):
        errors = [loss(x, p[0 if j in (1, 2) and x.length == 1 else j]) for x, p in rows]
        return tuple(map(fmean, zip(*errors)))
    def overall(j):
        return tuple(map(fmean, zip(*(metrics(d, j) for d in days.values()))))
    scores = [overall(j) for j in range(5)]
    print(label, len(scored), len(days), 'base/update/reverse/repeat/pooled triples',
          *map(rounded, scores), 'gain', rounded(a-b for a, b in zip(*scores[:2])))
    if not full:
        return
    for t, d in days.items():
        print(t, Counter((x.c.forms, x.length, x.result) for x, _ in d),
              rounded(metrics(d, 0)), rounded(metrics(d, 1)))
    for j in (0, 1):
        print('predicted vs actual', j, Counter(
            (max(range(3), key=p[j if x.length >= 2 else 0].__getitem__), x.result)
            for x, p in scored))
    print('length, outcome', Counter((x.length, x.result) for x, _ in scored))
    print('transitions', Counter((x.c.forms, x.next_forms) for x, _ in scored))
    print('both leave', sum(x.c.forms[0] not in x.next_forms for x, _ in scored))
    print('breaks by horizon', [sum(x.vector()[i] for x, _ in scored) for i in range(3, 7)])
    print('excerpts, distinct targets', len({x.c.rec for x, _ in scored}),
          len({frozenset(x.c.targets) for x, _ in scored}))
    # Several forecasts can point at one changed row. Count the earliest
    # decision per such row as a retrospective check on the time histogram.
    first = {}
    for x, _ in scored:
        if x.result:
            row = x.c.targets[x.waits.index(x.delay)]
            first[row] = max(x.delay, first.get(row, 0))
    print('unique target rows, changed rows, cumulative from earliest decision',
          len({i for x, _ in scored for i in x.c.targets}), len(first),
          [sum(v <= h*1000*MS for v in first.values()) for h in HORIZONS])
    print('prior boundary, flag, break', Counter(
        (x.boundary, x.length >= 2, bool(x.result)) for x, _ in scored))
    for flag in (False, True):
        group = [x for x, _ in scored if (x.length >= 2) == flag]
        events = [x.delay/MS for x in group if x.result]
        print('flag, count, cumulative breaks, median ms among breaks', flag, len(group),
              [sum(x.vector()[i] for x in group) for i in range(3, 7)],
              median(events) if events else None)
    for i, horizon in enumerate(HORIZONS, 3):
        print('seconds', horizon, 'base/update/pooled Brier',
              rounded(fmean(fmean((x.vector()[i]-p[j if j != 1 or x.length >= 2 else 0][i])**2
                                  for x, p in d) for d in days.values()) for j in (0, 1, 4)))
    for x, _ in scored:
        if x.result == 1:
            print('joint switch', x.c.a, x.c.b, x.c.targets, x.length,
                  'completed ms', max(x.waits)/MS, 'close', abs(x.waits[0]-x.waits[1]) <= 250*MS)
    rotate(scored)


def main(args):
    data = read(args.s01, DEV)
    rows = collect(data, details=args.details)
    report('primary', rows, rows, full=True, details=args.details)
    report('wearer', rows, rows, paired=True)
    for tag in DEV:
        kept = [x for x in rows if x.tag != tag]
        report('omit '+tag, kept, kept)
    for name, eligible in [('close', lambda x: x.c.close),
                           ('previous', lambda x: x.length >= 2 or x.boundary == 'different'),
                           ('lead', lambda x: min(x.waits) >= 250*MS)]:
        subset = [x for x in rows if eligible(x)]
        report(name, subset, subset)
    for shift in (-2, 2):
        subset = collect(data, shift)
        report(f'shift {shift}', subset, subset)
    for tags in (['103a'], DEV):
        print('S19A', tags)
        alt = collect(read(args.s19a, tags, retagged=True, collapse_zeros=True), details=args.details)
        report('alternate', alt, rows, full=True, details=args.details)
        if tags == DEV:
            incomplete = {'sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'}
            report('alternate reduced', [x for x in alt if x.c.rec not in incomplete], rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('--details', action='store_true')
    main(parser.parse_args())
