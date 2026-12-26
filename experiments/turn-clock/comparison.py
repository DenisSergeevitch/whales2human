"""Final descriptive comparison. Keep all eligible starts, regardless of what came next."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Inputs, FORK, S, MS, assemble
from score import fmt
import check


@dataclass(frozen=True)
class Point:
    x: object
    number: int
    seen: bool
    age: int
    count: int
    gap: int
    first: bool
    early: bool
    fast: bool
    anytime: bool
    anyearly: bool
    anyfast: bool


def points(d, rows):
    grouped = defaultdict(list)
    times = Counter((r.tag,r.t) for r in rows)
    for r in sorted(rows, key=lambda r: (r.t,r.line)):
        if r.tag in FORK:
            grouped[r.block].append(r)
    for block in grouped.values():
        local = Counter(r.t for r in block)
        for i,x in enumerate(block):
            on,off = d.spans[x.tag]
            t = x.t
            if not (on <= t-7*S and t+4*S < off and times[x.tag,t]==1):
                continue
            if x.slot==1 or len(x.clicks)<3:
                continue
            prior = block[:i]
            last = {u.slot:u for u in prior if u.slot!=x.slot and u.t>t-7*S}
            if 1 not in last or len(last)>2 or any(local[z.t]>1 for z in last.values()):
                continue
            b = last[1]
            past = [v for v in b.clicks if v<t]
            after = [z for z in block[i+1:] if z.t<=t+4*S]
            first = bool(after and after[0].slot==1 and local[after[0].t]==1)
            hits = [u.t for u in after if u.slot==1]
            early = bool(hits and hits[0]<x.clicks[2])
            fast = bool(hits and hits[0]<t+500*MS)
            yield Point(x,len(last),any(r.slot==x.slot for r in prior),
                        t-b.t,len(past),t-past[-1],first,first and early,
                        first and fast,bool(hits),early,fast)


def show(name, rows):
    print(name,"recent alternatives, N, first, before X3, before 500 ms, same three allowing interveners")
    for tags in [*[set([tag]) for tag in sorted(FORK)], {"sw078a","sw085a"}]:
        for n in (1,2):
            seq = [r for r in rows if r.x.tag in tags and r.number==n]
            print("+".join(sorted(tags)), n,len(seq),
                  *[sum(getattr(r,f) for r in seq) for f in
                    ("first","early","fast","anytime","anyearly","anyfast")])
    print("matching: same block, full, matched N, first among these, uses, unique, day contrast")
    for local in (True,False):
        for full in (False,True):
            by_tag = defaultdict(list)
            uses = []
            wins = 0
            for c in rows:
                if c.number!=2:
                    continue
                refs = [r for r in rows if r.number==1 and r.x.tag==c.x.tag
                        and (not local or c.x.block==r.x.block)
                        and abs(c.age-r.age)<=250*MS
                        and (not full or (c.count==r.count and abs(c.gap-r.gap)<=100*MS))]
                if refs:
                    uses.extend(refs)
                    wins += c.first
                    by_tag[c.x.tag].append(c.early-mean(Q(r.early) for r in refs))
            effect = fmt(mean(mean(v) for v in by_tag.values())) if by_tag else "-"
            print(int(local),int(full),sum(map(len,by_tag.values())),wins,len(uses),len(set(uses)),effect)


def reuse(rows, source):
    # Inspected after scoring. Several cues can credit a single wearer start.
    unique = {}
    for n in (1,2):
        eligible = [r for r in rows if r.number==n and r.x.tag in {"sw078a","sw085a"}]
        first, credited = set(), []
        for p in eligible:
            if not p.anytime:
                continue
            x = p.x
            later = sorted((r for r in source if r.block==x.block and x.t<r.t<=x.t+4*S),
                           key=lambda r:(r.t,r.line))
            y = next(r for r in later if r.slot==1)
            credited.append(y.line)
            if p.first:
                first.add(y.line)
            if n==2:
                print("  cue first-wearer lag via", x.line,y.line,(y.t-x.t)/S,
                      [r.line for r in later if r.t<y.t])
        unique[n] = set(credited)
        print(n, "first distinct, all credits, all distinct",len(first),len(credited),len(unique[n]))
    print("same returns in both groups",len(unique[1] & unique[2]))


def confirm(root, name, rows):
    # Separate parser, build rosters by scanning backward and outcomes by scanning forward.
    a,b,_,bounds = check.inputs(root)
    raw = sorted(r for r in check.calls(a if name=="S19A" else b) if r.tag in FORK)
    index = {p.x.line:p for p in rows}
    mult = Counter((r.tag,r.time) for r in raw)
    for x in raw:
        left,right = bounds[x.tag]
        t = x.time
        if (mult[x.tag,t]!=1 or t-7<left or t+4>=right or x.who==1 or len(x.ticks)<3):
            continue
        local = [r for r in raw if r.block==x.block]
        prior = {}
        for r in reversed(local):
            if t-7<r.time<t and r.who!=x.who:
                prior.setdefault(r.who,r)
        if 1 not in prior or len(prior)>2:
            continue
        if any(sum(r.time==u.time for r in local)>1 for u in prior.values()):
            continue
        p = index.pop(x.line)
        assert p.number==len(prior)
        after = [r for r in local if t<r.time<=t+4]
        response = next((r for r in after if r.who==1),None)
        assert p.anytime == bool(response)
        assert p.first == bool(response and sum(r.time<=response.time for r in after)==1)
        assert p.early == bool(p.first and response.time<x.ticks[2])
        assert p.anyearly == bool(response and response.time<x.ticks[2])
        assert p.fast == bool(p.first and response.time<t+Q(1,2))
        assert p.anyfast == bool(response and response.time<t+Q(1,2))
    assert not index
    print("verified one- and two-candidate opportunities and outcomes",len(rows))


def run(root):
    d = Inputs(root)
    for name, source in [("S19A",d.a),("S01",d.b)]:
        rows = list(points(d,source))
        expected = {(c.x, c.target==("R" if c.r.slot==1 else "O")) for c in assemble(d,source)
                    if c.x.tag in FORK and len(c.x.clicks)>=3 and 1 in (c.r.slot,c.o.slot)}
        assert expected == {(r.x,r.first) for r in rows if r.number==2}
        confirm(root,name,rows)
        show(name,rows)
        reuse(rows,source)
        show(name+" seen before",[r for r in rows if r.seen])


if __name__=="__main__":
    run(Path(sys.argv[1]))
