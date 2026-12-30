"""Targeted and whole-period tests from plan.md. Print no individual mark times."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from periodic import MS, SEC, Schedule, blocked, free, inner_marks, middle, screen, witness
from archive import inputs, REQUIRED, TAGS


def targeted(w, model, span, offset, guard=1800*SEC):
    a,b = w
    pad = model.half + model.jitter + model.error + offset
    center = a-pad,b+pad
    return center,model.support(center,span,(a-guard,b+guard))


def full(model,span):
    a = span[0]+12*SEC
    center = a,a+model.period+model.variation
    return center,[k for k in model.support(center,span) if k>=0]


def classify(times,center,ks,model,stress=False):
    if len(ks)<2:
        return ["A","A"],[None,None]
    cells = screen(times,center,ks,model)
    status,examples = [],[]
    for j in range(2 if stress else 1):
        example = witness(times,center,ks,model,cells[j],j)
        status.append("E" if not cells[j] else "F" if example else "?")
        examples.append(example)
    return status,examples


def decimal(t):
    if t is None:
        return "skip"
    sign = "-" if t<0 else ""
    x,y = divmod(abs(t),SEC)
    return sign+f"{x}.{y:018d}".rstrip("0").rstrip(".")


def contact(times,model,window,offset,c):
    # A k=0 jitter must touch W after one common unknown table offset.
    a,b = window
    dt = model.half+offset+model.error
    limits = max(-model.jitter,a-c-dt),min(model.jitter,b-c+dt)
    assert limits[0]<=limits[1]
    r = model.half-model.error
    free_zero = free(limits,blocked(times,limits,c,r,model.false))
    choices = free_zero or [limits]
    d = 0 if any(l<=0<=r for l,r in choices) else middle(*choices[0])
    # Add shift to coda times to put them on the search clock.
    low = max(-offset,c+d-b-model.half-model.error)
    high = min(offset,c+d-a+model.half+model.error)
    assert low<=high
    shift = 0 if low<=0<=high else middle(low,high)
    assert c+d+model.half >= a+shift-model.error and c+d-model.half <= b+shift+model.error
    return d,shift,bool(free_zero)


def describe(label,answer,times,model,origin,w=None,offset=0):
    if answer is None:
        return
    c,p,d = answer
    d = dict(d)
    details = []
    if w:
        y,shift,ok = contact(times,model,w,offset,c)
        d[0] = y
        details = ["table_shift",decimal(shift),"target_also",ok]
    print("example",label,"c_rel",decimal(c-origin),"P",decimal(p),*details,
          "jitter",*(f"{k}={decimal(v)}" for k,v in sorted(d.items())))


def report_windows(ws,marks,codas):
    low = inner_marks(marks)
    span = marks[0],marks[-1]
    columns = {"primary":[], "lose_one":[], "inner":[], "codas":[],
               "period3540":[], "period3660":[],
               "minus3600":[], "plus3600":[], "minus60":[], "plus60":[]}
    print("Window statuses. E excluded, F example, ? unresolved, A abstain")
    print("rank needed k_search k_codas",*columns)
    examples = {}
    all_witnesses = []
    for i,window in enumerate(ws,1):
        support = []
        for label,period,seconds in (
            ("primary",3600,0), ("inner",3600,0), ("codas",3600,0),
            ("period3540",3540,0), ("period3660",3660,0),
            ("minus3600",3600,-3600), ("plus3600",3600,3600),
            ("minus60",3600,-60), ("plus60",3600,60)):
            w = tuple(x+SEC*seconds for x in window)
            coda = label=="codas"
            times = codas if coda else low if label=="inner" else marks
            offset = 0 if coda else 5*SEC
            model = Schedule(period=period*SEC,false=int(not coda))
            center,ks = targeted(w,model,(codas[0],codas[-1]) if coda else span,offset)
            if label in ("primary","codas"):
                support.append(len(ks))
            status,answers = classify(times,center,ks,model,stress=label=="primary")
            keys = [label,"lose_one"] if label=="primary" else [label]
            for j,key in enumerate(keys):
                columns[key].append(status[j])
                if answers[j]:
                    info = (key+"-"+str(i),answers[j],times,model,sum(w)//2,w,offset)
                    if key not in examples or i==9:
                        examples[key] = info
                    all_witnesses.append(info)
        print(i,int(i in REQUIRED),*support,*(x[-1] for x in columns.values()))
    print("Each group in E F ? A order")
    for name,col in columns.items():
        counts = []
        for group in (REQUIRED,set(range(1,33))-REQUIRED):
            counts.append("/".join(str(sum(col[i-1]==t for i in group)) for t in "EF?A"))
        print(name,*counts)
    print("Target examples relative to midpoint, in seconds, one per surviving column")
    for case in (all_witnesses if "--all-examples" in sys.argv else examples.values()):
        describe(*case)


def count_test(ws,ts):
    print("9 other cycles, each alone. Lower bounds on marks forced into interruption")
    for label,marks in (("all",ts),("inner",inner_marks(ts))):
        model = Schedule()
        center,ks = targeted(ws[8],model,(ts[0],ts[-1]),5*SEC)
        lower = []
        for k in ks:
            lo,hi = 0,1
            def possible(allowed):
                for period,step in model.cells():
                    rad = model.half-model.jitter-model.error-abs(k)*step
                    if free(center,blocked(marks,center,k*period,rad,allowed)):
                        return True
                return False
            while not possible(hi):
                lo,hi = hi,hi*2
            if possible(0):
                hi = 0
            while lo+1<hi:
                mid = (lo+hi)//2
                if possible(mid):
                    hi = mid
                else:
                    lo = mid
            lower.append(hi)
        print(label,*(f"{k}={n}" for k,n in zip(ks,lower)))


def main(first,second):
    ws,cs,ss = inputs(first,second)
    print("Whole-period screen on all search lists. Examples relative to first mark.")
    for tag in TAGS:
        ts = ss[tag]
        model = Schedule()
        center,ks = full(model,(ts[0],ts[-1]))
        status,examples = classify(ts,center,ks,model,True)
        print(tag,"marks, coda starts, cycles, verdict, lose one",len(ts),len(cs[tag]),len(ks),*status)
        for loss,answer in enumerate(examples):
            describe(tag+"-"+str(loss),answer,ts,model,ts[0])
    count_test(ws,ss[TAGS[0]])
    report_windows(ws,ss[TAGS[0]],cs[TAGS[0]])


if __name__ == "__main__":
    main(*sys.argv[1:3])
