"""T02 #420. Partition the gain change in #381. All times are integer ns."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean

MS = 10**6
DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
FILES = {
    'S01/sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
    'S19A/retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
}


def log(*args):
    print(*args, file=sys.stderr)


@dataclass(frozen=True)
class Series:
    line: int
    role: int
    t: int
    first: int
    end: int


def read(root):
    def ns(s):
        return round(Decimal(s)*10**9)
    blocks = defaultdict(list)
    for name, pin in FILES.items():
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError('Unexpected input '+name)
        with path.open(encoding='utf-8-sig', newline='') as f:
            for i, x in enumerate(csv.DictReader(f), 2):
                rec = x['REC']
                if not (rec[:6] in DEV if name.startswith('S01') else x['Tag'] == 'sw103a'):
                    continue
                t = ns(x['TsTo'])
                gaps = [ns(x[f'ICI{k}']) for k in range(1, int(x['nClicks']))]
                blocks[rec].append(Series(i, int(x['Whale']), t, gaps[0] if gaps else 0,
                                          t + sum(gaps)))
    return blocks


@dataclass(frozen=True)
class Row:
    rec: str
    ids: tuple
    who: str
    sign: int
    p: float
    q: float
    lag: int
    lead: int
    gap: int
    active: int

    @property
    def group(self):
        return 'W' if self.lag >= 1000*MS else 'S' if self.lead < 300*MS else 'R'

    @property
    def gain(self):
        y = self.who == 'B'
        return (self.p-y)**2 - (self.q-y)**2

    def export(self):
        print(self.rec[:6], *self.ids, self.who, self.sign, f'{self.p:.12f}', f'{self.q:.12f}',
              self.lag, self.lead, self.gap, self.active, self.group, f'{self.gain:.12f}', sep='\t')


def cases(rec, series, counts):
    seq = sorted(series, key=lambda a: (a.t, a.line))
    freq = Counter(a.t for a in seq)
    for i, a in enumerate(seq):
        past = [v for v in seq[:i] if a.t-v.t <= 30000*MS]
        own = [v for v in past if v.role == a.role]
        other = [v for v in past if v.role != a.role]
        if i == len(seq)-1:
            counts['last'] += 1
            continue
        nxt = seq[i+1]
        if any(freq[v.t] != 1 for v in past+[a, nxt]):
            counts['ties'] += 1
            continue
        if not own or not other:
            counts['history'] += 1
            continue
        old, b = own[-1], other[-1]
        if not (0 < old.first < a.t-old.t and 0 < a.first <= 500*MS):
            counts['opening'] += 1
            continue
        lag = nxt.t-a.t
        if not a.first+100*MS <= lag <= 8000*MS:
            counts['time'] += 1
            continue
        recent = past[-5:]+[a]
        p = (1+sum(v.role == b.role for v in recent))/(2+len(recent))
        prior = [v for v in other[:-1] if v.role == b.role]
        sign = 0
        if prior:
            ta, tb = 2*a.t-old.t, 2*b.t-prior[-1].t
            sign = (tb < ta) - (ta < tb)
        odds = 1.5**sign
        q = odds*p/(1-p+odds*p)
        who = 'A' if nxt.role == a.role else 'B' if nxt.role == b.role else 'C'
        counts['scored'] += 1
        yield Row(rec, (a.line, old.line, b.line, nxt.line), who, sign, p, q, lag,
                  lag-a.first, nxt.t-a.end, b.end-a.t-a.first)


def decomposition(rows):
    kept = [r.gain for r in rows if r.group == 'W']
    if not kept:
        raise ValueError('Missing W reference')
    w = fmean(kept)
    removed = [r for r in rows if r.group != 'W']
    short = [r for r in removed if r.group == 'S']
    d = fmean(r.gain for r in rows)-w
    s = sum(r.gain-w for r in short)/len(rows)
    expected = d*len(short)/len(removed) if removed else 0.
    return d, s, d-s, expected


def panel(rows, tags, label):
    daily = {}
    for tag in tags:
        part = [r for r in rows if r.rec.startswith(tag)]
        daily[tag] = decomposition(part)
        log(label, tag, 'S R W by A B C',
            *[tuple(sum(r.who == who and r.group == g for r in part) for who in 'ABC')
              for g in 'SRW'], 'D S R expected', *(f'{v:+.9f}' for v in daily[tag]))
    for group in 'SRW':
        x = [r for r in rows if r.group == group]
        log(label, group, len(x), 'A B C', *[sum(r.who == w for r in x) for w in 'ABC'],
            'overlap, short pause, later by A B C',
            *[tuple(sum(r.who == w and (0 if r.gap < 0 else 1 if r.gap < 300*MS else 2) == k
                        for r in x) for w in 'ABC') for k in range(3)],
            'prior B active', sum(r.active >= 0 for r in x),
            'B next among active', sum(r.active >= 0 and r.who == 'B' for r in x))
    def report(omit=None):
        result = list(map(fmean, zip(*(v for k, v in daily.items() if k != omit))))
        log(label, 'omit', omit or '-', *(f'{v:+.9f}' for v in result))
        return result
    d, s, _, ref = report()
    if len(tags) == 1:
        return
    omissions = [report(k) for k in tags]
    short = [r for r in rows if r.group == 'S']
    enough = len(short) >= 20 and len({r.rec[:6] for r in short}) >= 3 and d > 0
    passes = s >= d/2 and s > ref and all(y >= x/2 for x, y, *_ in omissions if x > 0)
    log(label, 'inconclusive' if not enough else 'candidate' if passes else 'retire')
    largest = Counter(r.rec for r in rows).most_common(1)[0][0]
    sub = [r for r in rows if r.rec != largest]
    parts = [[r for r in sub if r.rec.startswith(t)] for t in tags]
    if all(any(r.group == 'W' for r in part) for part in parts):
        log(label, 'without largest REC', largest, len(sub),
            *(f'{v:+.9f}' for v in map(fmean, zip(*(decomposition(x) for x in parts)))))
    else:
        log(label, 'largest REC removal loses a W date', largest)


def main(root):
    blocks = read(root)
    export = []
    for tags, expected, label in [(DEV, [(1384, 740, .008771), (1136, 548, -.000681)], 'S01'),
                                   (['sw103a'], [(44, 26, .006815), (38, 20, -.003951)], 'S19A')]:
        counts = Counter()
        rows = [r for rec, seq in blocks.items() if rec[:6] in tags for r in cases(rec, seq, counts)]
        for part, (n, hits, gain) in zip((rows, [r for r in rows if r.group == 'W']), expected):
            groups = [[r.gain for r in part if r.rec.startswith(t)] for t in tags]
            actual = fmean(map(fmean, groups))
            if (len(part) != n or sum(r.who == 'B' for r in part) != hits
                    or abs(actual-gain) > .00000051):
                raise ValueError('Check #381 before interpreting the partition')
            log(label, 'parent', len(part), hits, f'{actual:+.9f}')
        log(label, counts, 'scored RECs', len({r.rec for r in rows}))
        panel(rows, tags, label)
        export.extend(rows)
    for r in sorted(export, key=lambda v: (v.rec[:6], v.ids[0])):
        r.export()


if __name__ == '__main__':
    main(Path(sys.argv[1]))
