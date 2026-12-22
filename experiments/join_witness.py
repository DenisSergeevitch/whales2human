"""Check one-second wearer-entry evidence independently on the second receiver."""
from statistics import mean
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
MS = 1_000_000  # nanoseconds
SEC = 1000 * MS


def ticks(x):
    return round(Decimal(x or '0') * SEC)


class Row(NamedTuple):
    line: int
    day: str
    tag: str
    start: int
    gaps: tuple
    rec: str
    credit: str

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def load():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    if sha256(args.csv.read_bytes()).hexdigest() != PIN:
        raise ValueError('Expected pinned S19A')
    tags = defaultdict(list)
    with args.csv.open(encoding='utf-8', newline='') as src:
        for line, r in enumerate(csv.DictReader(src), 2):
            n, tag = int(r['nClicks']), r['Tag']
            day = r['Date'][-4:] + '-' + tag[2:5]
            g = tuple(ticks(r[f'ICI{i}']) for i in range(1, min(n, 41)))
            if not g or min(g) <= 0 or len(g) != n-1:
                g = ()
            tags[tag].append(Row(line, day, tag, ticks(r['TsTo']), g, r['REC'],
                                 r['Focal']))
    for tag in tags:
        tags[tag].sort(key=lambda x: (x.start, x.line))
    rows = [x for series in tags.values() for x in series]
    pairs = [(tags[a], tags[b]) for a, b in combinations(sorted(tags), 2)
             if tags[a][0].day == tags[b][0].day]
    print('rows complete >=4 tags dates tag-pairs', len(rows), sum(bool(x.gaps) for x in rows),
          sum(len(x.gaps) >= 3 for x in rows), len(tags), len({x.day for x in rows}), len(pairs))
    return pairs, args.details


def candidates(left, right, ms=2):
    return [(a, b) for a in left if len(a.gaps) >= 3 for b in right
            if len(a.gaps) == len(b.gaps)
            and all(abs(x-y) <= ms*MS for x, y in zip(a.gaps, b.gaps))]


def unique(edges):
    l, r = Counter(x for x, y in edges), Counter(y for x, y in edges)
    return [(x, y) for x, y in edges if l[x] == r[y] == 1]


def linked(rows, other, ms=2):
    whole = unique(candidates(rows, other, ms))
    kept = [(a, b) for a, b in whole
            if any(x != a and abs(a.start-x.start) <= 60*SEC and abs(b.start-y.start) <= 60*SEC
                   and abs((a.start-x.start)-(b.start-y.start)) <= 100*MS for x, y in whole)]
    return len(whole), kept


def counterpart(cue, a, b, stream, width, shift=0):
    if len(cue.gaps) < 2:
        return []
    ref = b.start-a.start+shift*SEC
    choices = []
    for row in stream:
        if row == b or len(row.gaps) != len(cue.gaps):
            continue
        if not 0 < b.start+shift*SEC-row.start <= SEC:
            continue
        if abs(row.start-cue.start-ref) > 50*MS:
            continue
        lags = [t-s for s, t in zip(cue.marks, row.marks)]
        if max(lags)-min(lags) <= width*MS:
            choices.append(row)
    return choices


class Test(NamedTuple):
    a: Row
    b: Row
    cue: Row
    witnesses: list
    decoys: int
    control: list
    known: bool
    previous: Row | None
    check: Row | None


def trials(pairs, ms, counts):
    for l, r in pairs:
        raw, links = linked(l, r, ms)
        counts.update(reciprocal=raw, placed=len(links))
        for x, y in links:
            if {x.credit, y.credit} != {'1.0', '0.0'}:
                continue
            a, b, left, right = (x, y, l, r) if x.credit == '1.0' else (y, x, r, l)
            counts['wearer targets'] += 1
            cues = [z for z in left if z.credit == '0.0' and 0 < a.start-z.start <= SEC]
            if not cues:
                counts['no cue'] += 1
                continue
            counts['multiple'] += len(cues)>1
            c = cues[-1]
            if len(cues)>1 and c.start == cues[-2].start:
                counts['tie'] += 1
                continue
            real = counterpart(c, a, b, right, 2*ms)
            decoy = sum(len(counterpart(c, a, b, right, 2*ms, i)) == 1
                        for i in range(-10, 11) if i)
            controls, marked = [], False
            if len(real)==1:
                w = real[0]
                marked = any(z.rec == w.rec and z.credit == '1.0' for z in right)
                if w.credit in ('0.0', '1.0'):
                    controls = [z.credit == '1.0' for z in right if z not in (w, b)
                                and z.rec == w.rec and len(z.gaps) >= 2
                                and z.credit in ('0.0', '1.0')
                                and abs(z.start-b.start) <= 30*SEC]
            p = [z for z in left if z.credit == '1.0' and 0 < a.start-z.start <= 30*SEC]
            prior = p[-1] if p and p[-1].gaps else None
            check = next((z for u in links if prior in u for z in u if z != prior), None)
            yield Test(a, b, c, real, decoy, controls, marked, prior, check)


def active(row, t):
    return row.start <= t <= row.marks[-1]


def stats(tests, details=False):
    numbers = Counter()
    for e in tests:
        a, b, c, m = e.a, e.b, e.cue, e.witnesses
        numbers.update(n=1, short=int(len(c.gaps)<2), ambiguous=int(len(m)>1),
                       visible=int(len(m)==1), decoys=e.decoys)
        if len(m)==1:
            numbers['visible '+m[0].credit] += 1
            numbers['without mark'] += not e.known
        if e.control:
            val = m[0].credit=='1.0'
            numbers.update(size=1, focal=int(val), baseline=mean(e.control))
            if e.known:
                numbers.update(covered=1, covered_focal=int(val), covered_null=mean(e.control))
        p = e.previous
        if p:
            hit = active(p, c.start)
            mid = sum(active(p, a.start-(2*k+1)*SEC//20) for k in range(10))
            numbers.update(priors=1, active=int(hit), midpoints=mid, ongoing=int(active(p, a.start)))
            if e.check and len(m)==1:
                other = active(e.check, m[0].start)
                numbers.update(checks=1, replicated=int(hit and other), disagreement=int(hit!=other))
        if details:
            print('case', a.line, b.line, c.line, [x.line for x in m], e.decoys,
                  sum(e.control), len(e.control), e.known, p.line if p else None,
                  (hit, mid) if p else None, e.check.line if e.check else None)
    return {k:round(v, 6) for k, v in sorted(numbers.items())}


def one_edit(c, d):
    if not d.gaps or abs(len(c.gaps)-len(d.gaps)) != 1:
        return False
    small, large = sorted((c.marks, d.marks), key=len)
    for i in range(len(large)):
        lags = [t-s for s, t in zip(small, large[:i]+large[i+1:])]
        if max(lags)-min(lags) <= 4*MS:
            return True
    return False


def coverage(tests, pairs, details):
    series = {stream[0].tag:stream for pair in pairs for stream in pair}
    flags, positive = Counter(), Counter()
    for e in tests:
        a, b, c = e.a, e.b, e.cue
        window = [r for r in series[b.tag] if 0 < b.start-r.start <= SEC]
        near = [r for r in window if abs((b.start-r.start)-(a.start-c.start)) <= 50*MS]
        count = [r for r in near if len(c.gaps) == len(r.gaps)]
        edit = [r for r in near if one_edit(c, r)]
        if len(e.witnesses)==1:
            if e.witnesses[0].credit=='1.0':
                positive[b.rec, e.witnesses[0].rec] += 1
            flags['competing starts'] += len(window)>1
        else:
            flags.update(window=int(bool(window)), near=int(bool(near)),
                         count=int(bool(count)), edit=int(bool(edit)))
        flags['other active'] += any(r.credit=='0.0' and r.gaps and r.start < c.start
                                     and active(r, c.start) for r in series[a.tag])
        if details:
            print('coverage', a.line, [r.line for r in window],
                  [r.line for r in near], [r.line for r in count], [r.line for r in edit])
    print('coverage', dict(flags), 'positive B excerpt pair sizes', sorted(positive.values()))


def main():
    pairs, details = load()
    for ms in (2, 1):
        counts = Counter()
        tests = list(trials(pairs, ms, counts))
        print('gap ms', ms, dict(counts))
        print('all', stats(tests, details and ms==2))
        if ms==2:
            coverage(tests, pairs, details)
            for day in sorted({e.a.day for e in tests}):
                print(day, stats([e for e in tests if e.a.day==day]))
                print('omit', day, stats([e for e in tests if e.a.day!=day]))
            last, subset = {}, []
            for e in sorted(tests, key=lambda t:t.a.start):
                if all(z.start-last.get(z.tag, -SEC) >= SEC for z in (e.a, e.b)):
                    last.update({z.tag:z.start for z in (e.a, e.b)})
                    subset.append(e)
            print('disjoint', stats(subset))


if __name__ == '__main__':
    main()
