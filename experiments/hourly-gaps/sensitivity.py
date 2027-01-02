"""Secondary checks from sensitivity-plan.md. Use closed intervals and exact slopes."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from archive import inputs,TAGS
from check import decimal,describe,targeted
from periodic import SEC,MS,Schedule,survivors,witness,blocked,free


def rigorous_cells(times,center,ks,model,losses):
    """Group adjacent 0.01 s cells only when one enclosure covers the whole group."""
    stack = [(model.period,model.variation,2*model.variation//model.step)]
    checked = 0
    covered = 0
    unresolved = []
    while stack:
        middle,h,size = stack.pop()
        checked += 1
        possible = survivors(times,center,ks,model,middle,h)[losses]
        if not possible:
            covered += size
            continue
        # Avoid unnecessary refinement after an actual compatible example.
        test = witness(times,center,ks,model,[(middle,h,possible)],losses)
        if test:
            return checked,covered,unresolved,test
        if size==1:
            unresolved.append((middle,h,possible))
        else:
            j = size//2
            stack.extend([(middle-h+j*(model.step//2), j*(model.step//2), j),
                          (middle+j*(model.step//2), (size-j)*(model.step//2), size-j)])
    assert covered+len(unresolved)==2*model.variation//model.step
    return checked,covered,unresolved,None


def cell_exact_outer(times, center, ks, model, p, h):
    # Merge impossible actual centers, allow independent jitter, then
    # allow the whole period bin for *each k separately*. A superset.
    from periodic import intersect
    possibilities = [center]
    for k in ks:
        bad = blocked(times,center,k*p,model.half-model.error,
                      model.false,model.jitter+abs(k)*h)
        possibilities = intersect(possibilities,free(center,bad))
        if not possibilities:
            break
    return possibilities


def threshold(times,center,ks,model):
    lo,hi = -1,64
    proof = None
    example = None
    while lo+1<hi or example is None:
        count = hi if example is None else (lo+hi)//2
        if count>1024:
            raise ArithmeticError("Increase the search range")
        trial = replace(model,false=count)
        remains = [(p,h,xs) for p,h in trial.cells()
                   if (xs:=cell_exact_outer(times,center,ks,trial,p,h))]
        if not remains:
            lo = count
            proof = trial
            if example is None:
                hi *= 2
            continue
        result = witness(times,center,ks,trial,remains)
        if result is None:
            # Do not infer feasibility from an outer cell.
            return lo+1,hi,example
        hi = count
        example = result
    assert proof is not None and lo+1==hi
    return lo+1,hi,example


def main(path,search):
    windows,_,lists = inputs(path,search)
    times = lists[TAGS[0]]
    w = windows[8]
    for drift in (180*MS,60*SEC):
        for offset in (5*SEC,30*SEC):
            model = Schedule(variation=drift)
            center,ks = targeted(w,model,(times[0],times[-1]),offset)
            n = 2*drift//model.step
            width = center[1]-center[0]
            print("period +/-",decimal(drift),"offset +/-",decimal(offset),
                  "center width",decimal(width),"cells",n)
            print("cycle:full_span_s",*(f"{k}:{decimal(width+2*(model.half+model.jitter+abs(k)*drift))}"
                                      for k in ks))
            for skip in (0,1):
                tried,covered,unresolved,test = rigorous_cells(times,center,ks,model,skip)
                print("  drop",skip,"groups tested",tried,"cells excluded",covered,
                      "unresolved singles",len(unresolved),"witness",bool(test))
                describe("sensitivity",test,times,model,sum(w)//2,w,offset)
            if offset==5*SEC and drift==180*MS:
                lower,upper,case = threshold(times,center,ks,model)
                print("False marks per interruption: lower, upper",lower,upper)
                describe("threshold",case,times,replace(model,false=upper),sum(w)//2,w,offset)


if __name__ == "__main__":
    main(*sys.argv[1:])
