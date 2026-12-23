"""T-952. Do opening cues predict the best placement of three gaps?"""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from fractions import Fraction
from hashlib import sha256
from math import log, lcm
from statistics import median
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}


QUESTIONS = ("middle","single","direct","right")


def ticks(gaps):
    clock = lcm(*(x.denominator for x in gaps))
    return tuple(int(x*clock) for x in gaps)


def events(x,y):
    # Sum the absolute errors after multiplying both normalized triples
    # by the product of their integer denominators. No floating ties.
    a,b,c = [u*sum(y) for u in x]
    d,e,f = [u*sum(x) for u in y]
    def loss(i,j,k):
        return abs(i-d)+abs(j-e)+abs(k-f)
    identity,reverse = loss(a,b,c),loss(c,b,a)
    right,left = loss(c,a,b),loss(b,c,a)
    head,tail = loss(b,a,c),loss(a,c,b)
    best,nextbest,*_ = sorted((identity,reverse,right,left,head,tail))
    return (min(identity,reverse)<min(head,tail,left,right),
            best<nextbest,identity<reverse,right<identity)


def encode(gaps):
    a,b,c = gaps[:3]
    s = a+b+c
    x,y = ticks(gaps[:3]),ticks(gaps[3:])
    u,v,w = a/s,b/s,c/s
    lo,mid,hi = sorted((u,v,w))
    base = [log(z) for z in (a,b,c,s)]+list(map(float,(u,v,w,lo,mid,hi)))
    base.extend((a>b)-(a<b) for a,b in ((a,b),(b,c),(c,a)))
    extra = [v*v for v in base]+[float(abs(a-b)) for a,b in ((u,v),(v,w),(w,u))]
    cues = [-abs(v-Fraction(1,3)),min(mid-lo,hi-mid),abs(u-w),min(u,v)-w]
    now = events(x,y)
    moved = events(x,y[1:]+y[:1])
    assert now[1]==moved[1]
    return base+extra,list(map(float,cues)),list(map(float,now)),moved,x,y


def read(key,path,training_dates,calendar):
    fmt,digest=FILES[key]
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    counts=Counter()
    raw=[]
    with path.open(encoding="utf-8-sig",newline="") as f:
        for i,r in enumerate(csv.DictReader(f),2):
            counts["total"]+=1
            try:
                stamp=r["Date"].replace("-","/") if key=="S01" else r["date"]
                day=datetime.strptime(stamp.strip(),fmt).date().isoformat()
            except ValueError:
                counts["invalid date"]+=1
                continue
            calendar.add(day)
            if key in ("S01","S02"):
                training_dates.add(day)
            elif day in training_dates:
                counts["overlap"]+=1
                continue

            if key!="S03" and int(r["nClicks" if key=="S01" else "nclicks"])<7:
                counts["short"]+=1
                continue
            try:
                gaps=[Fraction(r[f"ICI{j}"]) for j in range(1,7)]
                if min(gaps)<=0:
                    raise ValueError
            except (ValueError, ZeroDivisionError):
                counts["bad gaps"]+=1
                continue
            raw.append((day,i,*encode(gaps)))
    n=Counter(r[0] for r in raw)
    kept=[r for r in raw if n[r[0]]>1]
    print("selection",key,dict(counts),"singleton",len(raw)-len(kept),"kept",len(kept),
          "dates",sum(m>=2 for m in n.values()))
    d,ids,x,c,y,moved,before,after = zip(*kept)
    print("events",key,*np.sum(y,axis=0).astype(int),"changed",*np.sum(np.not_equal(y,moved),axis=0))
    return np.array(d),np.array(ids),np.array(x),np.array(c),np.array(y),np.array(moved),before,after


def templates(panel):
    days,ids,*_,after = panel
    groups = defaultdict(list)
    for i,(d,y) in enumerate(zip(days,after)):
        groups[d].append((i,tuple(Fraction(z,sum(y)) for z in y)))
    selected = []
    for day,choices in sorted(groups.items()):
        midpoints = list(map(median,zip(*(y for i,y in choices))))
        def gap(row):
            return sum(abs(x-y) for x,y in zip(row[1],midpoints)),ids[row[0]]
        selected.append(min(choices,key=gap)[0])
    return selected


def template_scores(bank,test):
    clocks = [bank[-1][i] for i in templates(bank)]
    scores = []
    for x in test[-2]:
        cols = zip(*(events(x,y) for y in clocks))
        scores.append([sum(c)/len(clocks) for c in cols])
    return np.asarray(scores)


def predict(x,t,z):
    mu,sd=x.mean(0),x.std(0)
    sd[sd<1e-12]=1
    w=(x-mu)/sd
    beta=np.linalg.solve(w.T@w+10*np.eye(w.shape[1]),w.T@(t-t.mean()))
    return t.mean()+((z-mu)/sd)@beta,beta[-1]


def supported(days,cue,y):
    return (len(days)>=30 and len(set(days))>=5 and len(days)-max(Counter(cue).values())>=8
            and min(sum(y),len(y)-sum(y))>=8)



def predictions(train,test,j,reference):
    d,_,x,u,t,*_ = train
    dates,_,z,v,y,*_ = test
    a,b,t,y = u[:,j],v[:,j],t[:,j],y[:,j]
    moved = np.arange(len(y))
    grouped = defaultdict(list)
    for i,day in enumerate(dates):
        grouped[day].append(i)
    for ix in grouped.values():
        moved[ix] = np.roll(ix,-(len(ix)//2))
    def pair(p,q):
        base = predict(p,t,q)[0]
        more,slope = predict(np.c_[p,a],t,np.c_[np.vstack([q,q]),np.r_[b,b[moved]]])
        return base,more[:len(y)],more[len(y):],slope
    original,old,shift,_ = pair(x[:,:13],z[:,:13])
    history,cue,rot,slope = pair(x,z)
    values = np.c_[original,old,shift,history,cue,np.full(len(y),t.mean()),rot,reference[:,j]]
    enough = supported(d,a,t) and supported(dates,b,y)
    return values.clip(0,1),slope,enough,grouped


def compare(src,dst,train,test,reference,j,details,empirical=None):
    vals,slope,enough,groups = predictions(train,test,j,reference)
    if empirical is not None:
        vals = np.c_[vals,empirical]
    days,lines = test[:2]
    y = test[4][:,j]
    loss = (vals-y[:,None])**2
    label = (QUESTIONS[j],src,dst)
    daily = []
    for day,ix in sorted(groups.items()):
        daily.append(loss[ix].mean(0))
        if details:
            print("date",*label,day,len(ix),*np.round(daily[-1],10))
    scores = np.array(daily)
    print("mean",*label,len(y),len(groups),int(sum(y)),"supported" if enough else "sparse",
          round(slope,9),*np.round(scores.mean(0),10))
    controls = [3,5,6,7]+([8] if empirical is not None else [])
    gains = scores[:,controls]-scores[:,[4]]
    omission = (gains.sum(0)-gains)/(len(scores)-1)
    boot = np.random.default_rng(43948).integers(0,len(scores),(9999,len(scores)))
    names = ("history","prevalence","rotation","template","all-endings")[:len(controls)]
    passed = True
    for i,name in enumerate(names):
        lo,hi = np.quantile(gains[:,i][boot].mean(1),[.025,.975])
        minimum = min(omission[:,i])
        passed &= lo>0 and minimum>0
        print("gain",*label,name,*np.round([gains[:,i].mean(),lo,hi,
              minimum,max(omission[:,i])],10),sum(gains[:,i]>0))
        rival = controls[i]
        worst = np.argmax(loss[:,4]-loss[:,rival])
        print("miss",*label,name,days[worst],lines[worst],y[worst],*np.round(vals[worst,[4,rival]],9))
    if not enough:
        return "sparse"
    if slope<=0 or min(gains.mean(0))<=0:
        return "retire"
    if passed and np.all(gains.mean(0)>=.01*scores.mean(0)[controls]):
        return "passes"
    return "open"


def full(path):
    with ZipFile(path) as z:
        book = ET.fromstring(z.read('xl/workbook.xml'))
        assert book.find('{*}sheets')[1].get('name') == 'FULL'
        strings = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            i = int(row.get('r'))
            fields = {}
            for c in row:
                value = c.findtext('{*}v')
                if value:
                    fields[c.get('r').rstrip('0123456789')] = (
                        strings[int(value)] if c.get('t')=='s' else value)
            row.clear()
            if i==1:
                names = fields
                continue
            yield i,{names[k]:v for k,v in fields.items()}
        assert i==18064



V_HASH = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def caribbean(path,calendar):
    if sha256(path.read_bytes()).hexdigest()!=V_HASH:
        raise ValueError(path)
    kept = []
    counts = Counter()
    for i,r in full(path):
        counts["total"]+=1
        try:
            day = date(*(int(r[k]) for k in ("Year","Month","Day"))).isoformat()
            n = int(r["NumClicks"])
        except (KeyError,ValueError):
            counts["invalid"]+=1
            continue
        if day in calendar:
            counts["overlap"]+=1
            continue
        if n<7:
            counts["short"]+=1
            continue
        try:
            gaps = [Fraction(r["ICI"+str(k)]) for k in range(1,7)]
            if min(gaps)<=0:
                raise ValueError
        except (KeyError,ValueError,ZeroDivisionError):
            counts["invalid gaps"]+=1
            continue
        kept.append((day,i,*encode(gaps)))
    freq = Counter(r[0] for r in kept)
    rows = [r for r in kept if freq[r[0]]>1]
    print("selection S28V",dict(counts),"singleton",len(kept)-len(rows),"kept",len(rows))
    return rows


def panel(rows):
    day,i,x,u,t,v,before,after = zip(*rows)
    return np.array(day),np.array(i),np.array(x),np.array(u),np.array(t),np.array(v),before,after


def all_endings(train,test):
    # Strict overlap at both cuts. Keep tied endings in the denominators.
    days,*_,after = train
    groups = defaultdict(list)
    for day,y in zip(days,after):
        groups[day].append((*sorted(y),sum(y)))
    counts = [len(g) for g in groups.values()]
    distinct = [[r for r in g if r[0]<r[1]<r[2]] for g in groups.values()]
    scores = []
    for x in test[-2]:
        a,b,c = sorted(x)
        total = sum(x)
        if a==b or b==c:
            scores.append(0.)
            continue
        def rate(g,n):
            hits = 0
            for u,v,w,s in g:
                if u*total < b*s < w*total and a*s < v*total < c*s:
                    hits+=1
            return hits/n
        scores.append(sum(rate(g,n) for g,n in zip(distinct,counts))/len(groups))
    return np.array(scores)


def extension(data,path,calendar,details):
    all_rows = caribbean(path,calendar)
    results = defaultdict(list)
    for dst,rows in (("S28V",all_rows),("late",[r for r in all_rows if "2019"<=r[0]<"2021"])):
        test = panel(rows)
        assert np.array_equal(test[4][:,1],test[5][:,1])
        for src in ("S01","S02"):
            train = data[src]
            ref = template_scores(train,test)
            emp = all_endings(train,test)
            results[dst].append(compare(src,dst,train,test,ref,1,details,emp))
    primary = results["S28V"]
    if "retire" in primary:
        verdict = "retire"
    elif primary==["passes"]*2 and "retire" not in results["late"]:
        verdict = "advance"
    else:
        verdict = "open"
    print("extension single",*primary,*results["late"],verdict)


def main(paths,details,workbook):
    dates = set()
    calendar = set()
    data = {k:read(k,path,dates,calendar) for k,path in zip(FILES,paths,strict=True)}
    decisions = defaultdict(list)
    for src in ("S01","S02"):
        for dst in data:
            if dst==src:
                continue
            ref = template_scores(data[src],data[dst])
            for j,key in enumerate(QUESTIONS):
                status = compare(src,dst,data[src],data[dst],ref,j,details)
                if dst in ("S782M","S03"):
                    decisions[key].append(status)
    for key,outcomes in decisions.items():
        verdict = "retire" if "retire" in outcomes else "advance" if outcomes==["passes"]*4 else "open"
        print("decision",key,*outcomes,verdict)
    if workbook:
        extension(data,workbook,calendar,details)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("paths",nargs=4,type=Path)
    parser.add_argument("--dates",action="store_true")
    parser.add_argument("--workbook",type=Path)
    args = parser.parse_args()
    main(args.paths,args.dates,args.workbook)
