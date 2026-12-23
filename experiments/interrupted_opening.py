"""An entered internal gap as a cue to the next wearer opening.

Data reading and disputed-credit rules adapted from our #545.
"""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise, accumulate
from pathlib import Path
from statistics import mean, median

DEV = '106 114 119 061 078 085 090'.split()
LATER = '091 097 100 103 115 133 134'.split()
FLAGS = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260, 'sw090b': 32485,
         'sw106a': 30655, 'sw106b': 32175, 'sw114b': 23390,
         'sw119a': 33470, 'sw119b': 31620}  # dive.py
EXTRA = {f'sw140b_Coda_{k}' for k in (19, 21, 26)}
UNCERTAIN = {'sw140b_Coda_27', 'sw143a_Coda_8'}


@dataclass(frozen=True)
class Mark:
    tag: str
    rec: str
    row: int
    t: D
    end: D
    focal: str
    gaps: tuple
    ipi: D | None

    @property
    def day(self):
        return self.tag[2:5]

    @property
    def released(self):
        return self.tag in FLAGS and self.t >= FLAGS[self.tag]-30

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.t))

    @property
    def size(self):
        return len(self.gaps)+1


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Check {path.name}')
    return path


def wearer(v):
    return '' if v == '' else str(int(D(str(v))))


def table(root):
    path = checked(root/'S19A/roles.csv',
                   '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    with path.open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t, k = D(r['TsTo']), int(r['nClicks'])
            g = tuple(D(r.get(f'ICI{j}') or 0) for j in range(1, k))
            if not g or min(g) <= 0:
                g = ()
            ipi = [D(r.get(f'IPI{j}') or 0) for j in range(1, k+1)]
            valid = [x for x in ipi if x > 0]
            yield Mark(r['Tag'], r['REC'], i, t, t+(sum(g) if g else D(r['Duration'])),
                       wearer(r['Focal']), g, median(valid) if valid else None)


def may(root):
    import xlrd
    files = {}
    for name in ('inputs.sha256', 'sensor-shape.sha256'):
        for line in Path(__file__).with_name(name).read_text().splitlines():
            h, rel = line.split()
            if (rel.startswith('S04/') or Path(rel).stem in EXTRA) and rel.endswith('.xls'):
                files[Path(rel).name] = h
    assert len(files) == 30
    for name, h in sorted(files.items()):
        path = checked(root/'S04'/name, h)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = [D(str(t)) for t in row[4:] if t != '']
            gaps = tuple(b-a for a, b in pairwise(times))
            if len(times) != row[0] or not gaps or min(gaps) <= 0:
                gaps = ()
            ipi = D(str(row[3] or 0))
            yield Mark(name[:6], path.stem, i+1, times[0], times[-1],
                       wearer(row[1]), gaps, ipi if ipi > 0 else None)


def disputes(marks):
    index = defaultdict(list)
    for m in marks:
        if m.gaps:
            index[m.day, m.size].append(m)
    for m in marks:
        if m.focal == '1' and m.gaps:
            for n in index[m.day, m.size]:
                if m.tag != n.tag and all(abs(a-b) <= D('.002') for a, b in zip(m.gaps, n.gaps)):
                    yield m
                    break


@dataclass(frozen=True)
class Trial:
    p: Mark | None
    w: Mark
    a: Mark
    r: Mark
    k: int  # zero-based gap

    @property
    def h(self):
        return (self.w.gaps[0]+self.p.gaps[0])/2 if self.p else self.w.gaps[0]

    @property
    def y(self):
        return self.r.gaps[0]

    @property
    def entered(self):
        return self.w.gaps[self.k]

    def marks(self):
        return [self.w, self.a, self.r]+([self.p] if self.p else [])

    def controls(self):
        # Conditional on uniform time inside any permitted interior.
        lengths = [(g, g-D('.004')) for g in self.w.gaps[1:] if g > D('.004')]
        tot = sum(t for _, t in lengths)
        def average(fn):
            return sum(fn(g)*t for g, t in lengths)/tot
        return average(lambda g: g), average(lambda g: abs((3*self.h+g)/4-self.y))

    def errors(self):
        placebo, rand_loss = self.controls()
        predictions = [self.h, self.w.gaps[0], (3*self.h+self.entered)/4,
                       (3*self.h+placebo)/4]
        return [1000*abs(v-self.y) for v in predictions]+[1000*rand_loss]


def select(marks):
    disputed = set(disputes(marks))
    recs = defaultdict(list)
    for m in marks:
        recs[m.rec].append(m)
    rows, loss = [], Counter()
    for rec, seq in sorted(recs.items()):
        if rec in EXTRA or any(m.focal not in ('1', '0') for m in seq):
            continue
        seq.sort(key=lambda m: (m.t, m.row))
        count = Counter(m.t for m in seq)
        for i, w in enumerate(seq):
            if w.focal != '1':
                continue
            if w.released or w.size < 4:
                loss['release/short/incomplete W'] += 1
                continue
            if w in disputed or count[w.t] > 1:
                loss['disputed/tied W'] += 1
                continue
            if any(m.end > w.t for m in seq[:i]):
                loss['earlier active'] += 1
                continue
            during = [m for m in seq[i+1:] if m.t <= w.end]
            if len(during) != 1 or during[0].focal != '0':
                loss['not one other'] += 1
                continue
            a = during[0]
            k = next((j for j, (lo, hi) in enumerate(pairwise(w.clicks))
                      if j and lo+D('.002') < a.t < hi-D('.002')), None)
            if k is None:
                loss['opening or edge'] += 1
                continue
            r = next((m for m in seq[i+1:] if m.focal == '1'), None)
            if not r or r.t > w.end+10:
                loss['unobserved R by 10'] += 1
                continue
            if count[r.t] > 1 or not r.gaps or r in disputed or r.released:
                loss['ineligible R'] += 1
                continue
            p = next((m for m in reversed(seq[:i]) if m.focal == '1'), None)
            if p and (w.t-p.t > 10 or not p.gaps or p in disputed):
                p = None
            rows.append(Trial(p, w, a, r, k))
    assert len({s.r for s in rows}) == len(rows)
    use = {m for s in rows for m in s.marks()}
    print('inputs, disputed, W, scored', len(marks), len(disputed),
          sum(loss.values())+len(rows), len(rows), dict(loss))
    print('excerpts, distinct marks, reconstructed clicks',
          len({m.rec for m in use}), len(use), sum(m.size for m in use if m.gaps))
    return rows


def disjoint(rows):
    used = set()
    for s in rows:
        if used.isdisjoint(s.marks()):
            yield s
            used.update(s.marks())


def fmt(vals):
    return ' '.join(f'{v:.8f}' for v in vals)


def group(rows):
    groups = defaultdict(list)
    for s in rows:
        groups[s.w.day].append(s)
    return groups


def score(label, rows):
    groups = group(rows)
    if not groups:
        print(label, 'unscored')
        return
    daily = []
    for g in groups.values():
        daily.append([mean(col) for col in zip(*(s.errors() for s in g))])
    h, last, entered, fixed, random = map(mean, zip(*daily))
    improved = sum(s.errors()[2] < s.errors()[0] for s in rows)
    print(label, 'N', len(rows), 'improved', improved, 'dates', len(groups),
          'wins', sum(d[2] < d[0] for d in daily), 'errors',
          fmt([h, last, entered, fixed, random]), 'saved', fmt([h-entered, fixed-entered]))


def cues(s):
    return s.entered, s.controls()[0], s.w.gaps[1], s.w.gaps[-1]


def envelope(rows, position=0, show=True):
    if not rows:
        return
    groups = group(rows)
    # For x = proposed gap − H, loss is |H − y + alpha*x|.
    terms = [(s.h-s.y, cues(s)[position]-s.h, D(1000)/(len(day)*len(groups)))
             for day in groups.values() for s in day]

    def loss(alpha):
        return sum(weight*abs(b+alpha*x) for b, x, weight in terms)

    slope = sum(weight*(x if b > 0 else -x if b < 0 else abs(x))
                for b, x, weight in terms)
    turns = [-b/x for b, x, _ in terms if x]
    best, a = min((loss(x), x) for x in {D(0), D(1), *turns} if 0 <= x <= 1)
    if show:
        print('right slope, best fraction, best saving', fmt([slope, a, loss(0)-best]))
    return a


def small_pull(rows, frozen):
    if not rows:
        return
    daily = []
    for day, tests in sorted(group(rows).items()):
        train = frozen if frozen is not None else [s for s in rows if s.w.day != day]
        if not train:
            continue
        fractions = [envelope(train, j, False) for j in range(4)]
        def evaluate(s):
            return [1000*abs(s.h+a*(g-s.h)-s.y) for a, g in zip(fractions, cues(s))]
        errors = [mean(col) for col in zip(*(evaluate(s) for s in tests))]
        daily.append(errors)
        print('fit', day, fmt(fractions), 'test', fmt(errors))
        if frozen is None:
            envelope(tests)
    if daily:
        print('learned fractions test errors', fmt(map(mean, zip(*daily))))


def panel(label, rows, details, frozen=None):
    print(label)
    for day, xs in sorted(group(rows).items()):
        score(day, xs)
        if details:
            for s in xs:
                print('case', day, s.w.rec, s.p.row if s.p else 0, s.w.row, s.a.row, s.r.row,
                      s.k+1, fmt([1000*v for v in (s.h, s.entered, s.controls()[0], s.y)]),
                      fmt(s.errors()))
    score('all', rows)
    for day in sorted(group(rows)):
        score('omit '+day, [s for s in rows if s.w.day != day])
    envelope(rows)
    print('second, last', sum(s.k == 1 for s in rows),
          sum(s.k == len(s.w.gaps)-1 for s in rows))
    score('neither', [s for s in rows if 1 < s.k < len(s.w.gaps)-1])
    score('no tiny gaps', [s for s in rows if all(
        min(m.gaps) >= D('.001') for m in s.marks() if m != s.a)])
    small_pull(rows, frozen)
    score('with previous', [s for s in rows if s.p])
    score('disjoint', list(disjoint(rows)))
    score('separate IPI', [s for s in rows if s.w.ipi and s.a.ipi
                           and abs(s.w.ipi-s.a.ipi) > D('.1')])
    score('no near clicks', [s for s in rows if s.a.gaps and
                             all(abs(a-w) > D('.001') for a in s.a.clicks for w in s.w.clicks)])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--transfer', action='store_true')
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    data = list(table(args.root))
    dev = select([m for m in data if m.day in DEV])
    panel('Development', dev, args.details)
    if args.transfer:
        panel('Later', select([m for m in data if m.day in LATER]), args.details, dev)
        rows = select(list(may(args.root)))
        panel('May', rows, args.details, dev)
        panel('May excluding two sheets', [s for s in rows if s.w.rec not in UNCERTAIN],
              args.details, dev)


if __name__ == '__main__':
    main()
