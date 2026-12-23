"""T02 #1240. Forecast a marked return's gaps from older and newer openings."""
import argparse
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from statistics import fmean

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'onset-order'))
from score import DEV, MS, read  # #1224's pinned CSV reader, run this file with -I

SEC = 1000 * MS
TYPES = 'PRU'


def may(root):
    data = {}
    manifest = Path(__file__).parents[1] / 'inputs.sha256'
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith('S04/'):
            continue
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (not set(sheet.col_values(1)[1:]) <= {0, 1}
                or path.stem in {'sw140b_Coda_27', 'sw143a_Coda_8'}):
            print('omit', path.stem, sheet.nrows-1)
            continue
        data[path.stem] = {}
        for k in range(1, sheet.nrows):
            row = sheet.row_values(k)
            t = tuple(round(x*SEC) for x in row[4:] if x != '')
            assert len(t) == row[0] and list(t) == sorted(set(t))
            data[path.stem][k+1] = int(row[1]), t
    return data


def different(a, b):
    return any(5*max(x, y) > 6*min(x, y) for x, y in zip(a, b))


def gaps(t, n):
    return tuple(y-x for x, y in pairwise(t[:n+1]))


def conflict(marks, i, times, end):
    for t in times:
        lo = bisect_left(marks, (t-2*MS, -1))
        hi = bisect_right(marks, (min(t+2*MS, end), float('inf')))
        if any(j != i for _, j in marks[lo:hi]):
            return True
    return False


def decide(rows, marks, k, n):
    b, t = rows[k]
    now = t[0]
    prior = sorted((v[0], i, r) for i, (r, v) in rows.items()
                   if now-16*SEC <= v[0] < now)
    freq = Counter(v[0] for r, v in rows.values())
    if freq[now] != 1:
        return 'tie B'
    other = [(s, i, r) for s, i, r in prior if r != b]
    if not other or now-other[-1][0] > 8*SEC:
        return 'no recent A'
    _, latest, a = other[-1]
    aa = [i for _, i, r in prior if r == a]
    bb = [i for _, i, r in prior if r == b]
    if len(aa) < 2 or not bb:
        return 'missing history'
    old, own = aa[-2], bb[-1]
    def clean(i, before):
        v = rows[i][1]
        return (freq[v[0]] == 1 and len(v) > n and v[n] < before
                and not conflict(marks, i, v[:n+1], now))

    u, v, w = [rows[i][1] for i in (own, old, latest)]
    if any(freq[x[0]] > 1 for x in (u, v, w)):
        return 'tie history'
    if any(len(x) <= n or x[n] >= now for x in (u, v, w)) or v[n] >= w[0]:
        return 'unfinished history'
    if not (clean(own, now) and clean(old, w[0]) and clean(latest, now)
            and not conflict(marks, k, t[:1], now)):
        return 'conflict'
    x, y, z = (gaps(h, n) for h in (u, v, w))
    back = False
    if len(aa) >= 3 and clean(aa[-3], v[0]):
        earlier = gaps(rows[aa[-3]][1], n)
        back = different(earlier, y) and not different(earlier, z) and different(y, z)
    return (a, b), (own, old, latest, k), x, y, z, now-v[n], now-w[n], u[0] > v[n], back


@dataclass
class Case:
    rec: str
    now: int
    roles: tuple
    ids: tuple
    own: tuple
    old: tuple
    latest: tuple
    age: int
    lead: int
    intervening: bool
    back: bool
    target: tuple

    @property
    def day(self):
        return self.rec[2:5]

    @property
    def changed(self):
        return different(self.old, self.latest)

    def loss(self, kind='', cue=None, shape=False):
        x = self.own
        def scale(t):
            return [g*sum(x)/sum(t) for g in t]

        guess = x
        if kind:
            z = scale(self.latest)
            h = x if cue is None else cue
            if kind == 'P':
                h = scale(h)
            if kind == 'R':
                h = scale(h)[::-1]
            guess = [(8*b+a+c)/10 for b, a, c in zip(x, z, h)]
        if shape:
            return 100*fmean(abs(g/sum(guess)-v/sum(self.target))
                             for g, v in zip(guess, self.target))
        return fmean(abs(g-v) for g, v in zip(guess, self.target))/MS


def sample(data, n=3, shift=0, details=False):
    counts, issued, cases = Counter(), Counter(), []
    for rec, raw in sorted(data.items()):
        rows = {i: (r, tuple(x+(shift*MS if r != 1 else 0) for x in t))
                for i, (r, t) in raw.items()}
        marks = sorted((x, i) for i, (_, t) in rows.items() for x in t)
        for k, (_, t) in rows.items():
            d = decide(rows, marks, k, n)
            if n == 3 and shift == 0:
                masked = {i: (r, u[:bisect_right(u, t[0])])
                          for i, (r, u) in rows.items() if u[0] <= t[0]}
                assert d == decide(masked, [p for p in marks if p[0] <= t[0]], k, n)
            if isinstance(d, str):
                counts[d] += 1
                continue
            case = Case(rec, t[0], *d, gaps(t, n))
            if len(t) <= n:
                status = 'short'
            elif conflict(marks, k, t[:n+1], float('inf')):
                status = 'contested'
            else:
                status = 'scored'
                cases.append(case)
            issued[case.day, case.changed, status] += 1
            if details:
                print('row', rec, *case.roles, *case.ids, status, case.changed,
                      round(case.age/SEC, 4), round(case.lead/SEC, 4), case.intervening,
                      case.back, *([round(case.loss(k, case.old)-case.loss('C'), 5)
                                    for k in TYPES] if status == 'scored' else []))
    print('screen', n, shift, sum(counts.values())+sum(issued.values()), counts)
    print('issued by day, changed, status', sum(issued.values()), issued)
    return cases


def report(label, rows, shape=False, strict=False):
    blocks = defaultdict(list)
    for w in rows:
        blocks[w.rec, w.roles].append(w)
    movable = sum(len(g) for g in blocks.values() if len(g) > 1)
    dates, wins = defaultdict(list), {k: Counter() for k in TYPES}
    for group in blocks.values():
        if strict and len(group) < 2:
            continue
        for w in group:
            c = w.loss('C', shape=shape)
            result = [w.loss(shape=shape), c]
            for k in TYPES:
                m = w.loss(k, w.old, shape)
                wins[k]['win' if m < c-1e-9 else 'loss' if m > c+1e-9 else 'tie'] += 1
                # For each row the complete set of rotations visits each old cue once.
                result.extend((m, w.loss(k, w.latest, shape),
                               fmean(w.loss(k, z.old, shape) for z in group
                                     if not strict or w is not z)))
            dates[w.day].append(result)
    means = [[fmean(col) for col in zip(*day)] for day in dates.values()]
    print(label, sum(map(len, dates.values())), len(dates),
          len({k[0] for k, g in blocks.items() if not strict or len(g) > 1}), movable,
          *(f'{fmean(c):.6f}' for c in zip(*means)))
    print('M vs C', *(dict(wins[k]) for k in TYPES))


def panel(name, data, details):
    print(name)
    rows = sample(data, details=details)
    report(name, rows)
    for day in sorted({rec[2:5] for rec in data}):
        report(day, [w for w in rows if w.day == day])
    report('changed', [w for w in rows if w.changed])
    back = [w for w in rows if w.back]
    report('return', back)
    print('post-score diagnostics')
    report('shape', rows, shape=True)
    report('strict', rows, strict=True)
    report('strict-return', back, strict=True)
    report('two-label', [w for w in rows if len({r for r, _ in data[w.rec].values()}) == 2])
    print('unique old overall and on return',
          *(len({(w.rec, w.ids[1]) for w in g}) for g in (rows, back)))
    for day in sorted({w.day for w in back}):
        report('return-minus-'+day, [w for w in back if w.day != day])
    if name != 'S01':
        return
    for day in sorted({w.day for w in rows}):
        report('omit'+day, [w for w in rows if w.day != day])
    report('omit-FORK', [w for w in rows if w.day not in ('078', '085')])
    report('lead250', [w for w in rows if w.lead >= 250*MS])
    report('age5', [w for w in rows if w.age >= 5*SEC])
    for flag in (True, False):
        report('interveningB='+str(flag), [w for w in rows if w.intervening == flag])
    for sign in (-2, 2):
        report('shift'+str(sign), sample(data, shift=sign))
    report('four', sample(data, n=4))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    print('label rows dates excerpts movable own C P-M P-L P-rot R-M R-L R-rot U-M U-L U-rot')
    panel('S01', read(args.root/'S01.csv', DEV), args.details)
    panel('103a', read(args.root/'S19A.csv', ['103a']), args.details)
    panel('May', may(args.root), args.details)
    alt = read(args.root/'S19A.csv', DEV, retagged=True, collapse_zeros=True)
    for rec in ('sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'):
        print('omit', rec, len(alt.pop(rec)))
    panel('alternate', alt, args.details)
