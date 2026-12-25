"""T02 past-context diagnostic. Reference is not verified identity or live clock."""
import argparse
import bisect
import csv
import hashlib
import importlib.util
import statistics as S
import sys
from collections import Counter, defaultdict
from pathlib import Path

REF_SHA = "db8371e9ab05dda7632658204a4132b29f73961ee086dac5140a59dd02f181f0"

def load_ref(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=REF_SHA:
        raise ValueError("Unexpected #1175 scorer")
    spec=importlib.util.spec_from_file_location("ref1175",path)
    ref=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ref
    spec.loader.exec_module(ref)
    return ref

def prior_windows(rows):
    by=defaultdict(list); windows=defaultdict(list)
    for r in rows.values():by[r.rec].append(r)
    for rec,v in by.items():
        v.sort(key=lambda r:(r.time,r.row))
        for i in range(4,len(v)):
            w=tuple(v[i-4:i+1]);g=[b.time-a.time for a,b in zip(w,w[1:])]
            if min(g)<=0 or max(g)>12 or g[-1]<=.020:continue
            windows[rec[:6]].append(w)
    return windows

def raw_pairs(a,b,remove_center):
    b=sorted(b,key=lambda w:w[1].time-w[0].time)
    keys=[w[1].time-w[0].time for w in b];out=[]
    for x in a:
        k=x[1].time-x[0].time
        for y in b[bisect.bisect_left(keys,k-.020000001):bisect.bisect_right(keys,k+.020000001)]:
            offsets=[v.time-u.time for u,v in zip(x,y)]
            mid=S.median(offsets[:4])
            checked=offsets[:4] if remove_center else offsets
            if max(abs(o-mid) for o in checked)<=.010:
                out.append((x[-1].row,y[-1].row,mid))
    return out

def unique(raw):
    a=Counter(x for x,y,_ in raw);b=Counter(y for x,y,_ in raw)
    return {(x,y):delta for x,y,delta in raw if a[x]==b[y]==1}

def compute(windows,ref,remove_center):
    links={}; decoys={}; reports={}
    for p,(d,alts) in ref.DAYS.items():
        a=windows[p]; b=[w for t in alts for w in windows[t]]
        other=[w for t,dd in ref.TAGS.items() if dd!=d for w in windows[t]]
        raw=raw_pairs(a,b,remove_center); ctrl=raw_pairs(a,other,remove_center)
        m=unique(raw); z=unique(ctrl);links.update(m);decoys.update(z)
        reports[d]=(len(a),len(b),len(raw),len(m),len({x for x,y,_ in raw})-len(m),
                    len(a)-len({x for x,y,_ in raw}),len(other),len(ctrl),len(z))
    return links,decoys,reports

def score(ref,rows,windows,links,decoys,reports,reference,reference225):
    date=lambda pair:ref.TAGS[rows[pair[0]].tag]
    available={w[-1].row for v in windows.values() for w in v}
    old=set(reference);new=set(links);shared=old&new;elig={p for p in old if set(p)<=available}
    mp=dict(new);changed={p for p in old if p[0] in mp and mp[p[0]]!=p[1]}
    cnt=Counter(ref.score_pair(rows[a],rows[b]) for a,b in new)
    largest=max(ref.DAYS.values(),key=lambda d:sum(date(p)==d[0] for p in old))[0]
    for d,stats in sorted(reports.items()):
        filt=lambda ps:sum(date(p)==d for p in ps)
        print("DATE",d,"prim alt raw unique ambiguous unmatched ctrl_centers ctrl_raw ctrl_unique",*stats,
              "ref",filt(old),"eligible",filt(elig),"retained",filt(shared),
              "different",filt(changed),"new_only",filt(new-old))
    n=sum(v[0]*v[1] for v in reports.values()); c=sum(v[0]*v[6] for v in reports.values())
    nr=sum(v[2] for v in reports.values()); cr=sum(v[7] for v in reports.values())
    specific=nr>0 and n>0 and c>0 and cr*n*10<=nr*c
    counts=Counter(date(p) for p in old); hit=Counter(date(p) for p in shared)
    adequate=len(old)>=20 and sum(v>=5 for v in counts.values())>=2
    gate=(adequate and len(shared)>=.8*len(old) and
          all(hit[d]>=.8*v for d,v in counts.items() if v>=5) and
          specific and len(changed)<=.05*len(old))
    print("SCORE","links",len(new),"raw",nr,"comparisons",n,"decoys",len(decoys),"control raw",cr,
          "control comparisons",c,"specificity",specific,"class",dict(cnt))
    print("REFERENCE", "retained",len(shared),"of",len(old),"eligible",len(elig),
          "overlap frozen225",len(new&set(reference225)),"new_only",len(new-old),
          "different",len(changed),"omitting",largest,sum(date(p)!=largest for p in shared),
          "of",sum(date(p)!=largest for p in old),"primary gates",gate,"adequate",adequate)
    print("MISSED EXAMPLES",[(p,p in elig) for p in sorted(old-new)[:5]])
    print("CONFLICT EXAMPLES",[(p,mp[p[0]]) for p in sorted(changed)[:5]])
    print("NEW EXAMPLES",sorted(new-old)[:5])
    return gate

def parent_coverage(ref,rows,links,events):
    mp=dict((a,b) for a,b in links);by=defaultdict(Counter)
    details=[]
    for e in events:
        c=by[e.day];c["cases"]+=1
        ids=[h.row for h in (*e.history,e.cue,e.target)]
        alt=[mp.get(x) for x in ids]
        c["cue_link"]+=alt[3]!=None
        if not all(j is not None and rows[j].span is not None for j in alt[:4]):continue
        if len({rows[j].rec for j in alt[:4]})!=1:continue
        c["four_inputs"]+=1
        offset=links[ids[3],alt[3]]
        issue=rows[ids[3]].time+rows[ids[3]].span
        last=max(rows[j].time+rows[j].span-offset for j in alt[:4])
        first=rows[alt[3]].time-offset
        for name,margin in (("strict",-.010),("zero",0.),("loose",.010)):
            c["prefix_"+name]+=last<=issue+margin
            c["onset_"+name]+=first<=issue+margin
        five=alt[4] is not None and rows[alt[4]].span is not None and rows[alt[4]].rec==rows[alt[3]].rec
        classes=None
        if five:
            c["five"]+=1
            v=[rows[x].span for x in ids];w=[rows[x].span for x in alt]
            a,b=ref.category(v[2],v[3]),ref.category(v[1],v[4])
            x,y=ref.category(w[2],w[3]),ref.category(w[1],w[4])
            classes=(a,x,b,y);c["both_agree"]+=a==x and b==y
        details.append((e.day,ids,alt,(last-issue)*1000,(first-issue)*1000,bool(five),classes))
    for d,c in sorted(by.items()):print("PARENT_DATE",d,dict(c))
    print("PARENT_TOTAL",dict(sum(by.values(),Counter())))
    for e in details:print("PARENT_INPUT",e)
    return details

def run(args):
    ref=load_ref(args.reference); rows,centered,_=ref.inventory(args.source)
    reference225,dec,_r,_=ref.matches(centered)
    reference227,dec2,_r,_=ref.matches(centered,True)
    assert len(reference225)==225 and len(reference227)==227 and not dec and not dec2
    assert sum(ref.score_pair(rows[a],rows[b])=="agrees" for a,b in reference225)==221
    assert sum(ref.score_pair(rows[a],rows[b])=="agrees" for a,b in reference227)==222
    print("REFERENCE CHECK",len(reference225),len(reference227))
    windows=prior_windows(rows)
    events=ref.load_parent(args.parent,args.source)
    detail=[];judge={}
    for name,remove in [("center",False),("four_prior",True)]:
        print("MODE",name)
        links,decoys,reports=compute(windows,ref,remove)
        judge[name]=score(ref,rows,windows,links,decoys,reports,reference227,reference225)
        parent_coverage(ref,rows,links,events)
        for group,items in [("same",links),("control",decoys)]:
            for (a,b),offset in sorted(items.items()):
                detail.append((name,group,a,b,offset,ref.score_pair(rows[a],rows[b]) if group=="same" else ""))
    print("PRIMARY VERDICT", "CONDITIONAL RECOVERY" if judge["center"] else "FAILED CONTEXT RECOVERY")
    with args.details.open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["mode","kind","primary","alternate","offset","class"]);w.writerows(detail)

def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("source","reference","parent","details"):p.add_argument("--"+name,type=Path,required=True)
    return p.parse_args()
if __name__=="__main__":run(arguments())
