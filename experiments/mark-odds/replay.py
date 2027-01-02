"""Conditional mark scores on finished annotations in earlier-date training order."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from math import fsum,log,log1p
from pathlib import Path
import sys

SOURCE='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
READER='fd3d285f5c71c84e951797786c40df54595b5f83b3fb886c01f75354d6808333'
ORDER='sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw115b sw134a'.split()
STEP=D('.25')


@dataclass
class Mark:
    tag:str
    rec:str
    anchor:int
    line:int
    join:int
    y:int
    visible:bool
    disputed:bool
    elapsed:D
    tracks:tuple


def read(folder,script):
    if sha256(Path(script).read_bytes()).hexdigest()!=READER:
        raise ValueError('Check the T-1806 reader')
    if sha256((Path(folder)/'retagged.csv').read_bytes()).hexdigest()!=SOURCE:
        raise ValueError('Check the S19A source')
    spec=spec_from_file_location('after',script)
    api=module_from_spec(spec)
    spec.loader.exec_module(api)
    assert api.FIRST==ORDER
    api.censor(True)
    rows,_=api.read_s19a(Path(folder))
    assert all(r.focal in (0,1) for r in rows if r.tag in ORDER)
    return api,rows


def collect(api,rows,tag):
    """A fulfilled day's training tables and separate unscreened test anchors."""
    groups=defaultdict(list)
    for c in rows:
        if c.tag==tag:
            groups[c.rec].append(c)
    recs=[api.Recording(v) for _,v in sorted(groups.items())]
    # Only this day's completed data enter the dispute screen. Use the
    # result for later training and the retrospective deletion check.
    api.mark_disputed([r for r in rows if r.date==tag[2:5]])
    past=[k for rec in recs for k in api.anchors(rec,Counter())]
    codas=[r for rec in recs for r in rec.codas]
    flags={r.line for r in codas if r.disputed}
    for c in codas:
        c.disputed=False
    tally=Counter()
    anchors=[k for rec in recs for k in api.anchors(rec,tally)]
    for c in codas:
        c.disputed=c.line in flags
    assert sum(tally.values())+len(anchors)==sum(c.focal==1 for c in codas)
    # The parent attaches a future row to each eligible decision.
    # Collapse by next row using only the opening's time and line.
    kept={}
    for k in anchors:
        if k.next is None:
            continue
        assert k.y in (0,1)
        j=k.next.line
        if j not in kept or (k.t,k.line)>(kept[j].t,kept[j].line):
            kept[j]=k
    events=[]
    for k in sorted(kept.values(),key=lambda v:(v.rec,v.next.t,v.next.line)):
        now=k.t+1
        w=k.pair[0]
        visible=w.clicks[2]<=now
        if k.cue:
            c=next(x for x in k.home.between(k.t+api.MS10,now)
                   if x.focal==0 and not api.is_copy(x,w,now))
            visible=visible and c.clicks[2]<=now
        tracks=[]
        for voice in k.home.voices.values():
            last=next((x for x in reversed(voice) if x.t<=now),None)
            if last and now-last.t<=30:
                tracks.append((1-last.focal,now-last.t,last.prev))
        assert len(k.run)==len(tracks)
        events.append(Mark(tag,k.rec,k.line,k.next.line,k.cue,k.y,visible,
                           w.disputed,k.next.t-now,tuple(tracks)))
    missing=sum(k.next is None for k in anchors)
    lost=len(anchors)-missing-len(kept)
    ties=sum(len(k.home.between(k.next.t,k.next.t))>1 for k in kept.values())
    roster=[len(codas),sum(c.focal==1 for c in codas),sum(tally.values()),
            len(anchors),missing,lost,len(kept),ties]
    return codas,past,events,roster


def dates(folder,script):
    api,rows=read(folder,script)
    return api,{t:collect(api,rows,t) for t in ORDER}


def train(api,days,omit=None,fixed=False):
    previous=[]
    cases=[]
    out=[]
    for tag in ORDER:
        if tag==omit:
            continue
        rows,keys,marks,_=days[tag]
        if tag in ORDER[3:]:
            clock=api.Clocks(previous,cases)
            out.extend((m,clock) for m in marks)
        if not fixed or tag in ORDER[:3]:
            previous.extend(rows)
            cases.extend(keys)
    assert len({r.line for r,_ in out})==len(out)
    return out


def raw_rates(m,clock,when):
    rates=[0.,clock.newcomer]
    for side,age,prev in m.tracks:
        b=min(int((age+when)/STEP),120)
        rates[side]+=clock.curve(side,prev,None)[b]
    return tuple(rates)


def pieces(m,clock,radius):
    if not radius:
        return [raw_rates(m,clock,m.elapsed)]
    lo=max(D(0),m.elapsed-radius)
    hi=min(D(15),m.elapsed+radius)
    # Curves are right-continuous. Include the final right value when
    # there is a change exactly at hi and the interior limit otherwise.
    cuts={lo,hi}
    for _,age,_ in m.tracks:
        j=int((age+lo)/STEP)+1
        while j<=120 and j*STEP-age<=hi:
            cuts.add(j*STEP-age)
            j+=1
    return [raw_rates(m,clock,t) for t in sorted(cuts)]


def chance(a,b,K=1,slack=0):
    return max(0.,b/(b+K*a)-slack)


def step(y,p,reverse=False):
    return (y*log(2)-log1p(p) if reverse else
            -y*log(2)-log1p(-p/2))


def detail(pairs,K=1,slack=0,add=.01,radius=D(0),screen=None):
    rows=[]
    zero=[0,0,0,0]
    for m,clock in pairs:
        if (screen=='three' and not m.visible) or (screen=='clean' and m.disputed):
            continue
        rates=[(a+add,b+add) for a,b in pieces(m,clock,radius)]
        (a,b)=rates[0]
        if a+b==0:
            zero[0]+=1
            continue
        zero[1]+=int(a==0)
        zero[2]+=int(b==0)
        zero[3]+=int((a,b)[m.y]==0)
        p=min(chance(w,c,K,slack) for w,c in rates)
        rows.append((m,p))
    return rows,zero


if __name__=='__main__':
    api,days=dates(*sys.argv[1:])
    print('tag valid W screened anchors censored duplicate unique ties')
    for t in ORDER:
        print(t,*days[t][-1])
    events=train(api,days)
    for cue in (1,0):
        group=[v for v in events if v[0].join==cue]
        a,_=detail(group)
        print(cue,len(a),sum(m.y for m,p in a),fsum(p for m,p in a),fsum(step(m.y,p) for m,p in a))
