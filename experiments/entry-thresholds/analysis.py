from collections import defaultdict
from fractions import Fraction as F
from itertools import product

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


folds = read("norway-dive-forecast/folds.txt",
    "cce3050ee611313b846a5f1df0fa350a229b4a44f7fee26de187508772876f41")
blocks = read("entry-residual/score_entry.txt",
    "d3832a27bfee88dd267ed181b3f553e59f467f94e479b7fd101725c10bbe9353")

source = {}
for r in blocks:
    if r.startswith("sw") and len(r.split())==13:
        a = r.split()
        source[a[0]] = (int(a[1]),F(a[5])-F(a[6]))
rows = defaultdict(list)
for r in folds[folds.index("held within_changed baseline offset conditional")+1:]:
    if r.startswith("sw"):
        key, _, p, _, q = r.split()
        rows[key].append((F(p),F(q)))
print("blocks, scored, changed",len(source),sum(v[0] for v in source.values()),
      sum(map(len,rows.values())))
assert len(source)==8
compatible = []
for key,g in rows.items():
    n, change = source[key]
    options = []
    for yy in product([0,1],repeat=len(g)):
        gain = sum((p-y)**2-(q-y)**2 for (p,q),y in zip(g,yy))
        if abs(gain-n*change) <= F(1,10**7):
            options.append([(key,p,q,y,n) for (p,q),y in zip(g,yy)])
    print(key,"compatible outcomes",[[x[3] for x in option] for option in options])
    assert options
    compatible.append(options)


def gain(panel,h):
    return sum(F(1,n)*(y-h) for _,p,q,y,n in panel if p<h<=q)


def direct(panel,h):
    def loss(p,y):
        return h*(1-y) if p>=h else (1-h)*y
    return sum((loss(p,y)-loss(q,y))/n for _,p,q,y,n in panel)


panels = []
edges = {F(0),F(1)}
for sample in product(*compatible):
    cases = sum(sample,[])
    for k,p,q,y,n in cases:
        assert q>p
        edges.update((p,q))
    for drop in [None,*rows]:
        panels.append((drop,[r for r in cases if r[0]!=drop]))
edges = sorted(edges)
cuts = set(edges)
for _,group in panels:
    for a,b in zip(edges,edges[1:]):
        active = [(y,n) for _,p,q,y,n in group if p<b<=q]
        if active:
            zero = sum(F(y,n) for y,n in active)/sum(F(1,n) for _,n in active)
            if a<zero<b:
                cuts.add(zero)
cuts = sorted(cuts)
print("omit width_better width_worse tied gain_at_half")
for drop,group in panels:
    better = worse = F(0)
    for a,b in zip(cuts,cuts[1:]):
        h = (a+b)/2
        for t in (a,h,b):
            assert direct(group,t)==gain(group,t)
        if gain(group,h)>0:
            better += b-a
        if gain(group,h)<0:
            worse += b-a
    print(drop,*[round(float(v),9) for v in
          [better,worse,1-better-worse,gain(group,F(1,2))/(8-(drop is not None))]])
print("edge, all positive at edge?, all positive to next?")
width = F(0)
for a,b in zip(cuts,cuts[1:]+[cuts[-1]]):
    at = all(gain(g,a)>0 for _,g in panels)
    between = all(gain(g,(a+b)/2)>0 for _,g in panels)
    if between:
        width += b-a
    print(f"{float(a):.9f}",int(at),int(between))
print("common width",float(width))

# Post-score consistency check. Unchanged minutes contribute nonnegative
# loss to BOTH printed totals, bounded by their count.
print("post-score feasibility against total history loss")
bounds={r.split()[0]:F(r.split()[5]) for r in blocks
        if r.startswith("sw") and len(r.split())==13}
actual=[]
for sample in product(*compatible):
    cases=sum(sample,[])
    ok=True
    for g in sample:
        k=g[0][0]
        n=source[k][0]
        rest=n*bounds[k]-sum((p-y)**2 for _,p,_,y,_ in g)
        if not -F(1,10**7)<=rest<=n-len(g)+F(1,10**7):
            print("impossible residual",k,[x[3] for x in g],float(rest))
            ok=False
    if ok:
        print("retained",[(k,y) for k,p,q,y,n in cases])
        for drop in [None,*rows]:
            actual.append([x for x in cases if x[0]!=drop])
assert actual
print("surviving intervals and endpoint inclusion")
for a,b in zip(cuts,cuts[1:]):
    if all(gain(g,(a+b)/2)>0 for g in actual):
        print(float(a),float(b),all(gain(g,a)>0 for g in actual),
              all(gain(g,b)>0 for g in actual))
