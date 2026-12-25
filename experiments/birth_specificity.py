"""Exploratory S05 phase classification versus S01. Python >=3.11, no downloads."""
import argparse, csv, hashlib
from bisect import bisect
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

DAYS = {f"sw{prefix}{tag}": day for prefix, tags, day in [
    ("106","ab","2014-04-16"), ("114","ab","2014-04-24"), ("119","ab","2014-04-29"),
    ("061","b","2015-03-02"), ("078","abc","2015-03-19"), ("085","a","2015-03-26"),
    ("090","ab","2015-03-31")] for tag in tags}
DATES = sorted(set(DAYS.values()))
# Fig 6, 2008 x 1294 image. Zero x=552, 50 min per ~311 px.
CENTERS = {277:232,278:371,279:520,280:601,281:637,282:675,283:719,285:794}
CUTS = (-1980, 0, 855, 1398, 2701)  # Table S1 + noon from article
LABELS = ("pre","delivery","immediate",None,"pilot_window","intervening")
BINS = [str(i) for i in range(3,11)]+["11+"]
FEATURES = BINS + ["split5","long","slow","long_slow"] + [
    n+"_"+t for n in BINS for t in ("fast","middle","slow")]

def phase(rec, t, dur, guard):
    if rec >= 290: return "late"
    if rec >= 286: return "intervening"
    start = ((CENTERS[rec]-552)/6.22-0.5)*60 + t
    if bisect(CUTS,start-guard) != bisect(CUTS,start+dur+guard): return None
    return LABELS[bisect(CUTS,start)]

def features(g):
    n, total = len(g)+1, sum(g)
    b = "11+" if n>=11 else str(n)
    tempo = "fast" if total<100000*len(g) else "middle" if total<200000*len(g) else "slow"
    f = {b,b+"_"+tempo}
    if total>=1000000: f.add("long")
    if tempo=="slow": f.add("slow")
    if {"long","slow"}<=f: f.add("long_slow")
    if n==5 and all(200000<=x<=320000 for x in g[:2]) and all(
            100000<=x<=200000 for x in g[2:]) and sum(g[:2])*5>=7*sum(g[2:]):
        f.add("split5")
    return f

def records(root):
    audit = Counter()
    seen = defaultdict(list)
    for source, rel, sha in [
        ("S01","S01/sperm-whale-dialogues.csv","1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
        ("S05","S05/Haifa_annotations.csv","a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7")]:
        p=root/rel
        if hashlib.sha256(p.read_bytes()).hexdigest()!=sha: raise ValueError(rel)
        with p.open(newline="",encoding="utf-8-sig") as stream:
            for line,r in enumerate(csv.DictReader(stream),2):
                if source=="S01":
                    tag=r["REC"][:6]
                    if tag not in DAYS: continue
                    rec=DAYS[tag]
                    t=0
                    end=int(r["nClicks"])
                else:
                    rec=int(r["Recording"].split("-")[-1])
                    t=float(r["TfS"])
                    end=40
                audit[source,"raw"]+=1
                g=[round(float(r[f"ICI{i}"])*1e6) for i in range(1,end)]
                if source=="S05":
                    while g and not g[-1]: g.pop()
                if len(g)<2 or min(g)<=0:
                    audit[source,"invalid"]+=1
                    continue
                if source=="S01":
                    prev=seen[rec,len(g)]
                    if any(tag!=old and all(abs(x-y)<2000 for x,y in zip(g,h)) for old,h in prev):
                        audit[source,"duplicate"]+=1
                        continue
                    prev.append((tag,g))
                audit[source,"kept"]+=1
                audit[source,"clicks"]+=len(g)+1
                yield rec,t,g,features(g),line
    print("Audit",dict(audit))

def ppv(s,f,p):
    return p*s/(p*s+(1-p)*f) if s+f else None

def tally(rows):
    return Counter(f for r in rows for f in r[3])

def clock_check(birth,counts,by):
    # Post-review sensitivity. Independent readings of Aluma Fig 6 shading
    # and Fig S4 (282), in seconds from delivery, approximate only.
    review={277:-3070,278:-1758,279:-320,280:485,281:818,282:1185,283:1618,285:2332}
    bounds=(-float("inf"),)+CUTS+(float("inf"),)
    for label,a,b in zip(LABELS,bounds,bounds[1:]):
        if label is None: continue
        guaranteed=[]; possible=[]
        for row in birth:
            r,t,g,_,_=row
            if r>=286:
                if label=="intervening" and r<290:
                    guaranteed.append(row)
                    possible.append(row)
                continue
            fig=((CENTERS[r]-552)/6.22-0.5)*60
            lo=min(fig,review[r])-30+t
            hi=max(fig,review[r])+30+t
            last=b-120-sum(g)/1e6
            if hi>=a+120 and lo<last: possible.append(row)
            if lo>=a+120 and hi<last: guaranteed.append(row)
        upper=tally(possible)
        eligible=[f for f in FEATURES if upper[f]>=20 and upper[f]>=.1*len(guaranteed)]
        rate={f:mean(counts[d][f]/len(by[d]) for d in DATES) for f in eligible}
        best=max(ppv(min(1,upper[f]/len(guaranteed)),rate[f],.01) for f in eligible)
        print("Clock envelope",label,len(guaranteed),len(possible),"features",len(eligible),
              "min comparison rate",min(rate.values()),"PPV upper",best)
        assert min(rate.values())>.01

def main(root,out):
    rows=list(records(root))
    by=defaultdict(list)
    birth=[]
    for r in rows:
        if isinstance(r[0],str): by[r[0]].append(r)
        else: birth.append(r)
    assert sorted(by)==DATES and len({r[0] for r in birth})==17
    ordinary=[r for d in DATES for r in by[d]]
    counts={d:tally(by[d]) for d in DATES}
    print("S01 denominators",[(d,len(by[d])) for d in DATES])
    clock_check(birth,counts,by)
    out.parent.mkdir(parents=True, exist_ok=True)
    written=0
    with out.open("w",newline="") as fp:
        w=csv.writer(fp,lineterminator="\n")
        w.writerow(["guard_min","target","feature","hits","N","sensitivity","misses","other_hits","other_N",
            "other_rate","S01_hits","S01_N","mean_date_flag_rate","proxy_specificity","worst_day_flag_rate","macro_drop_largest",
            "PPV_1pct","PPV_10pct","observed_screen_pass","target_drop_largest_file","S01_first_csv_line"]+DATES)
        for guard in (2,1,3):
            groups=defaultdict(list)
            for r in birth:
                groups[phase(r[0],r[1],sum(r[2])/1e6,guard*60)].append(r)
            print("Guard",guard,"excluded",len(groups.pop(None,[])))
            allphase=[r for v in groups.values() for r in v]
            retained=tally(allphase)
            for label,v in list(groups.items())+[("whole",birth)]:
                if label=="whole" and guard!=2: continue
                c=tally(v)
                biggest=Counter(r[0] for r in v).most_common(1)[0][0]
                smaller=[r for r in v if r[0]!=biggest]
                minus=tally(smaller)
                passed=[]
                for feat in FEATURES:
                    h=c[feat]; s=h/len(v)
                    otherN=len(allphase)-len(v) if label!="whole" else 0
                    oth=retained[feat]-h if otherN else None
                    o=oth/otherN if otherN else None
                    fpday=[counts[d][feat] for d in DATES]
                    rates=[counts[d][feat]/len(by[d]) for d in DATES]
                    macro=mean(rates)
                    largest=max(DATES,key=lambda d:len(by[d]))
                    loo=mean(x for x,d in zip(rates,DATES) if d!=largest)
                    p=ppv(s,macro,.01)
                    ok=h>=20 and s>=.1 and macro<=.01 and (o is None or o<=.01) and p>=.8
                    if ok: passed.append(feat)
                    first=next((r[4] for r in ordinary if feat in r[3]),None)
                    w.writerow([guard,label,feat,h,len(v),s,len(v)-h,oth,otherN,o,sum(fpday),len(ordinary),
                        macro,1-macro,max(rates),loo,p,ppv(s,macro,.1),int(ok),minus[feat]/len(smaller) if smaller else None,first]
                        +[f"{x}/{len(by[d])}" for x,d in zip(fpday,DATES)])
                    written+=1
                print(label,len(v),"clicks",sum(len(r[2])+1 for r in v),"5/split/long/slow/long_slow",
                      *(c[f] for f in ("5","split5","long","slow","long_slow")),
                      "median duration ms",round(median(sum(r[2]) for r in v)/1000,1),"passed",passed)
    print(f"Wrote {written} comparisons to {out}")

def parse_args():
    parser = argparse.ArgumentParser(
        description="Score 40 acoustic rules on S05 birth phases versus S01 development dates."
    )
    parser.add_argument(
        "input_root",
        type=Path,
        help="Directory containing S01/sperm-whale-dialogues.csv and S05/Haifa_annotations.csv",
    )
    parser.add_argument(
        "--out",
        required=True,
        type=Path,
        help="Explicit output CSV path outside the repository checkout (e.g. /tmp/birth_coda_specificity_760.csv)",
    )
    return parser.parse_args()

if __name__=="__main__":
    args = parse_args()
    main(args.input_root, args.out)
