"""T-300. Can either published depth plot resolve 3 s pressure histories?"""
import hashlib
import itertools
from pathlib import Path
import sys

import pymupdf


def source(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    return pymupdf.open(path)


def minutes(clock):
    h, m = map(int, clock.split(':'))
    return 60*h + m


def overlap(a, b, c, d):
    return max(0, min(a+b, c+d) - max(a, c))


def bounds(first, second):
    args = list(map(minutes, first+second))
    shifted = [overlap(*(x+y for x, y in zip(args, e)))
               for e in itertools.product([-1, 0, 1], repeat=4)]
    n = overlap(*args)
    print('overlap min, range', n, min(shifted), max(shifted))
    return [(60*(max(args[0], args[2])-s), 60*n) for s in args[::2]]


def trace(drawings, first, stop):
    # The depth key is a grey line. Require connected straight segments
    # across all PDF chunks. The next stroke switches to blue (usual clicks).
    vertices = []
    for path in drawings[first:stop]:
        assert path['type'] == 's' and all(abs(c-.314) < .001 for c in path['color'])
        for op, a, b in path['items']:
            assert op == 'l'
            if not vertices:
                vertices.append(a.x)
            assert a.x == vertices[-1]
            vertices.append(b.x)
    assert drawings[stop]['color'][2] > .7
    return vertices


def spacing(tag, x, tick, start, length):
    left, right, hours = tick
    assert abs(min(x)-left) < .01
    left = min(x)  # avoid dropping a boundary point through rounding
    scale = 3600*hours/(right-left)
    t = [(v-left)*scale for v in x]
    inside = [s for s in t if start <= s <= start+length]
    distinct = sorted(set(inside))
    gaps = [b-a for a, b in zip(distinct, distinct[1:])]
    longest = run = 0
    for gap in gaps:
        run = run + gap if gap <= 3 else 0
        longest = max(longest, run)
    print(tag, 'plot end h', round(max(t)/3600, 2),
          'inside vertices, x', len(inside), len(distinct),
          'spacing s min/max, longest span at <=3 s',
          *(round(g, 1) for g in (min(gaps), max(gaps), longest)))


def audit(oliveira, kather):
    # Oliveira Table II.I and Fig II.1, Kather Table 2 (except 228b).
    tags = ['222a', '222b', '228a', '228b']
    dates = ' '.join(oliveira[44].get_text().split())
    assert 'pm10_222a 10 Aug 2010 06:14 F pm10_222b 15:08' in dates
    assert 'pm10_228a 16 Aug 2010 19:53 - pm10_228b 14:30' in dates
    for tag in tags:
        assert 'pm10-'+tag in oliveira[49].get_text()
    for time in ['12:20', '12:36', '10:16']:
        assert time in kather[34].get_text() and time in oliveira[49].get_text()
    windows = (bounds(('12:20', '06:14'), ('12:36', '15:08')) +
               bounds(('10:16', '19:53'), ('12:06', '14:30')))
    # Negative control from Kather Table 1, 21 July 2020.
    for time in ['13:06', '01:29', '15:43', '02:04']:
        assert time in kather[29].get_text()
    bounds(('13:06', '01:29'), ('15:43', '02:04'))
    # Zero-based drawing slices in the pinned PDF. Tick positions in
    # points from left, hand read on the drawn axes, and hours between.
    for page, paths, ticks in [
        (50, [(1570, 1580), (2440, 2451), (4682, 4694), (5956, 5967)],
         [(238.623, 389.00, 6), (448.832, 580.68, 12),
          (60.426, 187.99, 16), (237.673, 324.88, 8)]),
        (68, [(714, 719), (1099, 1108), (2329, 2344), (3124, 3135)],
         [(63.729, 355.048, 14)]*4),
    ]:
        print('PDF page', page)
        drawings = oliveira[page-1].get_drawings()
        for tag, path, tick, window in zip(tags, paths, ticks, windows, strict=True):
            spacing(tag, trace(drawings, *path), tick, *window)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    audit(source(folder/'oliveira.pdf', '867a0e4d11e59f46eb615aef2b4c0119301a97ecd41f29ed50b175bfca5013b4'),
          source(folder/'kather.pdf', '870c5296de7fb63a29f6a82fc55918e14f1db891b726f255e59455c84b5431e2'))
