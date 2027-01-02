"""Artificial tests independent of all field inputs. Use Python without -O."""
from itertools import product
from math import isqrt
from direction import GRID, direction, possible, norm2
from independent import certify, project, verdict


def point(stations, source, stamp):
    rows = []
    for i, p in enumerate(stations):
        square = norm2(a-b for a,b in zip(p, source))
        r = isqrt(square)
        rows.append((i, stamp+r, stamp+r+int(r*r < square)))
    group = [(r,) for r in rows]
    assert direction(stations, group)
    j, l, _ = min(rows, key=lambda row: row[1])
    top = min(u for _,_,u in rows)
    # A true direction must survive a full pivot interval.
    assert verdict(project(rows,stations,j,4*l,4*top)) == 'open'


if __name__ == '__main__':
    stations = [(0,0,1),(130,0,1),(0,130,1),(-130,0,1)]
    impossible = [((i,a,a),) for i,a in enumerate((0,90,103,-80))]
    assert not direction(stations,impossible)
    assert certify(stations,impossible) == {'outside':4}
    # All finite source positions are feasible, including a zero pivot.
    for source in [stations[0], (3,-8,0), (19,17,13), (10**12,10**11,20)]:
        point(stations,source,-700)
    for source in product(range(-4,5),range(-3,4),range(5)):
        point(stations+[(x,y,-z) for x,y,z in stations],source,9)

    # In the independent checker the sense of each halfspace is reversed.
    def check(cuts, status):
        assert verdict(cuts) == status
        boxes = [tuple(-x for x in h[:3])+(h[3],) for h in cuts]
        assert possible(boxes,[-GRID]*3,[GRID]*3,0) == (status == 'open')

    check([(1,0,0,-1)], 'open')  # Just one tangent point on the sphere.
    check([(5,0,0,-3),(0,5,0,-4)], 'open')
    check([(5,0,0,-4),(0,5,0,-4)], 'outside')
    check([(1,0,0,-1),(-1,0,0,0)], 'empty')
    check([tuple(s if i==axis else 0 for i in range(3))+(1,)
           for axis in range(3) for s in (-2,2)], 'inside')
    print('One impossible set, 319 feasible sets and five polytope checks passed.')
