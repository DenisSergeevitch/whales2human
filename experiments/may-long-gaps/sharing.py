"""T-2992. Count shared clicks without using any wait selection."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import L, M, group


def pairs(rows):
    a_total = a_touch = total = close = exact = 0
    for rr in group(rows, lambda r: r.unit).values():
        bs = [r for r in rr if r.focal == 1]
        clicks = sorted(t for b in bs for t in b.clicks)
        for a in rr:
            if a.focal != 0:
                continue
            a_total += 1
            a_touch += any(L.count(clicks, t-L.SEC//1000-1, t+L.SEC//1000) for t in a.clicks)
            for b in bs:
                if not a.complete or not b.complete or a.end < b.start or a.start > b.end:
                    continue
                total += 1
                gap = min(abs(x-y) for x in a.clicks for y in b.clicks)
                close += gap*1000 <= L.SEC
                exact += gap == 0
    print('A rows, within 1 ms of B, complete overlap pairs, within 1 ms, exact',
          a_total, a_touch, total, close, exact)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    pairs(L.load(root)[0])
    pairs(M.load(root))
