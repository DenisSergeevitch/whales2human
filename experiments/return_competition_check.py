"""Independent #420 recount. Supply the directory containing S01 and S19A."""
import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

MS = 10**6
DEV = 'sw061b sw078a sw085a sw090a sw106a sw114b sw119a'.split()
TABLES = [
    ('S01/sperm-whale-dialogues.csv', DEV,
     '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'),
    ('S19A/retag.csv', ['sw103a'],
     '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
]
Call = namedtuple('Call', 'time line role gap end')
Case = namedtuple('Case', 'rec lines role sign p q lag lead pause active group gain')


def ns(v):
    return round(Decimal(v) * 10**9)


def classify(gap, lag):
    if 0 < gap <= 500*MS and gap+100*MS <= lag <= 8000*MS:
        return 'W' if lag >= 1000*MS else 'S' if lag-gap < 300*MS else 'R'


def boundary_tests():
    for gap, lag, expected in [
        (0, 1000*MS, None), (1, 1000*MS, 'W'), (500*MS+1, 1000*MS, None),
        (500*MS, 600*MS-1, None), (500*MS, 600*MS, 'S'),
        (500*MS, 800*MS-1, 'S'), (500*MS, 800*MS, 'R'),
        (500*MS, 1000*MS-1, 'R'), (500*MS, 1000*MS, 'W'),
        (500*MS, 8000*MS, 'W'), (500*MS, 8000*MS+1, None),
    ]:
        if classify(gap, lag) != expected:
            raise ValueError('Boundary check failed', gap, lag)


def cases(root):
    groups = defaultdict(list)
    for name, tags, pin in TABLES:
        path = root/name
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        with path.open(encoding='utf-8-sig', newline='') as f:
            for line, r in enumerate(csv.DictReader(f), 2):
                if r.get('Tag', r['REC'][:6]) in tags:
                    t = ns(r['TsTo'])
                    gaps = [ns(r['ICI'+str(k)]) for k in range(1, int(r['nClicks']))]
                    groups[r['REC']].append(Call(t, line, r['Whale'],
                                                 gaps[0] if gaps else 0, t+sum(gaps)))
    for rec, seq in sorted(groups.items()):
        seq.sort()
        times = [x.time for x in seq]
        tied = {t for t, n in Counter(times).items() if n > 1}
        for i, nxt in enumerate(seq[1:]):
            a = seq[i]
            lag = nxt.time-a.time
            group = classify(a.gap, lag)
            start = bisect_left(times, a.time-30000*MS)
            if not group or tied.intersection(times[start:i+2]):
                continue
            by_role = defaultdict(list)
            for x in reversed(seq[start:i]):
                by_role[x.role].append(x)
            prior = by_role.pop(a.role, [])
            if not prior or not by_role or not 0 < prior[0].gap < a.time-prior[0].time:
                continue
            recent = next(iter(by_role.values()))
            b = recent[0]
            sign = 0
            if len(recent) > 1:
                diff = 2*(a.time-b.time) + recent[1].time-prior[0].time
                sign = (diff > 0) - (diff < 0)
            history = seq[max(start, i-5):i+1]
            p = F(1+sum(x.role == b.role for x in history), len(history)+2)
            q = 1/(1+(1/p-1)*F(2, 3)**sign)
            role = {a.role: 'A', b.role: 'B'}.get(nxt.role, 'C')
            gain = (p-q)*(p+q-2*(role == 'B'))
            lines = (a.line, prior[0].line, b.line, nxt.line)
            yield Case(rec, lines, role, sign, p, q, lag, lag-a.gap, nxt.time-a.end,
                       b.end-a.time-a.gap, group, gain)


def log(*args):
    print(*args, file=sys.stderr)


def scores(rows):
    e = mean(x.gain for x in rows)
    w = mean(x.gain for x in rows if x.group == 'W')
    n = Counter(x.group for x in rows)
    s = sum((x.gain-w for x in rows if x.group == 'S'), F())/len(rows)
    ref = (e-w)*n['S']/max(1, n['S']+n['R'])
    return e, w, e-w, s, ref


def summarize(label, dates):
    e, w, d, s, ref = map(mean, zip(*dates))
    log(label, 'E W D S reference S/D',
        *(f'{float(t):+.9f}' for t in (e, w, d, s, ref)),
        f'{float(s/d):+.6f}' if d else 'undefined')
    return d, s, ref


def check(rows, tags, expected):
    by_day = {tag: [x for x in rows if x.rec.startswith(tag)] for tag in tags}
    days = {tag: scores(day) for tag, day in by_day.items()}
    for sample, prefix, idx, target in zip(('E', 'W'), ('SRW', 'W'), (0, 1), expected):
        active = [x for x in rows if x.group in prefix]
        actual = len(active), sum(x.role == 'B' for x in active), round(float(mean(
            day[idx] for day in days.values())), 6)
        if actual != target:
            raise ValueError(sample, actual, target)
    for tag, day in by_day.items():
        summarize(tag + ' ' + str(Counter(x.group for x in day)), [days[tag]])
    d, s, ref = summarize('all', days.values())
    for group in 'SRW':
        part = [x for x in rows if x.group == group]
        count = Counter(x.role for x in part)
        log(group, count, 'B/non-A', count['B'], '/', count['B']+count['C'],
            'prior B active', sum(x.active >= 0 for x in part),
            'A end overlap/short/later by role',
            Counter((x.role, 'overlap' if x.pause < 0 else 'short' if x.pause < 300*MS
                     else 'later') for x in part))
    top = Counter(x.rec for x in rows).most_common(1)[0][0]
    summarize('omit REC '+top, [scores([x for x in day if x.rec != top])
                                for day in by_day.values()])
    if len(days) > 1:
        robust = s*2 >= d and s > ref
        for tag in tags:
            diff, part, _ = summarize('omit '+tag, [v for k, v in days.items() if k != tag])
            robust &= diff <= 0 or part*2 >= diff
        support = Counter(x.rec[:6] for x in rows if x.group == 'S')
        log('inconclusive' if d <= 0 or len(support) < 3 or sum(support.values()) < 20
            else 'candidate' if robust else 'retire')


if __name__ == '__main__':
    boundary_tests()
    rows = sorted(cases(Path(sys.argv[1])), key=lambda x: (x.rec[:6], x.lines[0]))
    check([x for x in rows if x.rec[:6] in DEV], DEV,
          [(1384, 740, 0.008771), (1136, 548, -0.000681)])
    check([x for x in rows if x.rec.startswith('sw103a')], ['sw103a'],
          [(44, 26, 0.006815), (38, 20, -0.003951)])
    for x in rows:
        print(x.rec[:6], *x.lines, x.role, x.sign, f'{float(x.p):.12f}',
              f'{float(x.q):.12f}', x.lag, x.lead, x.pause, x.active,
              x.group, f'{float(x.gain):.12f}', sep='\t')
