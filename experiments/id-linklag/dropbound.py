"""Spacing-only ceiling on the designated offer after a single click loss."""
from collections import Counter
import csv
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
near = runpy.run_path(str(HERE/'near.py'))


def drop(x, i):
    return x[:i] + x[i+1:]


def span(values):
    return 1000*(max(values)-min(values))


def offsets(x, y):
    return [a-b for a,b in zip(x,y,strict=True)]


def score(a, b):
    x,y = [list(accumulate(r.gaps,initial=near['elapsed'](r))) for r in (a,b)]
    original = offsets(x,y)
    assert len(original)==5
    full = span(original)<=Decimal(1)
    hits = []
    for i in range(5):
        widths = [span(offsets(drop(x,i),drop(y,j))) for j in range(5)]
        assert widths[i]==span(drop(original,i))
        same, other = widths[i]<=1, min(drop(widths,i))<=1
        hits.append((same,other))
    k = sum(s or o for s,o in hits)
    assert not full or k==5
    assert bool(k)==near['rhythm'](a,b)
    return full, hits, k


def main(path):
    rows, refs = near['catalog'](path)
    data = []
    for pair in refs:
        for i in (0,1):
            a,b = rows[pair[i]],rows[pair[1-i]]
            data.append((near['panel'].parent.TAG_DATE[a.tag],'AB'[i],*score(a,b)))
    with (HERE/'dropbound.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('date query position pairs full_pass same_pass unequal_pass unequal_only '
                      'ceiling loss_never loss_partial survive_0 survive_1 survive_2 survive_3 '
                      'survive_4 survive_5').split())
        for day in ['all',*sorted({r[0] for r in data})]:
            for q in 'AB':
                panel = [(full,hits,k) for d,s,full,hits,k in data if day in ('all',d) and q==s]
                freq = Counter(k for _,_,k in panel)
                for i in range(5):
                    v = [(h[i][0],h[i][1],k) for _,h,k in panel]
                    ceiling = sum(a or b for a,b,k in v)
                    partial = sum(not (a or b) and k>0 for a,b,k in v)
                    assert ceiling+freq[0]+partial==len(panel)
                    out.writerow([day,q,i+1,len(panel),sum(f for f,h,k in panel),
                                  sum(a for a,b,k in v),sum(b for a,b,k in v),
                                  sum(b and not a for a,b,k in v),ceiling,freq[0],partial,
                                  *(freq[j] for j in range(6))])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
