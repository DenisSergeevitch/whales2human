"""T-3914 post hoc. Exact overlap, extremal pairings and missing arm rates."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import database, mean


def paired(m, u):
    """Most pairs. Select the hits at the extremes, then independently enumerate."""
    k = min(len(m), len(u))
    low = max(0, k-m.count(0))-min(k, sum(u))
    high = min(k, sum(m))-max(0, k-u.count(0))
    candidates = [sum(x)-sum(y) for x in combinations(m,k) for y in combinations(u,k)]
    assert (min(candidates), max(candidates)) == (low, high)
    return len(m)*len(u), k, low, high


def endpoint(xs, fill):
    return Fraction(sum(xs),len(xs)) if xs else Fraction(fill)


def date_summary(cells):
    total = sum(len(m)+len(u) for m,u in cells)
    edges = slots = lower = upper = 0
    left = right = Fraction(0)
    for m,u in cells:
        e, k, lo, hi = paired(m,u)
        edges += e
        slots += k
        lower += lo
        upper += hi
        w = Fraction(len(m)+len(u),total)
        left += w*(endpoint(m,0)-endpoint(u,1))
        right += w*(endpoint(m,1)-endpoint(u,0))
    return edges, slots, (Fraction(lower,slots),Fraction(upper,slots)) if slots else (), (left,right)


def analyze(db):
    query = """WITH quiet AS (SELECT g,day,matched,a,played,c>0 AS y FROM bouts
                WHERE stim<>'+1' AND b=0)
               SELECT * FROM quiet JOIN
               (SELECT g,day FROM quiet GROUP BY g,day HAVING min(matched)<max(matched))
               USING(g,day)"""
    cases = list(db.execute(query))
    assert len(cases) == 20 and len({row[:2] for row in cases}) == 3
    print("within each group: all pairs, disjoint, paired range, completed range")
    for stage in range(4):
        print(("day","presence","presence+size","count+size")[stage])
        tables = defaultdict(lambda: defaultdict(lambda: ([],[])))
        for g,day,match,earlier,size,hit in cases:
            key = ((), (earlier>0,), (earlier>0,size), (earlier,size))[stage]
            tables[g][key][1-match].append(hit)
        stats = []
        for g in (1,2,3):
            stat = date_summary(list(tables[g].values()))
            stats.append(stat)
            print(g, *stat[:2], *(str(x) for x in stat[2] or ("NA","NA")), "|",
                  *(str(x) for x in stat[3]))
        print("totals", sum(s[0] for s in stats), sum(s[1] for s in stats))
        # In the Regular recipient group a positive MATCH contrast means
        # a negative Short-minus-Regular playback contrast.
        corners = []
        for one,two,three in product(*(s[3] for s in stats)):
            short, regular = (one+two)/2, -three
            corners.append((mean([one,two,three]), short, regular,
                            (short-regular)/2, (short+regular)/2))
        names = ["equal groups","Short recipient","Regular recipient","half-difference","half-sum"]
        for name, vals in zip(names, zip(*corners)):
            print(name, min(vals), max(vals))


if __name__ == "__main__":
    for a,b in product(range(5),repeat=2):
        for x,y in product(range(a+1),range(b+1)):
            paired([1]*x+[0]*(a-x),[1]*y+[0]*(b-y))
    analyze(database(Path(sys.argv[1])))
