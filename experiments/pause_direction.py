"""Order of two outer gaps and a tag wearer's next marked start."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise, product
from math import log
from pathlib import Path
from statistics import median

import numpy as np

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
    def edges(self):
        return tuple(sorted([self.gaps[0], self.gaps[-1]]))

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
    w: Mark
    n: Mark
    r: Mark
    history: tuple
    sign: int
    intervening: tuple

    @property
    def wait(self):
        return self.r.t - self.n.end

    @property
    def elapsed(self):
        return self.n.end - self.w.end

    @property
    def key(self):
        return self.n.rec, self.n.row


def history(seq, w, n):
    elapsed = log(max(D('.001'), n.end-w.end))
    prior = [m for m in seq if m.focal == '1' and w.t-30 <= m.t < w.t]
    recent = Counter(m.focal for m in seq if n.t-30 <= m.t < n.t)
    return (elapsed, max(0., elapsed-log(3)), log(n.end-w.t),
            log(w.end-w.t), log(w.size), n.t < w.end,
            log(w.t-prior[-1].t) if prior else 0., not prior,
            log(1+recent['1']), log(1+recent['0']),
            log(n.end-n.t), log(n.size-1), *map(log, n.edges))


def select(marks, allow_tiny=False):
    disputed = set(disputes(marks))
    recs = defaultdict(list)
    for m in marks:
        recs[m.rec].append(m)
    rows, loss, early = [], Counter(), Counter()
    stages = Counter()
    eligible = [m for m in marks if m.focal == '0' and m.size >= 3 and min(m.gaps) >= D('.001')]
    keys = defaultdict(set)
    for m in eligible:
        keys[m.size, m.end-m.t, m.edges].add(m.gaps[-1] > m.gaps[0])
    for rec, seq in sorted(recs.items()):
        if rec in EXTRA or any(m.focal not in ('1', '0') for m in seq):
            continue
        seq.sort(key=lambda m: (m.t, m.row))
        count = Counter(m.t for m in seq)
        busy = None
        for i, (w, n) in enumerate(pairwise(seq), 1):
            busy = w.end if busy is None else max(busy, w.end)
            if (w.focal, n.focal) != ('1', '0'):
                continue
            if w.released or n.released:
                loss['release'] += 1
            elif count[w.t] > 1 or count[n.t] > 1 or n.t-w.t > 8:
                loss['tie/lag'] += 1
            elif not w.gaps or n.size < 3:
                loss['gaps'] += 1
            elif w in disputed:
                loss['W disputed'] += 1
            elif min(n.gaps) < D('.001') and not allow_tiny:
                loss['tiny'] += 1
            elif busy > n.end:
                loss['active'] += 1
            elif i+1 < len(seq) and seq[i+1].t <= n.end+D('.25'):
                stages[n.gaps[-1] > n.gaps[0], 'early '+seq[i+1].focal] += 1
                loss['early'] += 1
                early[seq[i+1].focal] += 1
            else:
                stages[n.gaps[-1] > n.gaps[0], 'landmark'] += 1
                j = next((k for k in range(i+1, len(seq)) if seq[k].focal == '1'), None)
                if j is None or seq[j].t > n.end+8:
                    loss['no R by 8'] += 1
                    continue
                r = seq[j]
                if count[r.t] > 1 or not r.gaps or r.released:
                    loss['R tie/gaps/release'] += 1
                elif r in disputed:
                    loss['R disputed'] += 1
                else:
                    a, b = n.gaps[0], n.gaps[-1]
                    rows.append(Trial(w, n, r, history(seq[:i], w, n),
                                      int(b > a)-int(b < a),
                                      tuple(q.row for q in seq[i+1:j])))
    assert len({s.r for s in rows}) == len(rows)
    if not allow_tiny:
        print('complete N after gap guards', len(eligible), 'exact mixed keys',
              sum(len(signs) > 1 for signs in keys.values()))
        for b in [False, True]:
            seen = [s for s in rows if (s.sign > 0) == b]
            print('last longer', b, 'early W, early N, landmark, scored, by 2s',
                  stages[b, 'early 1'], stages[b, 'early 0'], stages[b, 'landmark'],
                  len(seen), sum(s.wait <= 2 for s in seen))
        print('input', len(marks), 'disputed wearers', len(disputed),
              'W-N', len(rows)+sum(loss.values()), 'losses', dict(loss),
              'early first role', dict(early))
        used = {x for s in rows for x in (s.w, s.n, s.r)}
        print('excerpts', len({s.n.rec for s in rows}), 'calls', len(used),
              'clicks', sum(x.size for x in used), 'within 2 s', sum(s.wait <= 2 for s in rows))
    return rows


def candidates(rows):
    for p, m in product([r for r in rows if r.sign > 0], [r for r in rows if r.sign < 0]):
        if p.n.tag != m.n.tag or p.n.size != m.n.size:
            continue
        def dims(s):
            return (*s.n.edges, s.n.end-s.n.t)
        if all(4*max(v, w) <= 5*min(v, w) for v, w in zip(dims(p), dims(m))):
            yield abs(p.elapsed-m.elapsed), p.key, m.key, p, m


def maximum(edges):
    # Left = longer ending, right = shorter. Find disjoint pairs.
    adj, owner = defaultdict(list), {}
    for left, right in edges:
        adj[left].append(right)

    def augment(left, seen):
        for right in adj[left]:
            if right in seen:
                continue
            seen.add(right)
            if right not in owner or augment(owner[right], seen):
                owner[right] = left
                return True
        return False

    for left in adj:
        augment(left, set())
    # From unmatched left vertices follow alternating paths.
    reach = set(adj)-set(owner.values())
    todo, neighbours = list(reach), set()
    while todo:
        for right in adj[todo.pop()]:
            neighbours.add(right)
            if owner[right] not in reach:
                reach.add(owner[right])
                todo.append(owner[right])
    cover = (set(adj)-reach) | neighbours
    assert all(u in cover or v in cover for u, v in edges)
    assert len(set(owner.values())) == len(owner) == len(cover)
    return sorted(owner.items()), sorted(cover)


def bounds(rows, details):
    graphs = defaultdict(list)
    for diff, a, b, p, m in candidates(rows):
        close = diff <= D('.5')
        clean = p.n.t >= p.w.end and m.n.t >= m.w.end
        direct = clean and close and not p.intervening and not m.intervening
        if details and clean and close:
            print('separated', p.key, m.key, 'intervening rows',
                  p.intervening, m.intervening, 'R rows', p.r.row, m.r.row)
        for kind, include in enumerate((close, clean and close, clean, direct)):
            if include:
                graphs[kind, p.n.day].append((a, b))
    for k, label in enumerate(['original', 'separated', 'separated-no-elapsed', 'direct-only']):
        total = links = 0
        by_day = {}
        for day in sorted({s.n.day for s in rows}):
            graph = graphs[k, day]
            pairs, cover = maximum(graph)
            links += len(graph)
            total += len(pairs)
            by_day[day] = len(pairs)
            if details and graph:
                print('certificate', label, day, 'negative-positive', pairs, 'cover', cover)
        print('bound', label, 'edges', links, 'maximum', total, by_day)


def matches(rows):
    similar = list(candidates(rows))
    close = [c for c in similar if c[0] <= D('.5')]
    print('opposite-order rows before and after elapsed check',
          *(len({s.n for c in g for s in c[-2:]}) for g in (similar, close)))
    used, wins, dates = set(), 0, set()
    for _, _, _, p, m in sorted(close):
        if p.n in used or m.n in used:
            continue
        used.update([p.n, m.n])
        dates.add(p.n.day)
        wins += p.wait > m.wait
        print('pair', *p.key, *m.key, float(p.wait), float(m.wait))
    print('natural wins/pairs/dates', wins, len(used)//2, len(dates))


def variants(marks):
    rows = select(marks)
    matches(rows)
    by_rec = defaultdict(list)
    separate, used = [], set()
    for s in rows:
        by_rec[s.n.rec].append(s)
        if used.isdisjoint((s.w, s.n, s.r)):
            separate.append(s)
            used.update((s.w, s.n, s.r))
    shift = [replace(s, sign=g[j-1].sign) for g in by_rec.values() for j, s in enumerate(g)]
    print('rotated changes', sum(a.sign != b.sign for a, b in zip(rows, shift)))
    return dict(primary=rows, rotation=shift, no_overlap=[s for s in rows if s.n.t >= s.w.end],
                direct=[s for s in rows if not s.intervening], disjoint=separate,
                ipi=[s for s in rows if s.w.ipi and s.n.ipi and abs(s.w.ipi-s.n.ipi) > D('.1')],
                tiny=select(marks, True))


def fit(train, test, kind):
    def features(s, reverse=False):
        if kind == 'sign':
            return s.history[10:]
        if kind == 'cycle':
            return s.history[:10]
        if kind == 'unordered':
            return s.history
        return s.history + (-s.sign if reverse else s.sign,)
    x = np.array([features(s) for s in train], float)
    y = np.array([float(s.sign > 0) if kind == 'sign' else log(s.wait) for s in train])
    sd, avg = x.std(0), x.mean(0)

    def scale(v):
        return np.divide(v-avg, sd, out=np.zeros_like(v), where=np.ptp(x, axis=0) > 0)

    z = scale(x)
    coef = np.linalg.solve(z.T @ z+np.eye(x.shape[1]), z.T @ (y-y.mean()))
    def predict(reverse):
        q = np.array([features(s, reverse) for s in test], float)
        return y.mean()+scale(q) @ coef
    return predict(False), predict(True), coef[-1]


def fmt(values):
    return ' '.join(f'{x:.8f}' for x in values)


def score(rows, frozen=None, show=False, details=False):
    per_day = []
    for day in sorted({s.n.day for s in rows}):
        test = [s for s in rows if s.n.day == day]
        train = [s for s in rows if s.n.day != day] if frozen is None else frozen
        if not train:
            continue
        y = np.array([log(s.wait) for s in test])
        cycle = fit(train, test, 'cycle')[0]
        base = fit(train, test, 'unordered')[0]
        pred, rev, slope = fit(train, test, 'ordered')
        loss = np.array([np.mean((v-y)**2) for v in (cycle, base, pred, rev)])
        per_day.append(loss)
        if show:
            print('day', day, 'n', len(test), 'signs -0+', *(sum(s.sign == v for s in test)
                  for v in (-1, 0, 1)), 'slope', fmt([slope]), 'gain', fmt([loss[1]-loss[2]]))
        if details:
            for i, s in enumerate(test):
                print('case', day, s.n.rec, s.w.row, s.n.row, s.r.row, s.sign,
                      fmt([y[i], base[i], pred[i], rev[i], cycle[i]]))
    if not per_day:
        return 'unscored'
    a, b, c, d = np.mean(per_day, axis=0)
    return (f'n {len(rows)} dates {len(per_day)} errors {fmt([a,b,c,d])} '
            f'gain {fmt([b-c])} wins {sum(v[1] > v[2] for v in per_day)}')


def recover(rows, frozen):
    errors, counts = [], Counter()
    for day in sorted({s.n.day for s in rows}):
        train = [s for s in rows if s.n.day != day] if frozen is None else frozen
        test = [s for s in rows if s.n.day == day]
        base = np.mean([s.sign > 0 for s in train])
        p = np.clip(fit(train, test, 'sign')[0], 0, 1)
        y = np.array([float(s.sign > 0) for s in test])
        errors.append([np.mean((y-base)**2), np.mean((y-p)**2)])
        counts.update((int(i), int(j > .5)) for i, j in zip(y, p))
    print('recover Brier fraction, features', fmt(np.mean(errors, axis=0)),
          'TN FP FN TP', *(counts[i, j] for i, j in product(range(2), repeat=2)))


def suspect(x, y):
    def times(c):
        t = [c.t]
        for g in c.gaps:
            t.append(t[-1]+g)
        return t
    a, b = sorted([times(x), times(y)], key=len)
    i, j, hits = 0, 0, 0
    while i < len(a) and j < len(b):
        if abs(a[i]-b[j]) <= D('.001'):
            hits += 1
            i, j = i+1, j+1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    if hits >= 2:
        return True
    if len(a) >= 3:
        for j in range(len(b)-len(a)+1):
            offsets = [v-u for u, v in zip(a, b[j:])]
            if max(offsets)-min(offsets) <= D('.002'):
                return True
    return False


def screens(rows):
    print('outer difference >2ms', score([s for s in rows if s.n.edges[1]-s.n.edges[0] > D('.002')]))
    print('suspect W-N, N-R', sum(suspect(s.w, s.n) for s in rows),
          sum(suspect(s.n, s.r) for s in rows))
    print('without either', score([s for s in rows if not suspect(s.w, s.n)
                                   and not suspect(s.n, s.r)]))
    for sign in (-1, 1):
        direct = [s for s in rows if s.sign == sign and not s.intervening and
                  s.n.t-s.w.end > D('.25') and s.r.end-s.n.end <= 8]
        if direct:
            print('two pauses sign, n, left, right', sign, len(direct),
                  float(median(s.n.t-s.w.end for s in direct)),
                  float(median(s.wait for s in direct)))


def run(panel, frozen, details):
    bounds(panel['primary'], details)
    recover(panel['primary'], frozen['primary'] if frozen is not None else None)
    if frozen is None:
        screens(panel['primary'])
    for name, rows in panel.items():
        fitset = frozen[name] if frozen is not None else None
        print(name, score(rows, fitset, name == 'primary', name == 'primary' and details))
    if frozen is None:
        rows = panel['primary']
        print('training sign slope', fmt([fit(rows, rows, 'ordered')[2]]))
        for day in sorted({s.n.day for s in rows}):
            print('omit', day, score([s for s in rows if s.n.day != day]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('--details', action='store_true')
    p.add_argument('--transfer', action='store_true')
    args = p.parse_args()
    all_rows = list(table(args.root))
    print('Development')
    dev = variants([m for m in all_rows if m.day in DEV])
    run(dev, None, args.details)
    if args.transfer:
        print('Later')
        run(variants([m for m in all_rows if m.day in LATER]), dev, args.details)
        print('May')
        sheets = list(may(args.root))
        panels = variants(sheets)
        run(panels, dev, args.details)
        print('May without two uncertain sheets, original duplicate screen')
        run({k: [s for s in v if s.n.rec not in UNCERTAIN] for k, v in panels.items()},
            dev, args.details)


if __name__ == '__main__':
    main()
