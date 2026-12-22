"""Same click ordinals in both records of each matched pair, one encounter."""
from itertools import accumulate, product
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quietjoin_transfer as t


def score(x, y):
    pool = [t.longest(a,b) for a,b in product(t.options(x),t.options(y))]
    overlap = max(x[0],y[0]) < min(x[-1],y[-1])
    return overlap, pool[0]/t.MS, fmean(pool)/t.MS


def positions(a, b, left):
    assert a.tag != b.tag and a.day == b.day and {a.role,b.role} == {1,2}
    assert len(a.steps) == len(b.steps) >= 3
    assert max(abs(s-u) for s,u in zip(a.steps,b.steps)) < t.MS
    x,y = [],[]
    for p,q in zip(accumulate(a.steps,initial=a.start),accumulate(b.steps,initial=b.start)):
        if left <= p < left+t.WIDTH:
            x.append(p)
            y.append(q)
    return x,y


def main(path):
    tags = t.read(path)
    lookup = {c.row:c for rows in tags.values() for c in rows}
    windows,_ = t.grid(*t.prepare(tags))
    print("A rows | B rows | counts | A overlap obs null | B overlap obs null (ms)")
    for w in windows:
        if not w.twin:
            continue
        i,j = w.rows
        k,l = map(int,w.twin.split("/"))
        assert lookup[i].identity != lookup[l].identity
        x,u = positions(lookup[i],lookup[k],w.left)
        y,v = positions(lookup[j],lookup[l],w.left)
        assert w.sizes == (len(x),len(y)) and score(x,y)[0] == w.overlap
        print(i,j,k,l,*w.sizes,*score(x,y),*score(u,v))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
