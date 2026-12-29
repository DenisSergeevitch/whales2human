"""T-2606. Run from a writable directory. Only local source input is clall.txt."""
from bisect import bisect_left as left, bisect_right as right
from collections import Counter
import csv
from fractions import Fraction
import hashlib
from itertools import product
from math import isfinite
from statistics import median, mean
import sys

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 1000000
OFFSETS = {'sw03_253': {'ab': 582550000, 'ac': 2363910000, 'bc': 1781360000},
           'sw18_140': {'ab': 2093460000}, 'sw19_241': {'ab': 4230110000},
           'sw19_255': {'bc': 3092000000}, 'sw19_259': {'ab': 3804000000}}


class List:
    def __init__(self, rows):
        rows.sort(key=lambda r: r[0])
        self.t, self.z = zip(*rows)
        self.starts, self.fast, self.holes = [], [], []
        length = 0
        for a, b in zip(self.t, self.t[1:]):
            if b-a > 10*S:
                self.holes.append(b)
            if 0 < b-a < 50000:
                if not length:
                    start = a
                length += 1
                self.fast.append(b)
                if length == 10:
                    self.starts.append(start)
            else:
                length = 0

    def rapid(self, lo, hi):
        return left(self.fast, lo) < right(self.fast, hi)

    def prior(self, x):
        i, j = left(self.t, x-10*S), left(self.t, x)
        if i >= j or self.t[j-1] < x-2*S or not self.z[j-1] >= 300:
            return None
        return self.z[j-1], self.z[j-1]-self.z[i]

    def pace(self, end):
        t = self.t[left(self.t, end-10*S):left(self.t, end)]
        gaps = [b-a for a, b in zip(t, t[1:]) if 250000 <= b-a <= 1500000]
        # Twice the median, to keep half microseconds exact.
        return int(2*median(gaps)) if len(gaps) >= 5 else None

    def label(self, x):
        if self.t[0] > x-90*S or right(self.holes, x-90*S) < right(self.holes, x):
            return 'coverage'
        i = left(self.starts, x)
        if i and self.starts[i-1] > x-30*S:
            return 'close'
        return 'repeat' if i and self.starts[i-1] >= x-90*S else 'single'


def load(path):
    tags = {k+c: [] for k in OFFSETS for pair in OFFSETS[k] for c in pair}
    names = {('"'+k+'"').encode(): v for k, v in tags.items()}
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != SHA:
            raise ValueError('Wrong S429C version')
        f.seek(0)
        next(f)
        for line in f:
            _, t, name, z = line.split()
            if name in names:
                names[name].append((round(float(t)*S), float('nan') if z == b'NA' else float(z)))
    return {k: List(v) for k, v in tags.items()}


def history(a, b, x, u):
    label = a.label(x)
    if label in ('coverage', 'close'):
        return label, None
    if not a.prior(x) or not a.pace(x):
        return 'A-history', None
    prev, p, q = b.prior(u), b.pace(u), b.pace(u-10*S)
    if not prev or not isfinite(prev[1]) or not p or not q:
        return 'B-history', None
    if b.rapid(u-5*S, u+S):
        return 'B-rapid', None
    return label, (u, *prev, p, q)


def anchors(a, b, delta, guard):
    last = -10**18
    for i, t in enumerate(a.starts, 1):
        if t < last+30*S:
            yield i, 'thin', None
            continue
        last = t
        u = t+delta
        label, state = history(a, b, t, u)
        if guard and state:
            # One predecessor suffices at each window start. No later marks.
            def cut(rec, start, end):
                lo = max(0, left(rec.t, start)-1)
                hi = right(rec.t, end)
                return list(zip(rec.t[lo:hi], rec.z[lo:hi]))
            aa = List(cut(a, t-120*S, t+S))
            bb = cut(b, u-20*S, u+S)
            assert t in aa.starts and history(aa, List(bb), t, u) == (label, state)
            # Veto through +1 inclusive, but the prior intervals must be invariant.
            altered = List(bb+[(u+S, 300)])
            assert (altered.pace(u), altered.pace(u-10*S)) == state[-2:]
        yield i, label, state


def match(groups):
    edges = []
    for i, (t, z, v, p, _) in groups['repeat'].items():
        for j, (u, h, w, f, _) in groups['single'].items():
            if 30*S <= abs(t-u) <= 1800*S and abs(z-h) <= 150 and abs(v-w) <= 15 and abs(p-f) <= 300000:
                cost = abs(t-u)/(1800*S)+abs(z-h)/150+abs(p-f)/300000+abs(v-w)/15
                edges.append((cost, i, j))
    used = set()
    for _, i, j in sorted(edges):
        if i not in used and j not in used:
            used.update([i, j])
            yield i, j


def changes(b, state):
    u, _, _, p, q = state
    y = b.pace(u+13*S)
    return ((Fraction(p-y, p) if y else None), Fraction(q-p, q),
            b.rapid(u+S+1, u+13*S))


def trials(data, date, shift, counts):
    for (i, j), offset in OFFSETS[date].items():
        delay = offset+shift*S
        for src, dst, delta in [(i, j, -delay), (j, i, delay)]:
            a, b = data[date+src], data[date+dst]
            groups = {'repeat': {}, 'single': {}}
            for k, name, state in anchors(a, b, delta, shift == 0):
                counts[src+dst, name] += 1
                if state:
                    groups[name][k] = state
            for r, s in match(groups):
                yr, lr, fr = changes(b, groups['repeat'][r])
                ys, ls, fs = changes(b, groups['single'][s])
                missing = ('R' if yr is None else '')+('S' if ys is None else '')
                row = dict(date=date, direction=src+dst, repeat=r, single=s, missing=missing,
                           rapid=int(fr or fs), lead_pp=round(100*float(lr-ls), 6))
                if not missing:
                    win = 0.5 if yr == ys else int(yr > ys)
                    rival = 0.5 if yr == ys or lr == ls else int((yr > ys) == (lr > ls))
                    row.update(post_pp=round(100*float(yr-ys), 6), win=win, rival=rival)
                yield row

def save(name, rows):
    with open(name+'.csv', 'w', newline='', encoding='ascii') as f:
        writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in rows for k in r),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(path):
    data = load(path)
    ledger, stats, flow = [], [], []
    for shift in (0, -2, -1, 1, 2):
        for date in OFFSETS:
            counts = Counter()
            matched = list(trials(data, date, shift, counts))
            if shift == 0:
                ledger.extend(matched)
                flow.extend(dict(date=date, direction=d, gate=g, n=n)
                            for (d, g), n in sorted(counts.items()))
            for check in ([0, 1] if shift == 0 else [0]):
                sample = [r for r in matched if not check or not r['rapid']]
                complete = [r for r in sample if not r['missing']]
                n = len(complete)
                wins = sum(r['win'] for r in complete)
                stats.append(dict(date=date, shift=shift, clean=check, matched=len(sample),
                                  n=n, wins=wins, rival=sum(r['rival'] for r in complete),
                                  **{k: round(mean(r[k] for r in complete), 6) if n else ''
                                     for k in ['post_pp', 'lead_pp']}))
    save('matches', ledger)
    save('results', stats)
    save('gates', flow)
    for shift, clean in [(0, 0), (0, 1), (-2, 0), (-1, 0), (1, 0), (2, 0)]:
        rows = [r for r in stats if r['shift'] == shift and r['clean'] == clean and r['n'] >= 5]
        if not rows:
            print(shift, clean, 'no qualifying groups')
            continue
        frac = [Fraction(int(2*r['wins']), 2*r['n']) for r in rows]
        print('shift, clean, dates', shift, clean, len(rows), 'wins, rival, post pp, lead pp',
              round(float(mean(frac)), 5), round(mean(r['rival']/r['n'] for r in rows), 5),
              round(mean(r['post_pp'] for r in rows), 5), round(mean(r['lead_pp'] for r in rows), 5))
        if shift == clean == 0:
            drop = [mean(frac[:i]+frac[i+1:]) for i in range(len(rows)) if len(rows) > 1]
            print('omit each', [round(float(v), 5) for v in drop])
            centered = [v-Fraction(1, 2) for v in frac]
            tails = sum(sum(x*y for x, y in zip(centered, signs)) >= sum(centered)
                        for signs in product([-1, 1], repeat=len(rows)))
            print('flips', tails, 'of', 2**len(rows))
            print('bounds', [round(mean((r['wins']+k*(r['matched']-r['n']))/r['matched']
                                       for r in rows), 5) for k in [0, 1]])


if __name__ == '__main__':
    main(sys.argv[1])
