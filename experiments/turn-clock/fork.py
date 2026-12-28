"""T-3212, post hoc. Timing on the wearer's tag when the wearer comes next."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Inputs, MS, FORK, S, assemble, read, stage
import check


def slot(c):
    return "R" if c.r.slot == 1 else ("O" if c.o.slot == 1 else None)


def stats(label, cases):
    print(label, len(cases), "wearer-next", sum(c.target==slot(c) for c in cases))
    for k in (1, 3, 5):
        def pick(c):
            return "R" if k == 1 else stage(c,k)[1]
        predicts = sum(pick(c) == slot(c) for c in cases)
        hits = sum(pick(c) == c.target == slot(c) for c in cases)
        others = sum(pick(c) == c.target != slot(c) for c in cases)
        print(k, "predicted wearer, right, right alternative, all misses",
              predicts, hits, others, len(cases)-hits-others)
    for flag in (True, False):
        seq = [c for c in cases if (c.target == slot(c)) == flag and c.target!="none"]
        full = [c for c in seq if len(c.x.clicks) >= 3]
        print("wearer first" if flag else "another first",len(seq),"with X3",len(full),
              "first earlier than X2 X3 X3-100ms X3+100ms X-last",
              *[sum(c.x.t+c.gap < c.x.clicks[j]+err for c in full)
                for j,err in [(1,0),(2,0),(2,-100*MS),(2,100*MS),(-1,0)]])


def ms(time):
    return f"{time/MS:+.4f}"


def pairs(first, second):
    return [(i,j) for i,u in enumerate(first,1) for j,v in enumerate(second,1)
            if abs(u-v) <= MS]


def measure(root):
    d = Inputs(root)
    raw,cet,dates,spans = check.inputs(root)
    f = root/"S58B/codamd.csv"
    assert sha256(f.read_bytes()).hexdigest() == (
        "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    data = read(f)
    names = {r["codanum"]:r for r in data}
    assert len(names)==len(data)
    bundles = []
    for label, rows, source in [("S19A",d.a,raw),("S01",d.b,cet)]:
        choices = [c for c in assemble(d,rows) if slot(c) and c.wearer not in (0,9999)]
        cases = [c for c in choices if c.x.tag in FORK]
        stats(label+" FORK",cases)
        stats(label+" other dates",[c for c in choices if c.day not in
              {d.days[tag] for tag in FORK}])
        targets = [c for c in cases if c.target==slot(c)]
        keys = {c.key: (c.gap, c.x.clicks[1]-c.x.t, c.x.clicks[2]-c.x.t) for c in targets}
        # Recompute roster and lags via the independent parser and trial builder.
        compare = {}
        for q in check.trials(list(check.calls(source)),dates,spans):
            if q.x.tag in FORK and {"R":q.r.who,"O":q.o.who}.get(q.outcome)==1:
                key = tuple((z.tag,z.time*S,z.who) for z in (q.x,q.r,q.o))
                compare[key] = (q.lag*S,(q.x.ticks[1]-q.x.time)*S,(q.x.ticks[2]-q.x.time)*S)
        assert keys == compare
        bundles.append(keys)
        print("cue target tag slot wearer-start X2 X3 start-minus-X3 since-last-wearer-click ms")
        for c in sorted(targets,key=lambda c:c.x.line):
            x = c.x
            y, = [r for r in rows if r.block==x.block and r.t == x.t+c.gap]
            w = c.r if slot(c)=="R" else c.o
            print(x.line,y.line,x.tag,slot(c),ms(c.gap),ms(x.clicks[1]-x.t),
                  ms(x.clicks[2]-x.t),ms(y.t-x.clicks[2]),ms(y.t-w.clicks[-1]))
            if label=="S01":
                continue
            u,v = raw[x.line-2],raw[y.line-2]
            rec = names.get(v["codaNUM2018"])
            name = None
            if rec and rec["focal"]=="True" and abs(Q(rec["Duration"])-Q(v["Duration"]))<=Q(1,1000):
                name = rec["whale"]
            share = pairs(x.clicks,y.clicks)
            same = [(i,j) for i,j in share if
                    Q(u[f"IPI{i}"]) == Q(v[f"IPI{j}"]) > 0]
            print("  focal X target, name, shared, equal positive IPI",
                  u["Focal"],v["Focal"],name,share,same)
            clean_x = [a for i,a in enumerate(x.clicks,1) if i not in {i for i,j in share}]
            clean_y = [a for j,a in enumerate(y.clicks,1) if j not in {j for i,j in share}]
            print("  target cleaned, X cleaned, whole pair kept",
                  ms(clean_y[0]-x.clicks[2]) if len(clean_y)>=3 else "-",
                  ms(y.t-clean_x[2]) if len(clean_x)>=3 else "-",int(not share))
            for z,clean in [(x,clean_x),(y,clean_y)]:
                if clean and z.t != clean[0]:
                    print("  shifted line, intervening/tied",z.line,
                          [r.line for r in rows if r.block==z.block and z.t < r.t <= clean[0]])
    print("common targets and same three lags",len(bundles[0].keys() & bundles[1].keys()),
          sum(v == bundles[1].get(k) for k,v in bundles[0].items()))


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
