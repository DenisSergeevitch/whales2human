"""Study support for an overlap comparison without using the next role."""
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

r=runpy.run_path(str(Path(__file__).with_name('replay.py')))


@dataclass(frozen=True)
class Opening:
    tag: str
    rec: str
    line: int
    t: D
    start: D     # C onset relative to the W onset
    end: D       # W final click relative to its onset


def eligible(folder,script):
    api,rows=r['read'](folder,script)
    study=api.Study([c for c in rows if c.tag in r['ORDER'][3:]])
    joined=[k for k in study.cases if k.cue]
    assert len(joined)==249
    single=[]
    used=set()
    for k in joined:
        w=k.pair[0]
        cs=[c for c in k.home.between(k.t+api.MS10,k.t+1) if c.focal==0]
        if len(cs)!=1:
            continue
        c=cs[0]
        assert len(w.clicks)<41
        assert w.t==k.t and not api.is_copy(c,w,w.t+1)
        assert w.line not in used and c.line not in used
        used.update((w.line,c.line))
        single.append(Opening(w.tag,w.rec,w.line,w.t,c.t-w.t,w.clicks[-1]-w.t))
    return single


def capacity(a,b,tol,rec,ends):
    # Edges always join opposite orderings of W's final click and C's start.
    adj={u:[v for v in b if u.tag==v.tag and (not rec or u.rec==v.rec)
            and abs(u.start-v.start)<=tol and
            (not ends or abs(u.end-v.end)<=tol)] for u in a}
    match={}
    def augment(u,seen):
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                if v not in match or augment(match[v],seen):
                    match[v]=u
                    return True
        return False
    for u in a:
        augment(u,set())
    # Check an independent upper certificate. Alternate from unmatched
    # left nodes. Take the unreached left and the reached right nodes.
    left=set(a)-set(match.values())
    right=set()
    todo=list(left)
    while todo:
        u=todo.pop()
        for v in adj[u]:
            if v not in right:
                right.add(v)
                w=match[v]
                if w not in left:
                    left.add(w)
                    todo.append(w)
    assert all(v in adj[u] for v,u in match.items())
    assert len(set(match.values()))==len(match)
    cover=(set(a)-left)|right
    assert all(u in cover or v in cover for u in a for v in adj[u])
    assert len(cover)==len(match)
    # With same-date (same-recording) edges every nonempty date
    # (recording) contributes to every maximum matching.
    dates={u.tag for u in a if adj[u]}
    assert dates=={u.tag for u in match.values()}
    if rec:
        records={(u.tag,u.rec) for u in a if adj[u]}
        assert records=={(u.tag,u.rec) for u in match.values()}
        return f'{len(match)}/{len(dates)}/{len(records)}'
    return f'{len(match)}/{len(dates)}'



def run(folder,script):
    single=eligible(folder,script)
    print('joined 249 single_C',len(single),'equal',sum(u.start==u.end for u in single))
    for complete in (0,1):
        for margin in (D(0),D('.010')):
            chosen=[u for u in single if (not complete or u.end<=1)
                    and u.start!=u.end and abs(u.end-u.start)>=margin]
            a=[u for u in chosen if u.end>u.start]
            b=[u for u in chosen if u.end<u.start]
            print('W_ended',complete,'margin',margin,'overlap',len(a),'gap',len(b))
            print('ms date_C rec_C date_both rec_both')
            for ms in (0,10,25,50,100,250,1000):
                vals=[capacity(a,b,D(ms)/1000,rec,ends)
                      for ends in (0,1) for rec in (0,1)]
                print(ms,*vals)
            for rec in (0,1):
                # Exact bottleneck for one pair, in seconds. No rounding.
                edges=[(abs(u.start-v.start),abs(u.end-v.end)) for u in a for v in b
                       if u.tag==v.tag and (not rec or u.rec==v.rec)]
                print('same_recording',rec,'first_C_s',min(i for i,j in edges),
                      'first_both_s',min(max(i,j) for i,j in edges))
    chosen=[u for u in single if u.end<=1 and abs(u.end-u.start)>=D('.010')]
    a=[u for u in chosen if u.end>u.start]
    b=[u for u in chosen if u.end<u.start]
    print('W ended, 10 ms margin, same recording, one pair, both coordinates')
    print('minimum_spacing_s tolerance_s W_lines actual_spacing_s')
    for gap in (0,16,31):
        dist,u,v=min((max(abs(u.start-v.start),abs(u.end-v.end)),u.line,v.line)
                     for u in a for v in b if u.tag==v.tag and u.rec==v.rec
                     and abs(u.t-v.t)>gap)
        t={k.line:k.t for k in chosen}
        print(gap,dist,u,v,abs(t[u]-t[v]))


if __name__=='__main__':
    run(*sys.argv[1:])
