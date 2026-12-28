"""T-3808. Outward-rounded integer boxes on cubic pieces and receipt times."""
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import json
import runpy
import sys

HERE=Path(__file__).resolve().parent
M=runpy.run_path(str(HERE/'inputs.py'))
CLOCK=M['CLOCK']
U=10**12


class Box:
    __slots__=('l','h')

    def __init__(self,l,h):
        self.l,self.h=l,h
        assert type(l) is type(h) is int and l<=h

    def __add__(self,b):
        return Box(self.l+b.l,self.h+b.h)

    def __sub__(self,b):
        return Box(self.l-b.h,self.h-b.l)

    def __mul__(self,b):
        if type(b) is int:
            assert b>=0
            return Box(b*self.l,b*self.h)
        p=[self.l*b.l,self.l*b.h,self.h*b.l,self.h*b.h]
        return Box(min(p)//U,-(-max(p)//U))

    def __truediv__(self,b):
        assert b.l>0
        return self*Box(U**2//b.h,-(-U**2//b.l))

    def square(self):
        p,q=self.l**2,self.h**2
        return Box(0 if self.l<=0<=self.h else min(p,q)//U,-(-max(p,q)//U))

    def sqrt(self):
        return Box(isqrt(self.l*U),isqrt(self.h*U)+1)


def box(f):
    f=F(f)*U
    return Box(f.numerator//f.denominator,-(-f.numerator//f.denominator))


def add(x,y):
    return tuple(p+q for p,q in zip(x,y,strict=True))


def sub(x,y):
    return tuple(p-q for p,q in zip(x,y,strict=True))


def mul(x,v):
    return tuple(p*v for p in x)


def dot(x,y):
    return sum((p*q for p,q in zip(x,y,strict=True)),Box(0,0))


def sq(x):
    return sum((p.square() for p in x),Box(0,0))


def norm(x):
    return sq(x).sqrt()


def axis(v):
    return mul(v,box(5)/norm(v))


def combine(row,weights):
    return tuple(sum(p*w for p,w in zip(col,weights,strict=True))
                 for col in zip(*row,strict=True))


def bezier(c):
    return [combine(c,w) for w in ((1,4,1,0),(0,4,2,0),(0,2,4,0),(0,1,4,1))]


def split(row):
    mid=combine(row,(1,3,3,1))
    left=[combine(row,w) for w in ((8,0,0,0),(4,4,0,0),(2,4,2,0))]
    right=[combine(row,w) for w in ((0,2,4,2),(0,0,4,4),(0,0,0,8))]
    return left+[mid],[mid]+right


def derivative(row):
    return [sub(y,x) for x,y in zip(row,row[1:])]


def hull(rows,scale,den):
    return [Box(min(c)*scale*U//den,-(-max(c)*scale*U//den))
            for c in zip(*rows,strict=True)]


def piece(row,h,depth):
    # Integer cubic Bezier hull, units 1/(6e6 * 8^depth) metres.
    den=6_000_000*8**depth
    rate=1000*2**depth
    x=hull(row,1,den)
    d=hull(derivative(row),3*rate,den*h)
    dd=hull(derivative(derivative(row)),6*rate*rate,den*h*h)
    a,b,v=x[:3],x[3:6],x[6:]
    a1,b1,v1=d[:3],d[3:6],d[6:]
    a2,b2,v2=dd[:3],dd[3:6],dd[6:]
    L=sq(v)
    if L.l<=0:
        return None
    alpha=dot(v,v1)/L
    beta=(dot(v,v2)+sq(v1))/L
    scale=box(5)/L.sqrt()
    s=add(a,mul(v,scale))
    s1=add(a1,mul(sub(v1,mul(v,alpha)),scale))
    term=add(sub(v2,mul(v1,alpha*2)),mul(v,alpha.square()*3-beta))
    s2=add(a2,mul(term,scale))
    r=norm(sub(a,b))
    min_z=min(a[2].l,b[2].l,s[2].l)
    speed=max(norm(c).h for c in (a1,b1,s1))
    accel=max(norm(c).h for c in (a2,b2,s2))
    return (min_z,r.l,-r.h,-speed,-accel)


def certify(rows,h,level=0):
    limits=piece(rows,h,level)
    if limits is not None and all(t>=l*U for t,l in zip(limits,(0,4,-20,-5,-2))):
        return limits,level,1
    assert level<12,('continuous failure',level,limits)
    left,right=[certify(c,h,level+1) for c in split(rows)]
    return tuple(min(z) for z in zip(left[0],right[0])),max(left[1],right[1]),left[2]+right[2]


def fixed(x):
    return ' '.join(f'{v/U:.9f}' for v in x)


class Track:
    def __init__(self,doc,p):
        c=doc['um']
        self.h=h=doc['step']
        self.start,last=M['bounds'](p,h)
        assert type(h) is int and h>0 and len(c)==last-self.start+1
        assert all(len(r)==9 and all(type(x) is int for x in r) for r in c)
        self.c=c
        parts=[certify(bezier(c[i:i+4]),h) for i in range(len(c)-3)]
        low,sep,negfar,negv,nega=map(min,zip(*(r[0] for r in parts)))
        print('pieces depth leaves',len(parts),max(r[1] for r in parts),sum(r[2] for r in parts))
        print('min depth, min/max spacing, speed and accel ceilings',
              fixed([low,sep,-negfar,-negv,-nega]))
        peak=0
        for side,((k,series),(B,Q)) in enumerate(zip(p.pressure,CLOCK)):
            assert len(series)==1149
            for j,z in enumerate(series,k):
                diff=self.at(B+Q*100*j,side)[2]-box(z/1000)
                peak=max(peak,diff.h,-diff.l)
        print('max depth error',fixed([peak]))
        assert peak<=U

    def at(self,t,side):
        # Exact rational time t in physical milliseconds.
        q=F(t)/self.h
        j,r=divmod(q.numerator,q.denominator)
        k=j-self.start
        assert 0<=k<=len(self.c)-4
        n=q.denominator
        weights=((n-r)**3,4*n**3-6*r*r*n+3*r**3,
                 n**3+3*r*n*n+3*r*r*n-3*r**3,r**3)
        u=3*side
        x=combine([v[u:u+3] for v in self.c[k:k+4]],weights)
        return tuple(box(F(a,6_000_000*n**3)) for a in x)

    def source(self,e):
        return add(self.at(e,0),axis(self.at(e,2)))


def credited(track,pair,nominal):
    windows=[]
    guess=[]
    for side,(m,(B,Q)) in enumerate(zip(pair,CLOCK)):
        estimates=[]
        for direction in (-1,1):
            t=B+Q*(m[0]+direction*F(1,2))
            a=track.at(t,side)
            e=t-F(5,1)/F(3,2)
            for _ in range(6):
                r=norm(sub(track.source(e),a))
                e=t-F(r.l+r.h,3*U)
            estimates.append(e)
            windows.append((direction,t,a))
        guess.append(estimates)
    # The iteration only proposes a time. Strict interval signs verify it.
    e=(max(d[0] for d in guess)+min(d[1] for d in guess))/2
    point=track.source(e)
    slack=[]
    for direction,t,a in windows:
        r=norm(sub(point,a))
        d=box(F(3,2)*(t-e))-r
        slack.append(d.l if direction>0 else -d.h)
    assert min(slack)>0,('arrival',pair[0][1:],min(slack))
    # One micrometre guard on the nominal vector. A separate Taylor
    # implementation evaluates the true trigonometric coordinates.
    delta=norm(sub(axis(track.at(e,2)),[box(F(float(x))) for x in nominal])).h
    return box(e),delta+U//10**6,min(slack)


def free(track,pair):
    B,Q=CLOCK[1]
    ta=pair[0][0]
    tb=B+Q*pair[1][0]
    w=min(F(499,1000),max(-F(499,1000),(ta-tb)/(1+Q)))
    a,b=ta-w,tb+Q*w
    x,y=track.at(a,0),track.at(b,1)
    r=norm(sub(x,y))
    margin=r.l-box(abs(a-b)*F(3,2)).h
    assert margin>0 and min(x[2].l,y[2].l)>0
    # Source on the open chord, e = (a+b)/2 - distance/3, in ms.
    return box((a+b)/2)-r/box(3),margin


def check(root,path):
    doc=json.loads(Path(path).read_text())
    assert doc['sign'] in [-1,1] and doc['shift']==0
    p,sel,v=M['read'](root)
    # Compare the binary64 vector to an independent rational Taylor enclosure.
    trig=runpy.run_path(str(HERE/'axis_audit.py'))
    mat=trig['loadmat'](Path(root)/'sw15_090aprh10.mat',variable_names=['head','pitch'],squeeze_me=True)
    nominal=trig['directions'](mat,[p.marks[i] for t,i,j in sel],0)
    for vec,reference in zip(v,nominal,strict=True):
        assert all(abs(F(float(x))-F(y,10**18))<F(1,10**9) for x,y in zip(vec,reference))
    v[:,2]*=doc['sign']
    print('vertical sign',doc['sign'])
    track=Track(doc,p)
    which={i:j for j,(t,i,row) in enumerate(sel)}
    times,errors,slacks,free_slacks=[],[],[],[]
    for i,pair in enumerate(p.marks):
        if i in which:
            e,change,margin=credited(track,pair,v[which[i]])
            errors.append(change)
            slacks.append(margin)
        else:
            e,margin=free(track,pair)
            free_slacks.append(margin)
        times.append(e)
    times.sort(key=lambda x:x.l)
    min_gap=min(y.l-x.h for x,y in zip(times,times[1:]))
    assert min_gap>0 and len(errors)==70 and len(times)==226
    assert times[0].l>track.start*track.h*U
    assert times[-1].h<(track.start+len(track.c)-3)*track.h*U
    print('min emission separation ms',fixed([min_gap]))
    print('min timing, triangle margins m',fixed([min(slacks),min(free_slacks)]))
    print('max proxy discrepancy m',fixed([max(errors)]))
    assert max(errors)<=U//2


if __name__=='__main__':
    for witness in sys.argv[2:]:
        check(sys.argv[1],witness)
