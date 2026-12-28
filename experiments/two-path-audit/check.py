"""Cross-tabulate existing forecast scores. No acoustic inputs."""
from csv import DictReader
from decimal import Decimal as D
from collections import Counter, defaultdict
from pathlib import Path
import sys

I, T = D(".384487"), D(".265412")
M = I-T


def read(path):
    with path.open(newline="",encoding="utf-8") as f:
        return list(DictReader(f))


def flags(r):
    t,i,c = map(float, (r["two"],r["image"],r["constant"]))
    raw = t < min(i,c)
    gap = i-t > .119075 and t < c
    rel = .384487*t < .265412*i and t < c
    rev = t-i > .119075 and i < c
    a,b,z = map(D, (r["two"],r["image"],r["constant"]))
    assert raw == (a<b and a<z)
    assert gap == (b > a+M and z > a)
    assert rel == (b*T > a*I and z > a)
    assert rev == (a>b+M and z>b)
    physical = [r[m+"_physical"]=="1" and r[m+"_cap"]=="0" for m in ["two","image"]]
    return raw,gap,rel,rev,all(physical),physical[1] and b<=a+M


def analyze(panel, rows, order=None):
    groups = defaultdict(dict)
    for r in rows:
        key = r["utc"]
        k = float(r["L"]) if r["L"] else 0
        assert k not in groups[key]
        groups[key][k] = r
    keys = order if order else sorted(groups)
    assert set(keys)==set(groups) and len(keys)==len(groups)
    print(panel,"total",len(keys))
    cols = ["raw","gap","gap_both","quality","level","all","relative_both","reverse_both"]
    print("id eligible", *cols, "decision")
    dates = defaultdict(Counter)
    status = Counter()
    sets = defaultdict(set)
    totals = Counter()
    for j,key in enumerate(keys,1):
        g = groups[key]
        tag = key[:10]
        dates[tag]["total"] += 1
        if 0 in g:
            assert len(g)==1
            status["missing"]+=1
            if order:
                print(j,0,*([0]*len(cols)),"missing")
            continue
        assert set(g)=={89.037,250,280}
        a,b,c = [flags(g[k]) for k in (280,250,89.037)]
        both = a[1] and b[1]
        quality = both and a[4] and b[4]
        r = g[280]
        db = [r["db_"+x] for x in ("two","constant","image")]
        level = quality and all(db) and D(db[0])<min(map(D,db[1:]))
        lead = level and c[1] and c[4]
        v = [a[0],a[1],both,quality,level,lead,a[2] and b[2],a[3] and b[3]]
        name = "lead" if lead else "image-possible" if (a[5] or b[5]) else "unresolved"
        status[name]+=1
        if order:
            print(j,1,*map(int,v),name)
        dates[tag]["eligible"] += 1
        for col,f in zip(cols,v):
            if f:
                dates[tag][col]+=1
                sets[col].add(key)
        for length,fs in zip((280,250,89.037),(a,b,c)):
            for label,f in zip(("raw","gap","relative","reverse","quality","image"),fs):
                totals[length,label] += int(f)
    print("decisions",sorted(status.items()))
    for k in (280,250,89.037):
        print(k,"raw gap relative reverse both_usable image_possible",
              *(totals[k,z] for z in ("raw","gap","relative","reverse","quality","image")))
    fields = ["total","eligible"]+cols
    print("dates",*fields,"omit_raw omit_leads")
    pool = sum(dates.values(),Counter())
    for tag,v in sorted(dates.items()):
        print(tag,*(v[k] for k in fields),pool["raw"]-v["raw"],pool["all"]-v["all"])
    print("pooled",*(pool[k] for k in fields))
    assert all(pool[k]==len(sets[k]) for k in cols)
    assert all(sets[y] <= sets[x] for x,y in zip(cols,cols[1:6]))
    if order:
        assert len(order)==17
        w=pool["raw"]
        for counts in [(w,8),(w,1),(w,8,1)]:
            print("intersection",counts,max(0,sum(counts)-17*(len(counts)-1)), min(counts))
    return set(keys)


def main(root):
    p = root/"ble-track-forecast"
    for line in (p/"result.txt").read_text().splitlines()[:2]:
        _,kind,*scores=line.split()
        i,t,c = (D(s.split("=")[1]) for s in scores)
        print("control",kind,"raw",t<min(c,i),"margin",t+M<i and t<c)
    order = [r["utc"] for r in read(root/"ble-stable-pairs"/"shortlist.csv")]
    a = analyze("shortlist",read(p/"forecasts.csv"),order)
    b = analyze("comparison",read(p/"comparison.csv"))
    assert len(b)==126 and a.isdisjoint(b)


if __name__=="__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path("experiments"))
