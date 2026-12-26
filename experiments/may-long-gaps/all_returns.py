"""T-2992 follow-up. Score every observed return once, with or without neighbours."""
from bisect import bisect_right
from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import L, M, build, circle, focus, fmt, group, match, mean, summarize, unique


def returns(root, panel, screen):
    if panel == 'early':
        L.U = L.SEC = 10**22
        rows, dates = L.load(root)
    else:
        rows, dates = M.load(root), M.DATES
    L.flag_duplicates(rows, dates)
    iv, _ = L.build_intervals(rows, dates)
    sec = L.SEC
    by = group(rows, lambda r: r.unit)
    first, other = {}, {}
    for u, rr in by.items():
        last, k = None, -1
        b = sorted(t for r in rr if r.focal == 1 for t in r.clicks)

        def shared(r):
            return any(L.count(b, t-sec//1000-1, t+sec//1000) for t in r.clicks)
        other[u] = [r for r in rr if r.focal == 0 and not (screen and shared(r))]
        for r in sorted(rr, key=lambda x: (x.start, x.line)):
            if last is None or r.start > last+30*sec:
                k += 1
                first[u, k] = r.start
            last = max(last or r.reach, r.reach)
    out = {}
    for i, (u, e, l, event, _, tag, cl) in enumerate(iv):
        if not event or l < sec:
            continue
        t = e+l
        marks = sorted(r.start-e for r in other[u] if e < r.start <= t)
        hit = [r for r in other[u] if t-sec < r.start <= t]
        ongoing = int(any(r.complete and r.end >= t for r in hit))
        unknown = (1-ongoing)*int(any(not r.complete for r in hit))
        h, c = int(bool(hit)), circle(marks, l, sec)
        active = None
        if first[cl] <= e-6*sec:
            active = int(any(e-6*sec < r.start <= e for r in other[u]))
        out[i] = SimpleNamespace(
            unit=u, day=dates[tag], cell=bisect_right([v*sec for v in [1, 2, 4, 8, 16]], l),
            active=active, h=h, c=c, r=h-c, ongoing=ongoing, unknown=unknown,
            finished=h-ongoing-unknown, long=int(l >= 4*sec), n=len(marks))
    print(panel, 'screen', screen, 'event, >=1, H, spanning, unknown, finished',
          sum(w[3] for w in iv), len(out), *(sum(getattr(r, f) for r in out.values())
                                           for f in ('h', 'ongoing', 'unknown', 'finished')))
    return out


def attach(edges, lookup):
    for e in edges:
        r = lookup[e.idx]
        assert e.h == r.h and e.c == r.c and e.n == r.n
        e.ongoing, e.unknown, e.finished = r.ongoing, r.unknown, r.finished
    return edges


def breakdown(a, b):
    x, y, _ = match(a, b)
    p, q = mean(x, 'any_a'), mean(y, 'any_a')
    u, v = mean(x, 'r')/p, mean(y, 'r')/q
    print('R|any then R gap via prevalence, conditional', fmt(u, v, (p-q)*(u+v)/2,
                                                            (p+q)*(u-v)/2))
    print('H and C given any',
          fmt(mean(x, 'h')/p, mean(x, 'c')/p, mean(y, 'h')/q, mean(y, 'c')/q))
    for label, fn in [
        ('nonempty', lambda e: e.n > 0),
        ('one-A', lambda e: e.n == 1 and e.prev is not None),
        ('trim', lambda e: e.interior),
        ('unique', lambda e: True)
    ]:
        left, right = ([e for e in rows if fn(e)] for rows in [a, b])
        if label == 'unique':
            left, right = unique(left), unique(right)
        summarize(label, left, right, 'h c r')
    print('common windows: older prev H later')
    for day, z in [('May', b)]+sorted(group(b, lambda e: e.day).items()):
        summarize(day, *[[e for e in rows if e.older is not None and e.later is not None]
                          for rows in [a, z]], 'older prev h later')


def run(root, screen):
    aa, bb = [returns(root, p, screen) for p in ('early', 'May')]
    a, b = [attach(focus(build(root, p, 'screen' if screen else 'raw')), lookup)
            for p, lookup in [('early', aa), ('May', bb)]]
    print('label input1 input2 cells shared1 shared2, H C R | second | difference')
    breakdown(a, b)
    fields = 'h c r ongoing unknown finished'
    print('H C R ongoing unknown finished | second | difference')
    summarize('focus', a, b, fields)
    left, right = list(aa.values()), list(bb.values())
    for k in range(1, 6):
        summarize('bin'+str(k), [e for e in left if e.cell == k],
                  [e for e in right if e.cell == k], fields)
    for label, rows in [('May', right)]+sorted(group(right, lambda e: e.day).items()):
        summarize(label, left, rows, fields)
        for k, band in enumerate(['short', 'long']):
            summarize(label+'-'+band, [e for e in left if e.long == k],
                      [e for e in rows if e.long == k], fields)
    print('within unit long vs short, then recent A vs none within unit and bin: H C R')
    for label, rows in [('early', left), ('May', right)]+sorted(group(left+right, lambda e: e.day).items()):
        summarize(label+'-pace', [e for e in rows if e.long], [e for e in rows if not e.long],
                  'h c r', lambda e: e.unit)
        summarize(label+'-state', [e for e in rows if e.active == 1],
                  [e for e in rows if e.active == 0], 'h c r', lambda e: (e.unit, e.cell))


if __name__ == '__main__':
    for filtered in [False, True]:
        run(Path(sys.argv[1]), filtered)
