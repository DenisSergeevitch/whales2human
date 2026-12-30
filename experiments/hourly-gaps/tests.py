"""Synthetic tests including exact contacts, continuous variation and one lost cycle."""
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import classify, targeted
from periodic import Schedule, SEC, MS, ticks, free, union_open, survivors, screen, witness
from predict import plant


def boundaries():
    assert ticks("0.001")==MS
    assert ticks("999999999999.000000000000000001")==999999999999*SEC+1
    try:
        ticks(".0000000000000000001")
    except ValueError:
        pass
    else:
        raise AssertionError("Precision lost")
    assert free((-1,1),union_open([(-2,0),(0,2)])) == [(0,0)]
    assert free((-1,1),union_open([(-2,0),(-1,2)])) == []
    model = Schedule(variation=0,jitter=0)
    width = 5*SEC-MS
    def possible(x):
        return survivors(x,(0,0),[0],model,model.period)[0]
    assert possible([-width,0,width])==[(0,0)]
    assert possible([-width+1,0,width])==[]
    assert possible([0])==[(0,0)]
    # Two marks in one cycle may need opposite jitters to escape.
    weak = Schedule(variation=0,false=0)
    pair = [-4500*MS,4500*MS]
    cells,_ = screen(pair,(0,0),[0],weak)
    assert cells and witness(pair,(0,0),[0],weak,cells) is None
    # Two failures in *one* occurrence still cost just one lost cycle.
    t = [0,1,2,3]
    ok,one = survivors(t,(0,0),[0,1],model,model.period)
    assert not ok and one==[(0,0)]
    exact = Schedule(period=60*SEC,variation=0)
    span = (24*SEC-MS,36*SEC+MS)
    assert exact.support((30*SEC,30*SEC),span)==[0]
    assert exact.support((30*SEC,30*SEC),span,(36*SEC,40*SEC))==[]
    assert exact.support((30*SEC,30*SEC),span,(36*SEC+1,40*SEC))==[0]
    x = [-5*SEC,-3*SEC,-2*SEC,5*SEC]
    assert plant(x,[0])==[-5*SEC,-3*SEC,5*SEC]


def example():
    # Synthetic 4-minute stretch. Mask the minute containing second 90.
    m = Schedule(period=60*SEC,variation=100*MS,jitter=500*MS)
    w = (90*SEC,90*SEC)
    span = (0,240*SEC)
    center,ks = targeted(w,m,span,0,5*SEC)
    assert ks==[-1,1,2]
    for recurring in (False,True):
        x = [t*SEC for t in range(241) if
             (abs(t-90)>=5 if not recurring else abs(t%60-30)>=5)]
        outcome,cases = classify(x,center,ks,m,True)
        assert outcome==(["F","F"] if recurring else ["E","E"])


def integer_grid():
    # Toy units are ticks here. Endpoints are integers, so existence of
    # an exact jitter on an integer center is decided by integer jitter.
    rng = Random(101)
    center = (0,5)
    ks = [-2,1,2]
    for i in range(48):
        m = Schedule(period=90,variation=4,step=2,half=5,jitter=2,error=1,false=i%3)
        x = sorted({90*k+rng.randrange(-15,18) for k in ks for _ in range(12)})
        outer = screen(x,center,ks,m)
        for p in range(86,95):
            exact = survivors(x,center,ks,m,p,exact=True)
            for c in range(6):
                strikes = sum(min(sum(abs(t-c-k*p-j)<4 for t in x)
                                  for j in range(-2,3))>m.false for k in ks)
                for skip in (0,1):
                    feasible = strikes<=skip
                    assert feasible==any(a<=c<=b for a,b in exact[skip])
                    if feasible:
                        assert any(abs(h-p)<=r and any(a<=c<=b for a,b in intervals)
                                   for h,r,intervals in outer[skip])


if __name__=="__main__":
    boundaries()
    example()
    integer_grid()
    print("Endpoints, guard, illustrative examples and 2592 grid cases passed")
