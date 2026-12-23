"""Audit agreement of first-five span across onset-only candidate views."""
import argparse, bisect, collections as C, csv, hashlib, importlib.util
import math, statistics as S, sys
from itertools import accumulate
from pathlib import Path
from dataclasses import dataclass

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SCORER_SHA = "5bc8433d073521173f62cb4d41f9a700155a0d9537ab3c3da41bb12033c7e015"
DAYS = {
    "sw106a": ("2014-04-16", ["sw106b"]),
    "sw114a": ("2014-04-24", ["sw114b"]),
    "sw119a": ("2014-04-29", ["sw119b"]),
    "sw061b": ("2015-03-02", []),
    "sw078a": ("2015-03-19", ["sw078b", "sw078c"]),
    "sw085a": ("2015-03-26", []),
    "sw090a": ("2015-03-31", ["sw090b"]),
}
TAGS = {t:d for p,(d,alts) in DAYS.items() for t in [p,*alts]}

@dataclass(frozen=True)
class Mark:
    row: int
    rec: str
    time: float
    n: int | None
    role: int | None
    span: float | None
    @property
    def tag(self): return self.rec[:6]

def as_int(x):
    try: return int(x)
    except (TypeError, ValueError): return None

def inventory(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=SHA:
        raise ValueError("S01 release mismatch")
    rows = {}; groups = C.defaultdict(list); cnt = C.Counter()
    with open(path, newline="", encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            rec=r["REC"]
            if rec[:6] not in TAGS:continue
            cnt["scope_rows"]+=1
            try: t=float(r["TsTo"])
            except (TypeError, ValueError): cnt["bad_onsets"]+=1;continue
            if not math.isfinite(t):cnt["bad_onsets"]+=1;continue
            n=as_int(r["nClicks"]);role=as_int(r["Whale"]);span=None
            if n is not None and n>=5:
                try:
                    gaps=[float(r[f"ICI{k}"]) for k in range(1,5)]
                    if all(math.isfinite(g) and g>0 for g in gaps):span=sum(gaps)
                except (KeyError,ValueError,TypeError):pass
            m=Mark(i,rec,t,n,role,span);rows[i]=m;groups[rec].append(m)
    windows=C.defaultdict(list)
    for rec,v in groups.items():
        v.sort(key=lambda m:(m.time,m.row))
        for i in range(2,len(v)-2):
            five=v[i-2:i+3];g=[b.time-a.time for a,b in zip(five,five[1:])]
            cnt["five_row_windows"]+=1
            if min(g)<=0 or max(g)>12 or min(g[1:3])<=.020:
                cnt["window_gated"]+=1;continue
            windows[rec[:6]].append(tuple(five))
    return rows,windows,cnt

def pairs(left,right,flanks_only=False):
    """Use a necessary 20-ms index bound; original center constraint by default."""
    # The post-score variant indexes by two flanks, not the tested opening.
    anchor=1 if flanks_only else 2
    right=sorted(right,key=lambda w:w[0].time-w[anchor].time)
    keys=[w[0].time-w[anchor].time for w in right];out=[]
    for a in left:
        k=a[0].time-a[anchor].time
        for b in right[bisect.bisect_left(keys,k-.020000001):bisect.bisect_right(keys,k+.020000001)]:
            offsets=[y.time-x.time for x,y in zip(a,b)]
            mid=S.median(offsets[:2]+offsets[3:])
            if max(abs(x-mid) for x in (offsets[:2]+offsets[3:] if flanks_only else offsets))<=.010:
                out.append((a[2].row,b[2].row))
    return out

def unique_links(raw):
    a=C.Counter(x for x,y in raw);b=C.Counter(y for x,y in raw)
    return [(x,y) for x,y in raw if a[x]==b[y]==1]

def matches(windows,flanks_only=False):
    links=[]; decoys=[]; same_n=control_n=ns=nc=0; report=[]
    for p,(day,alts) in DAYS.items():
        a=windows[p]
        b=[w for t in alts for w in windows[t]]
        other=[w for t,d in TAGS.items() if d!=day for w in windows[t]]
        raw=pairs(a,b,flanks_only);ctrl=pairs(a,other,flanks_only)
        good=unique_links(raw);cgood=unique_links(ctrl);links+=good;decoys+=cgood
        same_n+=len(a)*len(b);control_n+=len(a)*len(other);ns+=len(raw);nc+=len(ctrl)
        report.append(dict(date=day,primary=p,centers=len(a),alt_centers=len(b),same_candidates=len(raw),unique=len(good),ambiguous_centers=len({x for x,y in raw})-len(good),unmatched_centers=len(a)-len({x for x,y in raw}),control_centers=len(other),control_candidates=len(ctrl),control_unique=len(cgood)))
    return sorted(links),sorted(decoys),report,(ns,same_n,nc,control_n)

def score_pair(a,b):
    if a.span is None and b.span is None:return "neither_valid"
    if a.span is None or b.span is None:return "one_invalid"
    return "agrees" if max(a.span,b.span)<=1.05*min(a.span,b.span) else "numeric_disagreement"

def category(first,last):
    return "slower" if last>1.05*first else "faster" if first>1.05*last else "unchanged"

def load_parent(path,source):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=SCORER_SHA:raise ValueError("parent mismatch")
    spec=importlib.util.spec_from_file_location("tempo_pr9",path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    groups,_,claims=m.load(Path(source));events,*_=m.select(groups,m.disputed_rows(claims))
    assert len(events)==54
    return events

def analyze(path,parent,details,flanks_only=False):
    rows,windows,counts=inventory(path); links,decoys,match_report,control=matches(windows,flanks_only)
    if flanks_only:
        print("POST-SCORE SENSITIVITY: four-flank residuals only; frozen window gates retained")
        primary=set(matches(windows)[0])
        alternate=set(links)
        window_by_row={w[2].row:w for group in windows.values() for w in group}
        for x,y in sorted(alternate-primary):
            offsets=[b.time-a.time for a,b in zip(window_by_row[x],window_by_row[y])]
            residual=(offsets[2]-S.median(offsets[:2]+offsets[3:]))*1000
            print("ADDED",x,y,"opening residual ms",residual,"counts",rows[x].n,rows[y].n,
                  "spans",rows[x].span,rows[y].span,score_pair(rows[x],rows[y]))
        print("REMOVED",sorted(primary-alternate))
    by=C.defaultdict(C.Counter); roles=C.Counter(); issues=[]; mapping=dict(links)
    for x,y in links:
        a,b=rows[x],rows[y];d=TAGS[a.tag];s=score_pair(a,b);by[d][s]+=1
        role="unknown_credit" if a.role is None or b.role is None or min(a.role,b.role)<=0 else ["neither_wearer","one_wearer","both_wearers"][(a.role==1)+(b.role==1)]
        roles[(role,s)]+=1
        if s not in ("agrees","neither_valid"):
            issues.append((d,x,y,a.n,b.n,a.role,b.role,a.span,b.span,s))
    print("INVENTORY",dict(counts))
    for p in match_report:print("MATCH",p)
    print("CONTROL same_raw/comparisons, shifted_date_raw/comparisons",control,"unique cross-date",len(decoys))
    print("CREDIT",sorted(roles.items()))
    for day in sorted(set(TAGS.values())):
        if day in by:print("DATE",day,dict(by[day]))
    totals=sum(by.values(),C.Counter())
    denom=lambda c:c["agrees"]+c["one_invalid"]+c["numeric_disagreement"]
    usable={d:c for d,c in by.items() if denom(c)}
    rate=lambda d: S.mean(c["agrees"]/denom(c) for c in d.values()) if d else float("nan")
    largest=max(usable,key=lambda d:(denom(usable[d]),d)) if usable else None
    omit={d:c for d,c in usable.items() if d!=largest}
    ns,nn,nc,cn=control
    specificity=nn>0 and cn>0 and ns>0 and nc*nn*10<=ns*cn
    adequate=denom(totals)>=20 and sum(denom(c)>=5 for c in usable.values())>=2 and specificity and sum(denom(c) for c in omit.values())>=5
    support=adequate and rate(usable)>=.95 and all(c["agrees"]/denom(c)>=.90 for c in usable.values() if denom(c)>=5) and rate(omit)>=.95
    verdict="CONDITIONAL AGREEMENT" if support else "FAILED RELIABILITY SCREEN" if adequate else "INCONCLUSIVE"
    print("SCORE",dict(totals),"denominator",denom(totals),"equal_date",rate(usable),"omit",largest,rate(omit),"specificity",specificity,"verdict",verdict)
    for x in issues: print("DISAGREE",x)
    both=[(rows[x],rows[y]) for x,y in links if rows[x].span is not None and rows[y].span is not None]
    ms=[abs(a.span-b.span)*1000 for a,b in both]
    ratios=[abs(math.log(a.span/b.span)) for a,b in both]
    print("BOTH VALID",len(both),"different declared count",sum(a.n!=b.n for a,b in both),
          "median/max absolute ms",S.median(ms),max(ms),"median/max abs log ratio",S.median(ratios),max(ratios))
    parent_report=C.defaultdict(C.Counter); full=[]
    for e in load_parent(parent,path):
        p=parent_report[e.day];p["cases"]+=1
        ids=[c.row for c in (*e.history,e.cue,e.target)]
        alt=[rows[mapping[x]] if x in mapping else None for x in ids]
        p["cue_link"]+=bool(alt[3]);p["target_link"]+=bool(alt[4])
        p["cue_target_valid"]+=all(c is not None and c.span is not None for c in alt[3:])
        if not all(c is not None and c.span is not None for c in alt) or len({c.rec for c in alt})!=1:continue
        p["full"]+=1
        b0,b1,a0,a,b=[rows[x] for x in ids]
        aa=category(a0.span,a.span);bb=category(b1.span,b.span)
        x=category(alt[2].span,alt[3].span);y=category(alt[1].span,alt[4].span)
        p["A_agrees"]+=aa==x;p["B_agrees"]+=bb==y;p["both_agree"]+=aa==x and bb==y
        full.append((e.day,ids,[c.row for c in alt],aa,x,bb,y))
    for d,p in sorted(parent_report.items()):print("PR9",d,dict(p))
    print("PR9 TOTAL",dict(sum(parent_report.values(),C.Counter())))
    for e in full:print("PR9 FULL",e)
    if details:
        with open(details,"w",newline="") as f:
            w=csv.writer(f);w.writerow(["kind","primary","alternate","class","primary_n","alternate_n","span_primary_s","span_alternate_s","abs_ms","log_ratio_alt_primary","count_diff"])
            for x,y in links:
                a,b=rows[x],rows[y];valid=a.span is not None and b.span is not None
                w.writerow(("same",x,y,score_pair(a,b),a.n,b.n,a.span,b.span,
                            abs(a.span-b.span)*1000 if valid else "",
                            math.log(b.span/a.span) if valid else "",a.n!=b.n))
            w.writerows(("control",x,y) for x,y in decoys)
    return links,decoys,full

def explain_disagreements(source,links):
    """Post-score illustration only; never used in links, gates or scores."""
    rows,_,_=inventory(source)
    mismatches={(x,y) for x,y in links if score_pair(rows[x],rows[y]) in ("one_invalid","numeric_disagreement")}
    wanted={i for pair in mismatches for i in pair}
    trains={}
    with open(source,newline="",encoding="utf-8-sig") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            if i not in wanted:continue
            n=int(r["nClicks"]);g=[float(r[f"ICI{k}"]) for k in range(1,n)]
            trains[i]=list(accumulate(g,initial=0))
    for x,y in sorted(mismatches):
        short,long=(x,y) if len(trains[x])<len(trains[y]) else (y,x)
        a,b=trains[short],trains[long]
        if len(b)!=len(a)+1:continue
        opts=[]
        for i in range(len(b)):
            sub=b[:i]+b[i+1:]
            # Compare relative intervals, resetting onset after any deletion.
            err=max(abs((z-sub[0])-(v-a[0])) for z,v in zip(sub,a))*1000
            opts.append((err,i+1))
        err,i=min(opts)
        print("POSTHOC one-mark deletion",short,long,"delete click",i,"of",len(b),"max residual ms",err)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("source");p.add_argument("--parent",required=True);p.add_argument("--details");p.add_argument("--explain-disagreements",action="store_true");p.add_argument("--flanks-only",action="store_true",help="Post-score sensitivity, not the frozen analysis")
    a=p.parse_args();links,_,_=analyze(a.source,a.parent,a.details,a.flanks_only)
    if a.explain_disagreements:explain_disagreements(a.source,links)
