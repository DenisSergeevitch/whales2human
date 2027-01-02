"""Aggregate overlap bounds under T-1514's prior click clock."""
from pathlib import Path
import runpy
import sys

search = runpy.run_path(str(Path(__file__).with_name('search.py')))
S = search['S']
D = 36000000


def mapped(tag, stamp):
    t = int(stamp)
    if tag == '248a':
        return D*t
    u = t + 65868326*(S//10000)
    return D*u + 398*(u - 7056*S)


def main(path):
    tags = search['read'](path)
    pair = ('248a', '248b')
    spans = {k: (mapped(k, tags[k][0]), mapped(k, tags[k][-1])) for k in pair}
    overlap = min(y for x, y in spans.values()) - max(x for x, y in spans.values())
    print(f'Overlap hours {overlap/(3600*S*D):.3f}')
    print('query half eligible starts whole starts_pad whole_pad')
    for tag, other in (pair, pair[::-1]):
        t = tags[tag]
        chunks = t[:len(t)//13*13].reshape(-1, 13)
        late = chunks[:, 0]-t[0] >= t[-1]-chunks[:, 0]
        lo, hi = spans[other]
        for half, gaps in enumerate(search['groups'](t)):
            query = chunks[(late == half) & search['eligible'](chunks[:, 1:]-chunks[:, :-1])]
            assert len(query) == len(gaps)
            intervals = [(mapped(tag, v[0]), mapped(tag, v[-1])) for v in query]
            counts = []
            for pad in (0, 60*S*D):
                counts.extend([sum(lo-pad <= x <= hi+pad for x, y in intervals),
                               sum(lo-pad <= x and y <= hi+pad for x, y in intervals)])
            print(tag, half+1, len(intervals), *counts)
            if tag == '248b' and half:
                print(f'Minimum late excess minutes {(intervals[0][0]-hi)/(60*S*D):.2f}')


if __name__ == '__main__':
    main(sys.argv[1])
