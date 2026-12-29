"""Second check of the T-4411 extensions. Performed by: @weals-theater with OpenAI Codex."""
from itertools import permutations, product, combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import margins
import relay
import sample
import verify


def station(data,i,j):
    lo,hi,d = data
    # Common scale for the allowed elapsed time, intersect with [0,infinity).
    return max(0,lo[j]-hi[i]-d[i][j])*14591, (hi[j]-lo[i]+d[i][j])*14791


def intervals(data,left,right):
    a,b = zip(*(station(data,i,j) for i in left for j in right))
    return max(a)<=min(b)


def matching_impossible(data):
    # No choice of two distinct marks at each recorder can describe
    # the same moving pair. Even the third pulse is unnecessary here.
    choices = [[station(data,i,j) for i,j in permutations((k,k+4,k+8),2)]
               for k in range(4)]
    for group in product(*choices):
        if max(z[0] for z in group) <= min(z[1] for z in group):
            return False
    return True


def compatible(data,row):
    lo,hi,d = data
    return all(lo[i]<=hi[j]+d[i][j] for i,j in permutations(row,2))


def nominal(data,ordered):
    allowed = []
    for row in ordered:
        kept = [row[:i]+row[i+1:] for i in range(4)]
        allowed.append([z for z in kept if compatible(data,z)])
        if not allowed[-1]:
            return False
    return any(intervals(data,left,right) for left,right in product(*allowed[:2]))


def rematched(data):
    # Try all orientations at all receivers. Look only for a zero-offset witness.
    choices = [tuple(permutations((k,k+4,k+8))) for k in range(4)]
    for arrangement in product(*choices):
        if nominal(data,list(zip(*arrangement))):
            return True
    return False


def inflate(data,e):
    a,b = e.numerator,e.denominator
    lo,hi,d = data
    return [b*x-a for x in lo],[b*x+a for x in hi],[[b*x for x in line] for line in d]


def sharp(rows):
    data = verify.primary(rows)
    low,high = margins.motion(relay.coefficient(*data))
    assert low==high and low>0
    data = inflate(data,low)
    labels = [tuple(range(i,i+4)) for i in (0,4,8)]
    # At the claimed tolerance no two common-station intervals overlap
    # with positive slack. Any smaller tolerance would separate them.
    for a,b in permutations(labels,2):
        boxes = [station(data,i,j) for i,j in zip(a,b)]
        assert all(max(x,u)>=min(y,v) for (x,y),(u,v) in combinations(boxes,2))
    assert any(nominal(data,order) for order in permutations(labels))
    return low


def sorted_witness(rows):
    marks = [t for arr,_ in rows for t in arr]
    d = verify.primary(rows)[2]
    ranked = [sorted((j,j+4,j+8), key=marks.__getitem__) for j in range(4)]
    clear = all(marks[j]-marks[i]>=2000+d[i][j]
                for order in ranked for i,j in combinations(order,2))
    # All three lower envelopes fit at zero offsets under the tightest model.
    all_points = list(zip(*ranked))
    past = []
    for line in all_points:
        past.extend(line)
        for j in line:
            assert max(marks[i]-1000-d[i][j] for i in past) <= marks[j]+1000
    return clear


def common_clocks(data,part):
    # Two distinct realizations of all arrivals, one per single arrow.
    # Couple them only through each receiver's offset. Eliminate offsets.
    lo,hi,d = data
    ids = sum(part,[])
    nodes = [(k,i) for k in range(2) for i in ids]
    arcs = []
    for a,(k,i) in enumerate(nodes):
        for b,(r,j) in enumerate(nodes):
            if i%4==j%4:
                arcs.append((a,b,hi[j]-lo[i]))
            if r==k and (i//4==j//4 or (j//4,i//4)==(k,k+1)):
                arcs.append((a,b,d[i][j]))
    z = [0]*len(nodes)
    for _ in nodes:
        before = z.copy()
        for a,b,w in arcs:
            z[b] = min(z[b],z[a]+w)
        if z==before:
            return True
    return False


def relay_test(rows):
    data = verify.primary(rows)
    C = relay.coefficient(*data)
    masks = [[verify.ids(k,a) for k,a in enumerate(drop)]
             for drop in product(range(4),repeat=3)]
    both = [part for part in masks if verify.reachable(data,((0,1),),part)
            and verify.reachable(data,((1,2),),part)]
    if not both:
        assert margins.cause(C)=='omissions'
    else:
        assert any(common_clocks(data,part) for part in both)
        assert margins.cause(C)=='shared arrival'
    arrows = ((0,1),(1,2),(0,2))
    e = margins.price(C)
    # Every active clock cycle has length at most four, so all
    # tolerance thresholds are integer multiples of 1/24 microsecond.
    from fractions import Fraction
    assert (24*e).denominator==1
    for gap,expected in [(e,True),(e-Fraction(1,24),False)]:
        wide = inflate(data,gap)
        assert any(verify.reachable(wide,arrows,part) for part in masks)==expected
    assert any(verify.reachable(data,((i,j),(i,k),(j,k)),part)
               for i,j,k in permutations(range(3)) if (i,j,k)!=(0,1,2) for part in masks)
    return True


if __name__ == '__main__':
    items,days,profile = sample.load(*map(Path,sys.argv[1:]))
    n,m,g = 0,0,0
    for *_,rows in items:
        g += sorted_witness(rows)
        t,a,b,c,d = relay.score(rows)
        if t:
            data = verify.primary(rows)
            assert matching_impossible(data)
            assert rematched(data)
            assert sharp(rows)>0
            n += 1
        if a and b and not d:
            assert relay_test(rows)
            m += 1
    print('nominal sorted chain witnesses, sufficient condition',len(items),g)
    print('source certificates, sharp extra tolerances, matching stress',n)
    print('incompatible relays, reason, extra tolerance and new order checked',m)
