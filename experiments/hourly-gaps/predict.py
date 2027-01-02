"""Held-out late cycles and planted interruptions. No random sampling."""
from bisect import bisect_left, bisect_right
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import inputs,TAGS
from check import decimal,full,targeted
from periodic import (SEC,MS,Schedule,screen,survivors,free,blocked,intersect,
                      merge_closed)


def phase(times,span):
    model = Schedule(variation=0)
    center,_ = full(model,span)
    _,ks = full(Schedule(),span)
    if len(ks)<3:
        return None,ks,"short"
    found,_ = survivors(times,center,ks[:3],model,model.period)
    if not found:
        return None,ks,"empty"
    start,stop = min(found,key=lambda w:(w[0]-w[1],w[0]))
    if stop-start > 30*SEC:
        return None,ks,"wide "+decimal(stop-start)+" s"
    return (start+stop)//2,ks,"chosen"


def common_offset(times,codas,centers):
    # Search nominal center g, actual g+j. Coda center on the other
    # table is g+j-shift. One common shift must work for all cycles.
    if not codas:
        return "no-list"
    current = [(-5*SEC,5*SEC)]
    for g in centers:
        a = (-SEC,SEC)
        b = (-6*SEC,6*SEC)
        first = free(a,blocked(times,a,g,5*SEC-MS,1))
        second = free(b,blocked(codas,b,g,5*SEC-MS,0))
        difference = merge_closed([(l-y,r-x) for l,r in first for x,y in second],[])
        current = intersect(current,difference)
        if not current:
            return "empty"
    return "possible"


def predict(times,span,codas=None,planted=()):
    c,ks,status = phase(times,span)
    if c is None:
        return False,status
    def population(a,b):
        return bisect_right(times,b)-bisect_left(times,a)
    def active(x):
        return (x-21*SEC>=span[0] and x+21*SEC<=span[1]
                and population(x-21*SEC,x-6*SEC)>=8 and population(x+6*SEC,x+21*SEC)>=8)
    def pass_at(x):
        r = 4*SEC-MS
        return bisect_left(times,x+r)-bisect_right(times,x-r)<=1
    late = [c+3600*SEC*k for k in ks[3:]]
    common = [t for t in late if all(active(t+j*SEC) for j in (0,-60,60))]
    good = [sum(pass_at(t+j*SEC) for t in common) for j in (0,-60,60)]
    success = len(common)>=2 and good[0]==len(common) and max(good[1:])<good[0]
    fields = ["late",len(late),"contradictions",*[k for k,t in zip(ks[3:],late) if not pass_at(t)],
              "common active",len(common),"passes",*good]
    if codas is not None:
        fields.extend(["both lists",common_offset(times,codas,[c+3600*SEC*k for k in ks])])
    if planted:
        hits = sum(any(abs(t-v)<5*SEC for v in planted) for t in common)
        fields.extend(["center recovered",hits])
    return success," ".join(map(str,fields))


def plant(times,centers):
    # Open holes. Keep the earliest listed time strictly inside each.
    remove = set()
    for t in centers:
        i = bisect_right(times,t-5*SEC)
        j = bisect_left(times,t+5*SEC)
        remove.update(times[i+1:j])
    return [x for x in times if x not in remove]


def main(source,clicks):
    windows,codas,lists = inputs(source,clicks)
    print("Late check: pass and support. Contradictions listed by cycle number.")
    for tag in TAGS:
        t = lists[tag]
        print(tag,*predict(t,(t[0],t[-1]),codas[tag]))
    print("Plants. True phase in outer set, marks removed, late rule pass and support")
    m = Schedule()
    for tag in TAGS:
        t = lists[tag]
        span = t[0],t[-1]
        spec = [("phase",t[0]+900*SEC,full(m,span))]
        if tag==TAGS[0]:
            w = windows[8]
            spec.append(("W9",sum(w)//2,targeted(w,m,span,5*SEC)))
        for label,base,(center,ks) in spec:
            for shift in (0,-180*MS,180*MS):
                p = m.period+shift
                n = (span[1]-span[0])//p + 3
                actual = [base+k*p+(SEC*(-1)**(k%2) if shift else 0)
                          for k in range(-n,n+1)]
                altered = plant(t,actual)
                out,_ = screen(altered,center,ks,m)
                found = any(abs(period-p)<=h and any(a<=base<=b for a,b in intervals)
                            for period,h,intervals in out)
                assert found
                print(tag,label,decimal(p),found,len(t)-len(altered),*predict(altered,span,planted=actual))


if __name__ == "__main__":
    main(*sys.argv[1:])
