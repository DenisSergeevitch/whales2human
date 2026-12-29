"""Signed arrival margin for an ideal matched pulse. Synthetic inputs only."""
from decimal import Decimal as D, getcontext
from itertools import product

getcontext().prec=60
SPEEDS=((1500,1500),(1480,1520),(1400,1600))
ERROR_MS=(D(0),D('.5'),D(1),D(5),D(10))


def grid():
    for a,L,(v,w) in product((5,15),(50,100,200,500,1000),SPEEDS):
        for h in (a,L//2):
            yield a,30,h,L,v,w


def margin(a,b,h,L,v,w):
    a,b,h,L,v,w=map(D,(a,b,h,L,v,w))
    assert 0<a<b and a<=h<L and 0<v<=w
    near=(L*L+a*a-2*h*a).sqrt()-a
    far=(L*L+b*b+2*h*b).sqrt()-b
    return near/w-far/v


def best(a,b,v,w):
    a,b,v,w=map(D,(a,b,v,w))
    if v==w:
        return D('Infinity'),(b-a)/v
    diff=(w*w-v*v).sqrt()
    length=(a*a+((a+b)*v/diff)**2).sqrt()
    maximum=b/v-a/w-(a+b)*diff/(v*w)
    assert abs(margin(a,b,a,length,v,w)-maximum)<D('1e-50')
    return length,maximum


def report(delta):
    # All arguments measured in ms in this helper.
    decisions=['separate' if delta>4*e else 'overlap' for e in ERROR_MS]
    return [f'{delta:.9f}',f'{max(D(0),delta/4):.9f}',*decisions]


def main():
    print('a b h L v w signed-ms nonnegative-limit-ms decisions at 0 0.5 1 5 10 ms')
    for row in grid():
        print(*row,*report(1000*margin(*row)))
    print('best or limiting h=a, a b v w L signed-ms nonnegative-limit-ms decisions')
    for a,(v,w) in product((5,15),SPEEDS):
        length,diff=best(a,30,v,w)
        print(a,30,v,w,f'{length:.9f}',*report(1000*diff))
    print('primary, known speed. d, sufficient margin after position cost,'
          ' nonnegative clock limit in ms')
    for d in map(D,('.25','1','5')):
        rem=1000*(margin(15,30,15,100,1500,1500)-4*d/1500)
        print(d,f'{rem:.9f}',f'{max(D(0),rem/4):.9f}')


if __name__=='__main__':
    main()
