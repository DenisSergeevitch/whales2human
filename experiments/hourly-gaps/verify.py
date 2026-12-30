"""Verify the relative examples in the two score files by direct substitution."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from archive import TAGS,inputs
from check import full,targeted
from periodic import SEC,MS,Schedule,ticks,inner_marks
from sensitivity import cell_exact_outer


def validate(fields,times,codas,ws,all_tags):
    label = fields[1]
    margin = 5*SEC
    false = 1
    target = None
    lost = 0
    index = fields.index("jitter")
    jitter = {int(k):None if d=="skip" else ticks(d)
              for k,d in (word.split("=") for word in fields[index+1:])}
    if label.startswith("sw"):
        tag,loss = label.split("-")
        lost = int(loss)
        x = all_tags[tag]
        origin = x[0]
        model = Schedule()
        center,ks = full(model,(x[0],x[-1]))
    else:
        name,i = ("threshold","9") if label=="threshold" else label.split("-")
        lost = int(name=="lose_one")
        period = {"period3540":3540,"period3660":3660}.get(name,3600)
        delta = {"minus60":-60,"plus60":60,"minus3600":-3600,"plus3600":3600}.get(name,0)
        target = tuple(z+delta*SEC for z in ws[int(i)-1])
        origin = sum(target)//2
        if name=="codas":
            false = margin = 0
        if name=="threshold":
            false = 19
        data = codas if name=="codas" else times
        x = inner_marks(data) if name=="inner" else data
        model = Schedule(period=period*SEC,false=false)
        center,ks = targeted(target,model,(data[0],data[-1]),margin)
    c = ticks(fields[3])+origin
    p = ticks(fields[5])
    assert center[0]<=c<=center[1] and abs(p-model.period)<=model.variation
    assert set(jitter)==set(ks) | ({0} if target else set())
    assert sum(d is None for d in jitter.values())<=lost
    if target:
        shift = ticks(fields[7])
        assert abs(shift)<=margin
        assert target[0]+shift-5*SEC-MS<=c+jitter[0]<=target[1]+shift+5*SEC+MS
    counts = {}
    for k,d in jitter.items():
        if d is None:
            continue
        assert abs(d)<=SEC
        t = c+k*p+d
        count = sum(abs(v-t)<5*SEC-MS for v in x)
        counts[k] = count
        if target and k==0:
            assert (count<=false)==(fields[9]=="True")
        else:
            assert count<=false
    if label=="threshold":
        assert max(counts[k] for k in ks)==19
        print(label,"marks at k="+",".join(map(str,sorted(counts))),
              *(counts[k] for k in sorted(counts)))


def refine(ts,ws):
    # After the primary score two secondary screens had outer intervals
    # without an example. Apply the stronger jitter test to them only.
    for key in (TAGS[4],TAGS[0]):
        x = ts[key]
        span = x[0],x[-1]
        m = Schedule()
        if key==TAGS[4]:
            c,ks = full(m,span)
            drops = ks
            name = "090a losing one"
        else:
            c,ks = targeted(tuple(z+60*SEC for z in ws[19]),m,span,5*SEC)
            drops = [None]
            name = "061b window 20 shifted +60 s"
        groups = [[k for k in ks if k!=leave] for leave in drops]
        remaining = sum(any(cell_exact_outer(x,c,g,m,p,h) for g in groups)
                        for p,h in m.cells())
        print(name,"cells left after merging before erosion",remaining)


def main(path,source):
    windows,cs,ss = inputs(path,source)
    n = 0
    for name in ("check.txt","sensitivity.txt"):
        for line in (HERE/name).read_text(encoding="utf8").splitlines():
            if line.startswith("example "):
                validate(line.split(),ss[TAGS[0]],cs[TAGS[0]],windows,ss)
                n += 1
    print(n,"printed examples directly verified")
    refine(ss,windows)


if __name__=="__main__":
    main(*sys.argv[1:])
