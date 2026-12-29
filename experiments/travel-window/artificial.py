"""Invented arrays only. No observed geometry or timing examples."""
from itertools import product
from points import S, C, E, length, sub, residual2, travel, catalogue
from outer import cover, enclosed, guaranteed
from verify import compatible, simultaneous


def at(x,y,z=-1):
    return x*S,y*S,z*S


def offsets(x,buoys):
    return tuple(length(sub(x,p))[0]-length(sub(x,buoys[0]))[0] for p in buoys[1:])


def run():
    p = at(0,0)
    small = p,at(100,0),at(-100,0),at(0,100)
    a,u,v = at(0,500),at(0,3000),at(0,3900)
    d = offsets(u,small)
    for x in (u,v):
        assert residual2(x,small,d)<=E**2
        assert enclosed(x,p,cover(small,d))
    assert travel(a,u,p)[1]<7*C//2<9*C//2<travel(a,v,p)[0]
    assert not guaranteed(cover(small,offsets(a,small)),cover(small,d))
    boundary = (0,500*S+2*C,-S)
    l,r = travel(a,boundary,p)
    assert l<4*C<r and 2*(boundary[1]-a[1])==4*C
    wide = p,at(2500,0),at(-2500,0),at(0,2500)
    x,y = at(150,160),at(-120,-60)
    first,second = offsets(x,wide),offsets(y,wide)
    assert catalogue(wide,first) and catalogue(wide,second)
    assert guaranteed(cover(wide,first),cover(wide,second))
    singular = p,at(10,0),at(20,0),at(30,0)
    assert not catalogue(singular,offsets(y,singular))
    checked = 0
    for over in (small,wide,singular):
        for pos in (x,y,u,v,a,boundary,at(-901,-725,-600),at(14,32,-83)):
            for noise in product((-E//2,0,E//2),repeat=3):
                noisy = tuple(b+c for b,c in zip(offsets(pos,over),noise))
                assert residual2(pos,over,noisy)<=E**2
                assert enclosed(pos,p,cover(over,noisy))
                checked += 1
    print('Synthetic covers',checked,'short, long, exact boundary and singular layout passed')
    graphs = 0
    for n in range(1,6):
        options = [[i for i in range(n+1) if i!=j] for j in range(n)]
        for order in product(*options):
            links = list(zip(order,range(n)))
            maximum = max(sum(bits) for bits in product((0,1),repeat=n)
                          if compatible([x for x,b in zip(links,bits) if b]))
            assert simultaneous(links)==maximum
            graphs += 1
    print('Simultaneous choices checked by all subsets on',graphs,'artificial graphs')
