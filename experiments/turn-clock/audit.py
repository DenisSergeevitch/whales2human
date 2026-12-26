"""T-3212. Boundaries, cross implementation checks and post hoc switch comparisons."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from panel import Inputs, S, FORK, assemble, stage
from score import fmt


def verify(a, b):
    alias = {"usable":"ok", "started":"late", "template":"prior"}
    bank = {check.key(v): v for v in b}
    assert len(bank) == len(a) == len(b)
    for c in a:
        key = c.x.tag, tuple((Q(z.t,S), z.slot) for z in c.triple)
        v = bank.pop(key)
        assert c.day == v.day
        assert c.target == ("none" if v.outcome == "absent" else v.outcome)
        assert Q(c.gap, S) == (v.lag if v.lag is not None else 4)
        for k in (3, 5):
            r, pick = check.choose(v, k)
            assert (alias.get(r,r), pick) == stage(c,k)
    assert not bank
    print("exact roster, delay, target and both stages verified", len(a))


def scores(label, cases):
    def hit(rule):
        return sum(rule(c) == c.target for c in cases)

    print(label, len(cases), *[sum(c.target==s for c in cases) for s in ("R","O")],
          hit(lambda c: "O" if c.counts[1] > c.counts[0] else "R"),
          hit(lambda c: c.follower))
    for k in (3,5):
        avail = [c for c in cases if stage(c,k)[0] == "ok"]
        print(" ", k, len(avail), hit(lambda c: stage(c,k)[1]),
              hit(lambda c: "O" if stage(c,k)[0]=="ok" else "R"),
              sum(c.target=="R" for c in cases)+sum(c.target=="O" for c in avail))


def placement(label, turns, k):
    base = sum(c.target == "R" for c in turns)
    model = sum(c.target == stage(c,k)[1] for c in turns)
    for key, func in [("day", lambda c: c.day), ("block", lambda c:c.x.block),
                      ("triple",lambda c:(c.x.block, c.x.slot,c.r.slot,c.o.slot))]:
        cells = defaultdict(list)
        for c in turns:
            status, pick = stage(c,k)
            if status == "ok":
                cells[func(c)].append((int(pick=="O"), int(c.target=="O")-int(c.target=="R")))
        move, matter, change = 0, 0, Q()
        for group in cells.values():
            picks, gains = zip(*group)
            n, m = len(picks), sum(picks)
            if 0 < m < n:
                move += n
                if len(set(gains))>1:
                    matter += n
            expected = Q(m*sum(gains),n)
            assert expected == mean(Q(sum(v*gains[(j+s)%n] for j,v in enumerate(picks)))
                                    for s in range(n))
            change += expected
        print(label,k,key,len(cells),move,matter,base,model,fmt(base+change),fmt(model-base-change))


def order(d, turns):
    by_block = defaultdict(list)
    for r in sorted(d.a, key=lambda r:(r.t,r.line)):
        by_block[r.block].append(r)

    def consecutive(c):
        group = by_block[c.x.block]
        i = group.index(c.x)
        return group[i-2:i] == [c.o,c.r]

    print("history N R O activity previous-follower, then k usable revised always-switch ceiling-hits")
    for name, subset in [("all",turns), ("two-each",[c for c in turns if min(c.counts)>=2]),
                         ("March2",[c for c in turns if c.day=="02-03-2015"]),
                         ("other",[c for c in turns if c.day!="02-03-2015"]),
                         ("FORK",[c for c in turns if c.x.tag in FORK])]:
        scores(name, subset)
        for flag in (True, False):
            scores(name+("-ORX" if flag else "-other"),[c for c in subset if consecutive(c)==flag])
    for day in sorted({c.day for c in turns}):
        scores(day,[c for c in turns if c.day==day])
    for tag in sorted(FORK):
        subset = [c for c in turns if c.x.tag == tag]
        print(tag, "wearer position vs target")
        for slot in ("X","R","O","-"):
            rows = [c for c in subset if next((s for s,z in zip("XRO",c.triple)
                    if z.slot == 1), "-") == slot]
            print(slot, len(rows), sorted(Counter(c.target for c in rows).items()))
            if slot in ("R","O"):
                for k in (3,5):
                    pred = [c for c in rows if stage(c,k)[1] == slot]
                    print(k, "calls assigned to wearer, right",len(pred),
                          sum(c.target == slot for c in pred))


def boundary(root, d, a, b):
    # Rebuild the parent eligibility and comparison sets, then change labels only.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"third-phase"))
    from importlib.util import spec_from_file_location, module_from_spec
    spec = spec_from_file_location("parent_score", Path(sys.path[0])/"score.py")
    parent = module_from_spec(spec)
    sys.modules[spec.name] = parent
    spec.loader.exec_module(parent)
    data = parent.Data(root)
    rows = parent.pairs(data.entries())
    print("parent cases, matched cases, matched controls",len(rows),
          sum(bool(rr) for _,rr in rows),sum(len(rr) for _,rr in rows))
    earlier = {z.line:z for z in d.a}
    dialogue = {z.line:z for z in d.b}
    for i, left, right in [(859,867,870),(860,868,871)]:
        x, y, z = earlier[i],dialogue[left],dialogue[right]
        assert x.slot == y.slot == z.slot and x.tag == y.tag == z.tag
        print(i,left,right,"clicks",len(x.clicks),len(y.clicks),len(z.clicks),
              "max us",float(Q(max(abs(p-q) for p,q in
                                   zip(x.clicks, y.clicks+z.clicks, strict=True))*10**6,S)))
    for c, _ in rows:
        key = earlier[c.x.line].key
        for label, source in [("S19A",a),("S01",b)]:
            hits = [r for r in source if r.x.key == key]
            if not hits:
                print(label,c.x.line,"no eligible match")
                continue
            r, = hits
            print(label,r.x.line,r.x.tag,"slots",*(z.slot for z in r.triple),
                  "fresh",int(r.fresh),"next",r.target,
                  fmt(Q(r.gap,S)) if r.target!="none" else "-",
                  "issue-seconds and forecasts",
                  *[(fmt(Q(r.x.clicks[k-1]-r.x.t,S)+Q(1,10)), *stage(r,k))
                    if len(r.x.clicks)>=k else "-" for k in (3,5)])

    def s01(c):
        key = earlier[c.x.line].key
        links = [r for r in d.b if r.key == key]
        if len(links) != 1:
            print("unlinked", c.x.line)
            return None, None
        x, = links
        group = [r for r in d.b if r.block == x.block]
        after = [r for r in group if x.t < r.t <= x.t+4*S]
        first = min((r.t for r in after if r.slot == 1), default=None)
        if first is not None:
            return 1, int(sum(r.t <= first for r in after) == 1)
        if any(x.t+4*S < r.t <= x.t+34*S for r in group):
            return 0, 0
        return None, None

    for name, func in [("S19A", lambda c:(data.value(c,"Y"), data.value(c,"Z"))),
                       ("S01", s01)]:
        effects = {}
        for c, rr in rows:
            if rr:
                x, ctrl = func(c), [func(r) for r in rr]
                print(name,c.b.tag,"entry Y Z",x,"control Y Z",ctrl)
                known = [r for r in ctrl if r[0] is not None]
                effects[c.b.tag] = [v-mean(map(Q,vs)) for v,vs in zip(x,zip(*known))]
        for label, keep in [("all",set(effects)), ("FORK",FORK)]:
            print(name,label,"parent matched Y Z",
                  *[fmt(mean(v)) for v in zip(*(x for t,x in effects.items() if t in keep))])


def run(root):
    d = Inputs(root)
    a,b,singles = [assemble(d, seq) for seq in (d.a,d.b,d.no_one)]
    maor, cet, dates, spans = check.inputs(root)
    for rows, source, drop in [(a,maor,False), (b,cet,False), (singles,cet,True)]:
        verify(rows, list(check.trials(list(check.calls(source,drop)), dates, spans)))
    boundary(root,d,a,b)
    order(d,a)
    print("name k grouping cells movable consequential base model expected excess")
    for label, sub in [("S19A",a),("S01",b),("two-each",[c for c in a if min(c.counts)>=2]),
                       ("FORK",[c for c in a if c.x.tag in FORK])]:
        for k in (3,5):
            placement(label,sub,k)


if __name__=="__main__":
    run(Path(sys.argv[1]))
