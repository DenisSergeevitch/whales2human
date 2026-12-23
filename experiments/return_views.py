"""Audit two views of the same cue without requiring a matched reply. See return-views-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
EPS = D('.1')


@dataclass(frozen=True)
class Mark:
    row: int
    day: str
    tag: str
    rec: str
    t: D
    focal: int | None
    number: int
    gaps: tuple


def load(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Use the S19A version pinned in SOURCES.md')
    marks = []
    with path.open(encoding='utf8', newline='') as fp:
        for row, r in enumerate(csv.DictReader(fp), 2):
            d, m, y = r['Date'].split('-')
            m = {'מרץ': '03', 'מאי': '05'}.get(m, m)
            day = f'{y}-{m}-{d}'
            n = int(r['nClicks'])
            gaps = tuple(D(r[f'ICI{i}'] or '0') for i in range(1, min(n, 41)))
            if len(gaps) != n-1 or not gaps or min(gaps) <= 0:
                gaps = ()
            marks.append(Mark(row, day, r['Tag'], r['REC'], D(r['TsTo']),
                              {'1.0': 1, '0.0': 0, '': None}[r['Focal']], int(r['Whale']), gaps))
    return marks


def matches(marks):
    groups, hits = defaultdict(list), defaultdict(list)
    bad = set()
    for m in marks:
        if len(m.gaps) >= 3:
            groups[m.day, len(m.gaps)].append(m)
    for same in groups.values():
        for a, b in combinations(same, 2):
            if a.tag == b.tag or any(abs(x-y) > D('.002') for x, y in zip(a.gaps, b.gaps)):
                continue
            hits[a, b.tag].append(b)
            hits[b, a.tag].append(a)
            if a.focal == b.focal == 1:
                bad.update((a, b))
    links = {(a, tag): bs[0] for (a, tag), bs in hits.items()
             if len(bs) == 1 and len(hits[bs[0], a.tag]) == 1}
    return links, bad, hits


def anchor(a, b, pairs, sign=-1, shift=0):
    options = [(x, y) for x, y in pairs
               if 0 < sign*(x.t-a.t) <= 60 and 0 < sign*(y.t-b.t) <= 60
               and abs((y.t-b.t)-(x.t-a.t)-shift) <= EPS]
    return min(options, key=lambda p: abs(p[0].t-a.t)) if options else ()


def around(origin, series, role, number=None):
    def accepts(x):
        return x.focal is None or (x.focal == role and (number is None or x.number == number))

    if any(x != origin and x.t == origin.t and accepts(x) for x in series):
        return [], None
    past = [x for x in series if 0 < origin.t-x.t <= 15 and accepts(x)]
    future = [x for x in series if 0 < x.t-origin.t <= 8 and accepts(x)]
    if past and (past[-1].focal is None or (len(past) > 1 and past[-1].t == past[-2].t)):
        past = []
    elif len(past) > 1 and (past[-2].focal is None or (len(past) > 2 and past[-2].t == past[-3].t)):
        past = past[-1:]
    if future and (future[0].focal is None or (len(future) > 1 and future[0].t == future[1].t)):
        future = []
    return past[-2:], future[0] if future else None


def predict(origin, history):
    if len(history) < 2:
        return None
    return 2*history[-1].t-history[-2].t <= origin.t+2


@dataclass
class Case:
    a: Mark
    b: Mark
    x: Mark
    y: Mark
    u: D
    v: D
    mismatch: bool
    robust: bool
    matched: bool
    strict: bool
    p: bool | None
    q: bool | None


def assess(a, b, left, right, links, bad, prev, later, label, details):
    past, x = left
    other, y = right
    if x is None or y is None:
        return None
    u, v = x.t-a.t, y.t-b.t
    miss = (u <= 2) != (v <= 2)
    robust = miss and min(abs(u-2), abs(v-2)) >= EPS
    strict = a.rec == x.rec and b.rec == y.rec and y not in bad and bool(later)
    xb = links.get((x, b.tag))
    ya = links.get((y, a.tag))
    if xb and abs(xb.t-b.t-u) > EPS:
        xb = None
    if ya and abs(ya.t-a.t-v) > EPS:
        ya = None
    p, q = predict(a, past), predict(b, other)
    if details:
        print(label, a.day, a.tag, b.tag, 'cue', a.row, b.row, 'returns', x.row, y.row,
              'wait', u, v, 'mismatch', miss, 'robust', robust, 'strict', strict,
              'cross-rows', xb and xb.row, ya and ya.row, 'prior', [r.row for r in past],
              [r.row for r in other], 'predict', p, q, 'anchors',
              [m.row for m in prev], [m.row for m in later])
    return Case(a, b, x, y, u, v, miss, robust, xb == y, strict, p, q)


def report(name, cases):
    print(name, 'n', len(cases), 'distinct targets', len({c.x for c in cases}),
          len({c.y for c in cases}), 'linked', sum(c.matched for c in cases),
          'disagree', sum(c.mismatch for c in cases), 'robust', sum(c.robust for c in cases),
          'wait floor ms', round(mean(500*abs(c.u-c.v) for c in cases), 4) if cases else None)
    dual = [c for c in cases if c.p is not None and c.q is not None]
    print('paired forecasts', len(dual), 'predictions differ', sum(c.p != c.q for c in dual),
          'targets differ', sum(c.mismatch for c in dual),
          'A hits pace/early/late', sum(c.p == (c.u <= 2) for c in dual),
          sum(c.u <= 2 for c in dual), sum(c.u > 2 for c in dual),
          'B hits pace/early/late', sum(c.q == (c.v <= 2) for c in dual),
          sum(c.v <= 2 for c in dual), sum(c.v > 2 for c in dual))


def deadlines(name, rows):
    scores = [Counter(), Counter()]
    for j in range(2):
        prev = {}
        # First collect the last period per group for circular wraparound.
        for c, l, r in rows:
            h = (l, r)[j]
            prev[c.a.day, c.a.tag, c.b.tag] = h[1].t-h[0].t
        for c, l, r in rows:
            h = (l, r)[j]
            age = (c.b if j else c.a).t-h[1].t
            key = c.a.day, c.a.tag, c.b.tag
            y = (c.v if j else c.u) <= 2
            scores[j]['pace'] += y == (c.q if j else c.p)
            scores[j]['fixed'] += y == (4-age <= 2)
            scores[j]['shift'] += y == (prev[key]-age <= 2)
            prev[key] = h[1].t-h[0].t
    print(name, len(rows), 'hits A, B', *(dict(s) for s in scores))


def checks(records, links, hits, streams, bad, details):
    excluded, both, forecast = [], [], []
    excerpts = Counter()
    per_day = defaultdict(Counter)
    for a, b, left, right, later, c in records:
        p, x = left
        q, y = right
        pa, pb = predict(a, p), predict(b, q)
        d = per_day[a.day]
        d['origins'] += 1
        d['A start tied'] += any(m.t == a.t and m.focal == 0 for m in streams[a.day, a.tag])
        if pa is not None and pb is not None:
            d['two forecasts'] += 1
            d['forecasts disagree'] += pa != pb
        if c:
            both.append(c)
            d['paired'] += 1
            d['cue clicks'] += 1+len(a.gaps)
            d['paired early'] += c.u <= 2
            if pa is not None and pb is not None:
                forecast.append((c, p, q))
            continue
        if not x or y:
            continue
        z = links.get((x, b.tag))
        delta = (z.t-b.t)-(x.t-a.t) if z else None
        linked = bool(z and abs(delta) <= EPS and z.focal == 0)
        span = any(m.rec == b.rec and m.t >= b.t+8 for m in streams[b.day, b.tag])
        same = bool(p and p[-1].number == x.number)
        early = x.t-a.t <= 2
        excluded.append((x, linked, early, same, span, bool(later)))
        if linked:
            focal_count = sum(m.focal == 1 and m.rec == b.rec for m in streams[b.day, b.tag])
            excerpts[b.rec, focal_count] += 1
        d['A only'] += 1
        d['A early'] += early
        d['B nonfocal link'] += linked
        d['link early'] += linked and early
        d['span'] += span
        d['later'] += bool(later)
        d['strong'] += linked and early and span and bool(later)
        d['same number'] += same
        d['same linked'] += same and linked
        for shift in (-5, 5):
            d[f'shift{shift}'] += bool(z and abs(delta-shift) <= EPS and z.focal == 0)
        if details:
            print('A-only', a.day, a.row, b.row, 'target', x.row, 'other', z and z.row,
                  'wait', x.t-a.t, 'error', delta, 'B nonfocal', linked,
                  'span', span, 'later', bool(later), 'number', same, 'pred', pa, pb)
            if linked and early and span and later:
                print('check', a.row, 'B REC', b.rec, 'N focal', focal_count,
                      'offset from cue on B', z.t-b.t,
                      'cue and target gap errors ms',
                      [1000*max(abs(g-h) for g, h in zip(w.gaps, v.gaps))
                       for w, v in ((a, b), (x, z))])
    for day, cts in sorted(per_day.items()):
        print('audit', day, dict(cts))
    print('combined', dict(sum(per_day.values(), Counter())))
    print('linked A-only cases by B cue REC and focal row count', dict(excerpts))
    print('A-only distinct total, linked, strong',
          len({r[0] for r in excluded}), len({r[0] for r in excluded if r[1]}),
          len({x for x, link, early, _, span, aft in excluded if link and early and span and aft}))
    cause = Counter()
    for c in both:
        cand = hits[c.x, c.b.tag]
        rev = hits[c.y, c.a.tag]
        if c.matched:
            cause['linked'] += 1
        elif c.y not in cand:
            cause['pattern'] += 1
        elif abs(c.u-c.v) > EPS:
            cause['offset'] += 1
        else:
            cause['ambiguity'] += 1
        if (c.y in cand and abs(c.u-c.v) <= EPS and
                sum(abs(m.t-c.b.t-c.u) <= EPS for m in cand) == 1 and
                sum(abs(m.t-c.a.t-c.v) <= EPS for m in rev) == 1):
            cause['local'] += 1
    print('positive pairs max wait difference ms', max((abs(c.u-c.v)*1000 for c in both), default=None), dict(cause))
    first = {}
    for item in forecast:
        first.setdefault(item[0].y, item)
    deadlines('forecast', forecast)
    deadlines('first per B target', list(first.values()))
    deadlines('undisputed', [r for r in forecast if not bad.intersection([*r[2], r[0].y])])


def run(marks, details):
    groups, streams = defaultdict(list), defaultdict(list)
    links, bad, hits = matches(marks)
    for x in sorted(marks, key=lambda r: (r.t, r.row)):
        streams[x.day, x.tag].append(x)
    for (x, tag), y in links.items():
        groups[x.day, x.tag, tag].append((x, y))
    print('marks', len(marks), 'dates', len({m.day for m in marks}), 'streams', len(streams),
          'complete >=4', sum(len(m.gaps) >= 3 for m in marks),
          'reciprocal', len(links)//2, 'disputed', len(bad))
    opportunities = defaultdict(list)
    counts = Counter()
    for (day, src, dst), pairs in sorted(groups.items()):
        for a, b in pairs:
            if (a.focal, b.focal) != (1, 0):
                continue
            counts['directed'] += 1
            if a in bad:
                counts['disputed'] += 1
                continue
            for t in (-5, 5):
                counts[f'decoy{t}'] += bool(anchor(a, b, pairs, shift=t))
            prev = anchor(a, b, pairs)
            if prev:
                opportunities[a].append((b, prev, anchor(a, b, pairs, sign=1)))
    cases, fixed, records = [], [], []
    for a in sorted(opportunities, key=lambda m: (m.day, m.tag, m.t)):
        if len(opportunities[a]) != 1:
            counts['multiple'] += 1
            continue
        b, prev, later = opportunities[a][0]
        left = around(a, streams[a.day, a.tag], 0)
        right = around(b, streams[b.day, b.tag], 1)
        counts['origins'] += 1
        counts['A_only'] += left[1] is not None and right[1] is None
        counts['B_only'] += right[1] is not None and left[1] is None
        counts['neither'] += left[1] is None and right[1] is None
        c = assess(a, b, left, right, links, bad, prev, later, 'any', details)
        records.append((a, b, left, right, later, c))
        if c:
            cases.append(c)
        if left[0]:
            numbered = around(a, streams[a.day, a.tag], 0, left[0][-1].number)
            d = assess(a, b, numbered, right, links, bad, prev, later, 'number', details)
            if d:
                fixed.append(d)
    print('selection', dict(counts))
    common = {c.a for c in fixed} & {c.a for c in cases}
    report('any', cases)
    report('strict', [c for c in cases if c.strict])
    print('number retained same targets', sum(c.x == k.x for c in fixed for k in cases if c.a == k.a))
    report('common any', [c for c in cases if c.a in common])
    report('common number', [c for c in fixed if c.a in common])
    for day, src, dst in sorted({(c.a.day, c.a.tag, c.b.tag) for c in cases}):
        report((day, src, dst), [c for c in cases if c.a.day == day and c.a.tag == src and c.b.tag == dst])
    for day in sorted({c.a.day for c in cases}):
        report('omit '+day, [c for c in cases if c.a.day != day])
    checks(records, links, hits, streams, bad, details)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    run(load(args.csv), args.details)
