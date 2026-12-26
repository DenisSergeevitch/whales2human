"""T-2992. Can candidate omissions from T-1647 fill the missing endpoint flags?"""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import json
from multiprocessing import Pool
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
FINDER = HERE.parent/'missed-codas'
sys.path[:0] = [str(HERE), str(FINDER)]
from score import L, M, build, focus, group, match, mean
from all_returns import returns

for fn, digest in [
    ('find.py', 'bb28cdfa4c1d837933296c3391d10a7ad5581627ad202bfaaccbf31fced1db02'),
    ('weights.json', 'b89b54bf18d76006dc0ff1d84b4356d90a10149a9044a56cc8b64b638eb958b5'),
    ('answers.csv', 'e8a305ea2711f75e00d4e905413a42081b130e52eba35b850f6b37afd65214b5'),
    ('inputs.sha256', '323fe70afb97f92267cb8312918d3779e537487ec0a23560d508e3a9549c6a80')
]:
    if sha256((FINDER/fn).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != digest:
        raise ValueError('Check T-1647 '+fn)
import find


def candidates(root, units):
    assert len(units) == 19
    pins = {k: v for v, k in (ln.split() for ln in (FINDER/'inputs.sha256').read_text().splitlines())}
    for path in ['DominicaCodas.csv', 's19a.csv'] + [
            f'S04/{u}.{ext}' for u in units for ext in ['flac', 'xls']]:
        if sha256((root/path).read_bytes()).hexdigest() != pins[path]:
            raise ValueError('Check input '+path)
    book = find.rhythms(str(root))
    weights = json.loads((FINDER/'weights.json').read_text())
    assert len(book) == 270
    with (FINDER/'answers.csv').open(newline='') as f:
        labels = {r['recording']: r['second_judge'] for r in csv.DictReader(f)}
    out = {}
    jobs = [(str(root/'S04'/(u+'.flac')), False, book, weights[u[2:5]])
            for u in sorted(units)]
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 3) as pool:
        results = pool.map(find.search, jobs, chunksize=1)
    for u, (name, _, _, _, marks) in zip(sorted(units), results):
        kept = sorted([x for x in marks if x['score'] >= 0 and not x['screened']],
                      key=lambda x: (x['t0'], x['t1']))
        assert name == u and len(kept) == len(labels[u])
        out[u] = [(Fraction(x['t0']), k in 'yp') for x, k in zip(kept, labels[u])]
        print('finds', u, len(kept), sum(y for _, y in out[u]), flush=True)
    return out


def clocks(root):
    rows = M.load(root)
    L.flag_duplicates(rows, M.DATES)
    iv, _ = L.build_intervals(rows, M.DATES)
    return {i: (w[0], Fraction(w[1]+w[2], L.SEC)) for i, w in enumerate(iv) if w[3]}


def fill(lookup, finds, accepted, wide):
    filled = set()
    pad = Fraction(3, 100) if wide else 0
    for i, (u, t) in lookup.items():
        starts = [at for at, y in finds[u] if y or not accepted]
        lo, hi = t-1-pad, t+pad
        first = (bisect_left if wide else bisect_right)(starts, lo)
        found = first < bisect_right(starts, hi)
        assert found == any((lo <= x if wide else lo < x) and x <= hi for x in starts)
        if found:
            filled.add(i)
    return filled


def tipping(x, y):
    delta = mean(x, 'h')-mean(y, 'h')
    weights = defaultdict(float)
    total = sum(w for _, w in y)
    for r, w in y:
        if not r.h:
            weights[r.idx] += w/total
    remaining = delta
    for n, val in enumerate(sorted(weights.values(), reverse=True)):
        if remaining <= 1e-12:
            return n
        remaining -= val
    return len(weights) if remaining <= 1e-12 else 'impossible'


def report(name, ref, screened, rows, repairs, detail=False):
    x, y, _ = match(ref, rows)
    z, v, _ = match(screened, rows)
    assert y == v
    def output(label, cases):
        flags = [r for r in cases if not r.h]
        out = []
        for f in repairs:
            out.extend([sum(r.idx in f for r in flags), len({r.idx for r in flags if r.idx in f})])
        print(label, len(cases), len({r.idx for r in cases}), len(flags), *out)

    print(name, 'N distinct empty, then added edges and distinct waits by repair')
    output('pool', rows)
    output('shared', [r for r, _ in y])
    if detail:
        for unit, rr in sorted(group(rows, lambda r: r.unit).items()):
            output(unit, rr)
    for day, rr in sorted(group(rows, lambda r: r.day).items()):
        output(day, rr)
    print('H gap raw and screened, minimum distinct flags needed',
          f'{mean(x, "h")-mean(y, "h"):+.6f}', f'{mean(z, "h")-mean(y, "h"):+.6f}',
          tipping(x, y), tipping(z, y))
    for f in repairs:
        h = sum(w*int(r.h or r.idx in f) for r, w in y)/sum(w for _, w in y)
        print('new H May, gaps raw, screened', f'{h:.6f}', f'{mean(x, "h")-h:+.6f}',
              f'{mean(z, "h")-h:+.6f}')


def run(root):
    may = build(root, 'May')
    finds = candidates(root, {e.unit for e in may})
    print('total, accepted', sum(map(len, finds.values())),
          sum(ok for rows in finds.values() for _, ok in rows))
    lookup = clocks(root)
    assert {u for u, t in lookup.values()} <= set(finds)
    print('order: accepted exact, accepted wide, all exact, all wide')
    repairs = [fill(lookup, finds, accept, wide)
               for accept in [True, False] for wide in [False, True]]
    a, s = [focus(build(root, 'early', k)) for k in ['raw', 'screen']]
    report('focus', a, s, focus(may), repairs, True)
    panels = []
    for panel, screened in [('early', False), ('early', True), ('May', False)]:
        rows = returns(root, panel, screened)
        for i, r in rows.items():
            r.idx = i
        panels.append([r for r in rows.values() if r.long])
    report('long', *panels, repairs, True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
