"""Exploratory reciprocal-credit coverage audit of #1046 matched intervals."""
import argparse, csv, hashlib, importlib.util, itertools, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

MANIFEST_SHA = "5f4188a5ef4ace959c1ff9585a5964ca2f0b050e0510fb58c414dcdb2c2f789d"
PARENT_SHA = "c1788ab70cad3186b4cfae17ca15d0f24cb9edcb0cc4d289771e2dbac10bb201"
def import_parent(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != PARENT_SHA:
        raise ValueError("retrieve the parent scorer at pinned PR head")
    spec = importlib.util.spec_from_file_location("parent1046", path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m

def paired(a, b):
    """Reciprocal one-to-one candidates, then flanking clock agreement."""
    byn = defaultdict(list)
    for y in b:
        byn[len(y.gaps)].append(y)
    candidates = [(x,y,y.time-x.time) for x in a for y in byn[len(x.gaps)]
                  if all(abs(i-j)<2000 for i,j in zip(x.gaps,y.gaps))]
    bins = Counter(o//1_000_000 for x,y,o in candidates)
    if not bins:
        return {}, (0,0,0,0)
    top = bins.most_common()
    if top[0][1] < 5 or (len(top)>1 and top[0][1]==top[1][1]):
        return {}, (len(candidates),top[0][1],0,0)
    center = statistics.median(o for x,y,o in candidates if o//1_000_000==top[0][0])
    near = [(x,y,o) for x,y,o in candidates if abs(o-center)<=100_000]
    left = Counter(x.row for x,y,o in near)
    right = Counter(y.row for x,y,o in near)
    unique = [(x,y,o) for x,y,o in near if left[x.row]==right[y.row]==1]
    result = {}
    for x,y,o in unique:
        flank = [xx.time-x.time for xx,yy,oo in unique
                 if abs(oo-o)<=100_000 and 0<abs(xx.time-x.time)<=60_000_000]
        if any(d<0 for d in flank) and any(d>0 for d in flank):
            result[x.row] = y
    return result, (len(candidates),top[0][1],len(unique),len(result))

def analyze(parent, workbook, manifest, details=None):
    marks, lost, broken = parent.read(workbook)
    chosen, flags, gates, events = parent.score(marks, broken)
    # Verify both the generated manifest bytes and every parsed field.
    import io
    buf=io.StringIO(newline="")
    w=csv.writer(buf);w.writerow(parent.HEADER);w.writerows(events)
    data=buf.getvalue().encode()
    assert hashlib.sha256(data).hexdigest()==MANIFEST_SHA
    if manifest:
        assert Path(manifest).read_bytes()==data
    bad,_=parent.flag(marks)
    rows={m.row:m for m in marks}
    tags=defaultdict(list)
    for m in marks:
        if m.row not in bad:
            tags[m.date,m.tag].append(m)
    links=defaultdict(list)
    for d,tag in sorted(chosen.items()):
        for dd,alt in sorted(tags):
            if dd!=d or alt==tag: continue
            result, stats = paired(tags[d,tag],tags[d,alt])
            opposite=0
            for k,y in result.items():
                if rows[k].role != y.role:
                    links[k].append(y)
                    opposite+=1
            print("PAIR",d,tag,alt,*stats,opposite)
    unique={k:v[0] for k,v in links.items() if len(v)==1}
    print("OPPOSITE LINKS",len(links),"AMBIGUOUS ACROSS ALTERNATES",sum(len(v)>1 for v in links.values()))
    groups=defaultdict(list)
    for m in marks:
        if chosen.get(m.date)==m.tag:
            groups[m.date,m.tag].append(m)
    prev={}
    cues=defaultdict(list)
    for rr in groups.values():
        focal=sorted((m for m in rr if m.role==1),key=lambda x:(x.time,x.row))
        prev.update({b.row:a for a,b in zip(focal,focal[1:])})
        for m in rr:
            if m.role==0 and m.row not in bad:
                cues[m.date,m.tag,m.rec].append(m)
    # Gate semantics: no missing cue is interpreted as acoustic silence.
    def interval(target,t):
        b=rows[target];a=prev[target]
        aa=unique.get(a.row);bb=unique.get(b.row)
        if not aa or not bb or (aa.tag,aa.rec)!=(bb.tag,bb.rec):
            return 0,None,None,()
        rr=cues[b.date,b.tag,b.rec]
        actual=[m for m in rr if t-1_200_000<=m.time<t-200_000]
        early=[m for m in rr if t-2_400_000<=m.time<t-1_400_000]
        all_cues=actual+early
        if not all_cues:
            return 1,aa.tag,None,()
        if not all((z:=unique.get(m.row)) and (z.tag,z.rec)==(aa.tag,aa.rec)
                   for m in all_cues):
            return 1,aa.tag,None,tuple(m.row for m in all_cues)
        return 2,aa.tag,int(bool(actual)),tuple(m.row for m in all_cues)
    per=defaultdict(Counter)
    details_rows=[]
    for e in events:
        target,previous,date,tag,rec,noise,age,ctx,actual,early,k,ac,ec,ctrls=e
        assert prev[target].row==previous
        st,alt,act,cc=interval(target,rows[target].time)
        cts=Counter(); winners=[]
        for c in map(int,ctrls.split(";")):
            cst,calt,cact,ccc=interval(c,prev[c].end+age)
            cts[f"control_stage{cst}"]+=1
            if st==2 and cst==2 and calt==alt and cact!=act:
                winners.append(c)
            details_rows.append((date,target,c,st,alt,act,",".join(map(str,cc)),cst,calt,cact,",".join(map(str,ccc)),int(c in winners)))
        p=per[date]
        p["cases"]+=1;p["B_endpoints"]+=st>=1;p["A_and_B"]+=st==2
        p.update(cts);p["sets_with_matched_discordance"]+=bool(winners)
    for date in sorted(chosen):
        print("DATE",date,dict(per[date]))
    total=sum(per.values(),Counter())
    dates=sum(p["sets_with_matched_discordance"]>0 for p in per.values())
    biggest=max(per,key=lambda d:per[d]["sets_with_matched_discordance"])
    print("TOTAL",dict(total),"informative dates",dates,"omit largest",biggest,total["sets_with_matched_discordance"]-per[biggest]["sets_with_matched_discordance"])
    print("VERDICT","FEASIBLE FOR FUTURE TEST" if dates>=4 and total["sets_with_matched_discordance"]>=20 else "NOT TESTABLE")
    if details:
        with open(details,"w",newline="") as f:
            w=csv.writer(f);w.writerow(["date","case","control","case_stage","case_alt","case_actual","case_cue_rows","control_stage","control_alt","control_actual","control_cue_rows","qualifies"])
            w.writerows(details_rows)
    return per,unique

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("workbook");p.add_argument("--parent-scorer",required=True)
    p.add_argument("--parent-manifest");p.add_argument("--details")
    a=p.parse_args()
    analyze(import_parent(a.parent_scorer),a.workbook,a.parent_manifest,a.details)
