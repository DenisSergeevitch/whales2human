"""Two future gaps from one prediction. Worksheet times in us, errors in ms."""
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import math
import sys

import numpy as np
import openpyxl


def read(folder):
    f = folder / 'peerj-13-19614-s011.xlsx'
    assert sha256(f.read_bytes()).hexdigest() == (
        'c9c05d45a5942838c5317c60002eb5a9da7392ccb6b1b793a41e412d2c286fd2')
    book = openpyxl.load_workbook(f, read_only=True, data_only=True)
    ref = defaultdict(list)
    for r in list(book['IPI'].values)[1:]:
        if r[6] is not None:
            ref[r[0]].append(r[6])
    groups, keys, suspect = defaultdict(dict), defaultdict(set), set()
    ipi, matches = {}, set()
    for i, row in enumerate(book['ICI'].values, 1):
        if i == 1:
            continue
        name, duration, day, obs, size, pulse, _, t = row[:8]
        if pulse is not None:
            length = duration and (duration.minute*60+duration.second)
            assert not duration or not duration.hour
            key = day.strftime('%Y%m%d'), name, length, obs, size
            keys[name].add(key)
            block = i
            points = groups[key][block] = []
            ipi[block] = pulse
            if any(abs(v-pulse) <= .010000001 for v in ref[name]):
                matches.add(block)
        if t is not None:
            u = round(t*1e6)
            assert not points or u > points[-1][0]
            points.append((u, i))
            if length and u > length*10**6:
                suspect.add(key[1])
    book.close()
    return groups, ipi, matches, suspect | {k for k in keys if len(keys[k]) > 1}


def rhythm(h):
    if len(h) != 4:
        return
    lo, m, hi = sorted(v[0]-u[0] for u, v in zip(h, h[1:]))
    if 250000 <= lo and hi <= 1400000 and 5*lo >= 4*m and 5*hi <= 6*m:
        return m


@dataclass
class Call:
    key: tuple
    a: int
    b: int
    t: int
    lines: tuple
    state: str
    values: tuple
    strict: bool
    spaced: bool

    def log(self):
        print('trial', self.key[0], self.a, self.b, *self.lines, self.state,
              *self.values, int(self.strict), int(self.spaced))


def issue(key, tracks, ipi, matches, suspect, counts):
    for b, series in tracks.items():
        others = {a: v for a, v in tracks.items() if a != b}
        for j, (t, _) in enumerate(series):
            if t+3000000 > key[2]*10**6:
                counts['edge'] += 1
                continue
            hb = series[max(j-3, 0):j+1]
            p = rhythm(hb)
            if not p or (j+1 < len(series) and series[j+1][0] <= t+20000):
                counts['B history or buffer'] += 1
                continue
            choices = []
            for a, v in others.items():
                k = bisect_right(v, (t+20000, math.inf))
                h = v[max(0, k-4):k]
                q = rhythm(h)
                if not q or not 5000 <= t-h[-1][0] <= q:
                    continue
                d = sorted(x-y for x, _ in h for y, _ in hb)
                if min(map(abs, d)) <= 2000 or any(y-x <= 5000 for x, y in zip(d, d[2:])):
                    continue
                choices.append((h[-1][0], a, q, h))
            choices.sort(reverse=True)
            if not choices or (len(choices) > 1 and choices[1][0] == choices[0][0]):
                counts['no unique A'] += 1
                continue
            z, a, q, ha = choices[0]
            target = series[j+1:j+3]
            y = target[0][0]-t if target else -1
            w = target[1][0]-target[0][0] if len(target) == 2 else -1
            state = 'ok'
            if min(y, w) < 0:
                state = 'missing'
            elif min(y, w) < 150000 or max(y, w) > 1500000:
                state = 'outside'
            elif any(abs(x-v) <= 2000 for x, _ in target for s in others.values() for v, _ in s):
                state = 'disputed'
            counts[state] += 1
            ids = tuple(r for _, r in ha+hb+target) + (-1,)*(2-len(target))
            values = p, t-hb[-2][0], q, t-z, y, w
            yield Call(key, a, b, t, ids, state, values, key[1] not in suspect and
                       {a, b} <= matches, min(ipi[a], ipi[b]) >= 2 and abs(ipi[a]-ipi[b]) >= .5-1e-10)


def gaps(data):
    p, last, q, age, y, w = np.array([r.values for r in data]).T / 1000
    x = 10*np.sin(2*np.pi*(age+last)/q)
    v = 10*np.sin(2*np.pi*(age+p)/q)
    single = 10*np.sin(2*np.pi*last/p)

    def loss(c, a=0, b=0):
        return (abs(c+a-y)+abs(c+b-w))/2

    def floor(c, cap):
        return np.maximum(abs((y+w)/2-c), abs(y-w)/2-cap)

    score = np.array([loss(last), loss(last, x, -x), loss(p), loss(p, v, -v),
                      loss(last, -x, x), loss(last, x, x), loss(last, single, -single),
                      floor(last, np.inf), floor(last, 10), floor(p, np.inf), floor(p, 10),
                      abs(last-y), abs(last+x-y), abs(last-w), abs(last-x-w)]).T
    return score, x, last, y, w


def panel(rows, label, rng):
    n = len(rows)
    keep = [r for r in rows if r.state == 'ok']
    if not keep:
        print('empty', label, n)
        return
    score, x, last, y, w = gaps(keep)
    gain = score[:, :1]-score[:, 1:]
    d = gain[:, 0]
    print('score', label, n, len(keep), len(set(i for r in keep for i in r.lines[-2:])),
          int(sum(d > 1e-8)), int(sum(d < -1e-8)), *score.mean(0))
    if rng is None:
        return
    k = np.argmin(d)
    print('miss', label, keep[k].lines, x[k], y[k], w[k], last[k], d[k])
    null = np.zeros(999)
    slots = defaultdict(list)
    for i, r in enumerate(keep):
        slots[r.a, r.b].append(i)
    for pair in sorted(slots):
        ids = slots[pair]
        idx = (np.arange(len(ids))[None, :]-rng.integers(len(ids), size=(999, 1))) % len(ids)
        u = x[ids][idx]
        null += (score[ids, 0]-(abs(last[ids]+u-y[ids])+abs(last[ids]-u-w[ids]))/2).sum(1)
    lost = [r for r in rows if r.state != 'ok']
    risk = med = 0.
    if lost:
        risk = sum(abs(gaps(lost)[1]))
        med = sum(max(10, abs(r.values[0]-r.values[1])/1000) for r in lost)
    bounds = np.array([d.sum()-risk, d.sum()+risk, gain[:, 7].sum()+10*len(lost),
                       gain[:, 9].sum()+med])/n
    print('bounds', label, *bounds)
    return score.mean(0), bounds, null/len(keep)


def disjoint(rows, reverse):
    used = set()
    for r in sorted(rows, key=lambda x: (x.key, x.t, x.lines[7]), reverse=reverse):
        if r.state == 'ok' and used.isdisjoint(r.lines):
            used.update(r.lines)
            yield r


def run(folder, april):
    groups, ipi, matches, suspect = read(folder)
    days = defaultdict(list)
    counts = defaultdict(Counter)
    for key, tracks in groups.items():
        day = key[0]
        if (day >= '20240401') != april:
            continue
        if not all(key):
            counts[day]['key'] += sum(map(len, tracks.values()))
            continue
        days[day].extend(issue(key, tracks, ipi, matches, suspect, counts[day]))
    rng = np.random.default_rng(421)
    total = []
    for day in sorted(days):
        rows = days[day]
        print('flow', day, dict(counts[day]))
        for r in rows:
            r.log()
        result = panel(rows, day, rng)
        if result is None:
            continue
        total.append(result)
        for label in ('strict', 'spaced'):
            panel([r for r in rows if getattr(r, label)], day+'-'+label, None)
        for rev in (False, True):
            panel(list(disjoint(rows, rev)), day+('-reverse' if rev else '-forward'), None)
    if total:
        avg, bound, null = [np.mean(block, axis=0) for block in zip(*total)]
        print('average', len(total), *avg)
        print('advantage bounds', *bound)
        print('rotation', (1+(null >= avg[0]-avg[1]-1e-8).sum())/1000)
        if len(total) > 1:
            print('omit', *(((avg[0]-avg[1]) * len(total) - (s[0]-s[1])) /
                  (len(total)-1) for s, _, _ in total))


if __name__ == '__main__':
    run(Path(sys.argv[1]), '--april' in sys.argv)
