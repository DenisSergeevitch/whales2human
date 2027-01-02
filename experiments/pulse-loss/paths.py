"""Construct and verify paths for the whole schedule, including singletons."""
from bisect import bisect_right
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fit import CASES,best,panel


def value(xs,ys,t,out=0):
    """Linear interpolation and linear extension with common tail slope."""
    k=bisect_right(xs,t)
    if k==0:
        return ys[0]+out*(t-xs[0])
    if k==len(xs):
        return ys[-1]+out*(t-xs[-1])
    j=k-1
    return ys[j]+(ys[k]-ys[j])*(t-xs[j])/(xs[k]-xs[j])


def strict(seq):
    return all(a<b for a,b in zip(seq,seq[1:]))


def corrected(x,y,path,model):
    sigma=model.tolerance(x,y)
    rate=model.slope()
    mid=[x[i]+y[j] for i,j in path]
    lag=[y[j]-x[i] for i,j in path]
    chosen=[max(d-2*sigma-rate*abs(t-u) for d,u in zip(lag,mid)) for t in mid]
    assert strict(mid)
    result=[]
    for side,seq in enumerate((x,y)):
        used=[seq[pair[side]] for pair in path]
        paired=[(u+(2*side-1)*d)/2 for u,d in zip(mid,chosen)]
        errors=[a-b for a,b in zip(paired,used)]
        all_times=[t+value(used,errors,t) for t in seq]
        assert strict(all_times)
        assert all(abs(t-u)<=sigma for t,u in zip(seq,all_times))
        result.append(all_times)
    return result


def physical(x,y,path,model):
    c,v=model.sound,model.speed
    a,b=c-v,c+v
    X,Y=corrected(x,y,path,model)
    left=[X[i] for i,j in path]
    right=[Y[j] for i,j in path]
    times=[F(0)]
    source=[F(0)]
    for i in range(1,len(path)):
        dx=left[i]-left[i-1]
        dy=right[i]-right[i-1]
        p=max(a*dx,a*a*dy/b)
        q=max(a*dy,a*a*dx/b)
        assert a*dx<=p<=b*dx and a*dy<=q<=b*dy
        times.append(times[-1]+(p+q)/(2*c))
        source.append(source[-1]+(p-q)/2)
    # Make the receivers bracket every source position, even outside
    # measured arrivals, by moving the emission clock sufficiently early.
    offset=min(X[0],Y[0])-times[-1]-(max(source)-min(source))/c-1
    times=[t+offset for t in times]
    A=[s-c*(u-t) for s,t,u in zip(source,times,left)]
    B=[s+c*(u-t) for s,t,u in zip(source,times,right)]
    assert max(A)<min(source) and min(B)>max(source)
    for ts,zs in [(times,source),(left,A),(right,B)]:
        assert strict(ts)
        assert all(abs(zs[i]-zs[i-1])<=v*(ts[i]-ts[i-1]) for i in range(1,len(ts)))
    def transformed(t,s,sign):
        return [c*u+sign*z for u,z in zip(t,s)]
    emissions=[]
    for given,arrivals,positions,sign in ((X,left,A,1),(Y,right,B,-1)):
        axis=transformed(times,source,sign)
        assert strict(axis)
        heard=[value(axis,times,c*t+sign*value(arrivals,positions,t),F(1,c)) for t in given]
        assert strict(heard)
        emissions.append(heard)
    common=set(emissions[0])&set(emissions[1])
    assert common==set(times)
    for e in set(emissions[0])|set(emissions[1]):
        s=value(times,source,e)
        for given,heard,arrivals,positions,sign in ((X,emissions[0],left,A,1),(Y,emissions[1],right,B,-1)):
            axis=transformed(arrivals,positions,sign)
            assert strict(axis)
            t=value(axis,arrivals,c*e+sign*s,F(1,c))
            z=value(arrivals,positions,t)
            assert c*(t-e)==abs(s-z) and t>e
            if e in heard:
                assert given[heard.index(e)]==t
            else:
                assert t not in given
    return len(common)


if __name__=='__main__':
    for wide in (False,True):
        data,skip,stats=panel(*sys.argv[1:],short=wide)
        model=CASES['main']
        total=pulses=matched=0
        for rows in data.values():
            for x,y in rows:
                path=best(x,y,model)
                matched+=physical(x,y,path,model)
                pulses+=len(x)+len(y)-len(path)
                total+=1
        print("OK paths, distinct emissions over links, matched, allow short gaps",total,pulses,matched,wide)
