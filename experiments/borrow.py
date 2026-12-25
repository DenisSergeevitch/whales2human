"""Audit earlier profiles separately from transient role labels. See borrow-plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from itertools import accumulate
from math import dist, log
from pathlib import Path
from statistics import median, mean
import sys
from types import SimpleNamespace as Event

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contact_signals as core  # noqa: E402

S = core.S
PAD = 400_000_000
TOL = core.TOL
TYPES = core.TYPES


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Incorrect input version for {path.name}")
    return core.read(path)


def save(path, data):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for r in data for k in r)),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def vector(c):
    return tuple(log(x/sum(c.g[:4])) for x in c.g[:4])


def center(calls):
    return tuple(map(mean, zip(*(vector(c) for c in calls))))


def eligible(c, mode):
    if not c.ok or c.n < 5:
        return False
    return (mode == "open" or (c.n == 5 and (mode == "five" or c.kind == mode)))


def ordered(rows, collisions=False):
    if collisions:
        clicks = sorted((t, c.code) for c in rows for t in accumulate(c.g, initial=c.t))
        bad = set()
        for (t, i), (u, j) in zip(clicks, clicks[1:]):
            if u-t <= TOL and i != j:
                bad.update((i, j))
        for c in rows:
            c.ok = c.ok and c.code not in bad
    return sorted(rows, key=lambda a: (a.t, a.code))


def build_history(path):
    records = read(path,"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    lib = core.known(path)
    store = {int(r["codaNUM2018"]): r for r in records[:4930]}
    links = read(Path(__file__).with_name("borrow-links.csv"),
                 "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466")
    def iso(day):
        return datetime.strptime(day, "%d/%m/%Y").date().isoformat()
    library = defaultdict(list)
    for (typ, unit, animal), v in lib.items():
        for day, uid, g in v:
            library[typ, unit, int(animal)].append(Event(day=iso(day), g=g, code=uid, pulse=None))
    files, slices = defaultdict(list), defaultdict(list)
    for lnk in links:
        k = int(lnk["uid"])
        r = store[k]
        who = int(r["IDN"]) if lnk["role_available"]=="1" else 0
        t = int(lnk["relative_ns"] or -1)
        g = core.gaps(r)
        c = Event(day=iso(r["Date"]), unit=r["Unit"], role=who, code=k, kind=r["CodaType"],
                  n=int(r["nClicks"]), g=g, t=t, end=t+sum(g), pulse=None,
                  ok=bool(who and g and min(g)>0), group=lnk["group"], clip=lnk["clip"],
                  supported=lnk["first4"], coverage=int(lnk["ends_ns"] or -1))
        files[lnk["key"]].append(c)
        if c.group:
            slices[c.group].append(c)
    return library, files, slices


def refs(lib, x, roles, mode):
    return {i: [p for p in lib[mode, x.unit, i] if p.day < x.day] for i in roles}


def compare(cue, roles, hist):
    a, b, c = roles
    profiles = {i: center(hist[i]) for i in roles}
    x = vector(cue)
    dx = {i: dist(x, profiles[i]) for i in roles}
    da = {i: dist(profiles[a], profiles[i]) for i in [b,c]}
    target, other = sorted([b,c], key=dx.get)
    tied = abs(dx[b]-dx[c]) <= 1e-12
    gain = da[target]-dx[target]
    away = dx[other]-da[other]
    nearest = not tied and dx[target] < dx[a]
    result = dict(A=a, B=b, C=c, counts="/".join(str(len(hist[i])) for i in roles),
                  dA=round(dx[a],7), dB=round(dx[b],7), dC=round(dx[c],7),
                  toward=round(gain,7), away=round(away,7),
                  neighbor=0 if tied else target, other_nearest=int(nearest),
                  copy=int(nearest and gain > 0 and away > 0),
                  usual=0 if abs(da[b]-da[c])<=1e-12 else min(da,key=da.get))
    return result


def census(lib, files, slices, out):
    counts, details = [], []
    for level, groups in [("file",files),("fragment",slices)]:
        for group, block in groups.items():
            roles=sorted({x.role for x in block if x.role})
            if len(roles)<3:
                continue
            assert len({(x.day,x.unit) for x in block})==1
            for mode in TYPES:
                pool = refs(lib, block[0], roles, mode)
                supported = [i for i in roles if len(pool[i])>=3]
                examples = [x for x in block if eligible(x,mode)]
                counts.append(dict(level=level,key=group,day=block[0].day,mode=mode,
                                   roles="|".join(map(str,roles)),
                                   earlier="|".join(str(len(pool[i])) for i in roles),
                                   n_supported=len(supported), n_cues=len(examples)))
                if len(supported)!=3:
                    continue
                for c in examples:
                    if c.role not in supported:
                        continue
                    others = [i for i in supported if i!=c.role]
                    details.append(dict(level=level,key=group,group=c.group,day=c.day,mode=mode,
                                        uid=c.code,clip=c.clip,first4=c.supported,
                                        **compare(c,[c.role,*others],pool)))
    save(out/"coverage.csv",counts)
    save(out/"resemblances.csv",details)
    print("static comparisons",Counter((v["level"],v["mode"],v["other_nearest"],v["copy"])
                                       for v in details))


def pulses(examples):
    if any(v.pulse is None for items in examples.values() for v in items):
        return "missing"
    v = [[c.pulse for c in items] for items in examples.values()]
    if any(max(z)-min(z)>.150000001 for z in v):
        return "variable"
    med = sorted(map(median,v))
    return "distinct" if min(b-a for a,b in zip(med,med[1:]))>.300000001 else "close"


def last_follower(past, cue, others):
    for i in reversed(range(len(past)-1)):
        a,b = past[i:i+2]
        if (a.role==cue.role and b.role in others and a.ok and b.ok
                and PAD < b.t-a.end <= PAD+6*S and b.end<cue.t):
            return b.role
    return 0


def test(rows, j, mode, lib, delay, row):
    x = rows[j]
    past = rows[:j]
    if not eligible(x,mode):
        return "bad cue"
    latest = {}
    for c in past:
        if c.t>=x.t-30*S and c.role and c.role!=x.role:
            latest[c.role]=c
    rivals = sorted(latest.values(),key=lambda z:-z.t)
    if len(rivals)<2:
        return "few alternatives"
    b,c = rivals[:2]
    row.update(recent=b.role,older=c.role,recent_uid=b.code,older_uid=c.code)
    if (b.t-c.t<=TOL or (len(rivals)>2 and c.t-rivals[2].t<=TOL) or
            not (b.ok and c.ok) or any(y.end>=x.t for y in past)):
        return "ambiguous history"
    roles = [x.role,b.role,c.role]
    if lib is not None:
        hist=refs(lib,x,roles,mode)
    else:
        hist={i:[p for p in past if p.role==i and eligible(p,mode)
                 and p.end<=x.t-delay*S] for i in roles}
    row["profiles"]="/".join(str(len(hist[i])) for i in roles)
    if min(map(len,hist.values()))<3:
        return "few references"
    row.update(compare(x,roles,hist))
    row["last_follower"]=last_follower(past,x,roles[1:])
    if not row["neighbor"]:
        return "equal distances"
    row["disagree"]=int(row["neighbor"]!=b.role)
    row["input_ids"]="|".join(str(y.code) for i in roles for y in hist[i])
    if j+1==len(rows):
        return "end of record"
    y=rows[j+1]
    row.update(next_uid=y.code,next_role=y.role,lag_s=round((y.t-x.end)/S,8))
    if y.t<=x.end+PAD:
        return "already started"
    if y.t>x.end+PAD+6*S:
        return "late"
    if j+2<len(rows) and rows[j+2].t-y.t<=TOL:
        return "simultaneous"
    if not y.ok:
        return "unclear next"
    if y.role==x.role:
        return "same caller"
    if y.role not in roles:
        return "different role"
    group={r:list(items) for r,items in hist.items()}
    for ev in (x,b,c,y):
        group[ev.role].append(ev)
    row["pulse_check"]=pulses(group)
    row["rhythm_hit"]=int(y.role==row["neighbor"])
    row["recency_hit"]=int(y.role==b.role)
    row["swap_hit"]=1-row["rhythm_hit"]
    row["usual_hit"]=int(y.role==row["usual"]) if row["usual"] else ""
    row["follower_hit"]=int(y.role==row["last_follower"]) if row["last_follower"] else ""
    if lib is not None:
        row["signal_all"]=int(all(z.supported=="1" for z in [x,b,c,y]))
    return "candidate next"


def tag_groups(path):
    raw = read(path,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    ipi = {}
    for r in raw:
        v=[float(r[f"IPI{i}"] or 0) for i in range(1,5)]
        ipi[int(r["codaNUM2018"])]=[x for x in v if 1<=x<=10]
    streams=core.streams(path)
    views=defaultdict(set)
    blocks=defaultdict(list)
    for tag,block in streams.items():
        for c in block:
            c.pulse=median(ipi[c.code]) if len(ipi[c.code])>=3 else None
            views[c.day].add(tag)
            blocks[c.day,tag,c.rec].append(c)
    for (day,tag,rec),rows in sorted(blocks.items()):
        yield "tags" if tag==min(views[day]) else "extra",tag,rec,rows


def birth_groups(path):
    rows = read(path,"a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7")
    blocks=defaultdict(list)
    for k,r in enumerate(rows,2):
        t=round(float(r["TfS"])*S)
        g=[round(float(r[f"ICI{i}"])*S) for i in range(1,40)]
        while g and not g[-1]:
            g.pop()
        blocks[r["Recording"]].append(Event(day="2023-07-08",code=k,role=int(r["SegmentWhale"]),
                                            t=t,end=t+sum(g),n=len(g)+1,kind="",pulse=None,
                                            g=g,ok=bool(g and min(g)>0)))
    for rec,v in blocks.items():
        yield "birth","S05",rec,ordered(v,True)


def breakdown(rows):
    by=defaultdict(list)
    for r in rows:
        by[r["sample"],r["mode"],r["buffer"]].append(r)
    metrics=[]
    for (src,mode,buffer),events in sorted(by.items()):
        decisions=[r for r in events if "disagree" in r]
        copies=[r for r in decisions if r["copy"]]
        conflicts=[r for r in copies if r["disagree"]]
        scored=[r for r in conflicts if "rhythm_hit" in r]
        relaxed=[r for r in decisions if r["disagree"] and "rhythm_hit" in r]
        allcopy=[r for r in copies if "rhythm_hit" in r]
        metrics.append(dict(sample=src,mode=mode,buffer=buffer,starts=len(events),
                            two_recent=sum("recent" in r for r in events),
                            history_ok=sum("profiles" in r for r in events),
                            decisions=len(decisions),nearest_other=sum(r["other_nearest"] for r in decisions),
                            copies=len(copies),scored_copies=len(allcopy),
                            copy_hits=sum(r["rhythm_hit"] for r in allcopy),
                            recency_hits=sum(r["recency_hit"] for r in allcopy),
                            conflicts=len(conflicts),scored=len(scored),
                            dates=len({r["day"] for r in scored}),
                            rhythm=sum(r["rhythm_hit"] for r in scored),
                            recent=sum(r["recency_hit"] for r in scored),
                            pulses=sum(r["pulse_check"]=="distinct" for r in scored),
                            loose_scored=len(relaxed),loose_hits=sum(r["rhythm_hit"] for r in relaxed),
                            status=str(dict(Counter(r["status"] for r in conflicts)))))
    return metrics


def main(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    lib,files,slices=build_history(folder/"DominicaCodas.csv")
    census(lib,files,slices,out)
    groups=[("historical","S01",g,ordered(v,True)) for g,v in slices.items()
            if len({c.role for c in v if c.role})>=3]
    groups.extend(tag_groups(folder/core.TIMES))
    groups.extend(birth_groups(folder/"Haifa_annotations.csv"))
    results=[]
    for source,tag,rec,rows in groups:
        historic=source=="historical"
        modes=(() if source=="birth" else TYPES) + (() if historic else ("five","open"))
        for mode in modes:
            for delay in ([0] if historic else [0,30]):
                for j,c in enumerate(rows):
                    if c.n<5 or (mode!="open" and (c.n!=5 or (mode!="five" and c.kind!=mode))):
                        continue
                    row=dict(sample=source,day=c.day,tag=tag,rec=rec,mode=mode,buffer=delay,
                             uid=c.code,start_s=c.t/S,role=c.role,kind=c.kind)
                    row["status"]=test(rows,j,mode,lib if historic else None,delay,row)
                    if "older_uid" in row:
                        prev={q.code:q.t for q in rows[:j]}
                        row["recency_margin_s"]=(prev[row["recent_uid"]]-prev[row["older_uid"]])/S
                    results.append(row)
    summary=breakdown(results)
    save(out/"summary.csv",summary)
    local=[r for r in results if r["sample"]!="birth"]
    save(out/"screens.csv",local)
    save(out/"choices.csv",[r for r in local if r.get("copy") and r.get("disagree")])
    for r in summary:
        print(r["sample"],r["mode"],r["buffer"],"decisions/copies/disagreements, hits vs recent",
              r["decisions"],r["copies"],r["conflicts"],r["rhythm"],r["recent"],r["status"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    main(args.input,args.out)
