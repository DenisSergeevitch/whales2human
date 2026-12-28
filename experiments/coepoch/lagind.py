"""Sparse lag enumeration and exact integer controls for the AEON replay."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
M = run_path(str(HERE/"transfer.py"))
GROUPS = ("2022","2023","2024","georges2023")


def panels():
    groups,data = M["collect"]()
    pairs = {}
    for g in GROUPS:
        edges,cases,roster = groups[g]
        shared = defaultdict(int)
        for a,b,lone in cases:
            stage,_ = M["assess"]((a,b,lone),data,roster)
            key = frozenset((a,b))
            shared[key] = max(shared[key],stage)
        ends = defaultdict(set)
        for a,_ in edges:
            ends[a.recording].add(a)
        for rec,tracks in ends.items():
            if len(data.get(rec,[]))!=1:
                continue
            fit,kind,pool = data[rec][0]
            if fit<70 or kind=="other":
                continue
            mapped = M["crosswalk"](roster[rec],pool)
            for x,y in combinations([a for a in tracks if a.whale in mapped],2):
                u,v = mapped[x.whale],mapped[y.whale]
                if M["score"].together(x,y) and M["separated"](u,v):
                    lo,hi = sorted([int(u["whale"]),int(v["whale"])])
                    k = g,rec,lo,hi
                    assert lo<hi and k not in pairs
                    s = shared[frozenset((x,y))]
                    pairs[k] = "positive" if s==7 else "other" if s>=5 else "context"
    return pairs


def read(folder,pairs):
    import duckdb
    devices = {r["recorder"]:r["amar"] for r in M["table"]("recorders.csv")}
    streams = defaultdict(list)
    con = duckdb.connect()
    for line in (HERE/"lag-inputs.txt").read_text().splitlines():
        checksum,file = line.split()
        path = folder/file
        if sha256(path.read_bytes()).hexdigest()!=checksum:
            raise ValueError("unexpected parquet digest")
        amar = devices[path.stem]
        targets = {(r.split(".")[1],n) for _,r,i,j in pairs
                   if r.split(".")[0]==amar for n in (i,j)}
        con.execute("create or replace temp table wanted(recording varchar, whale smallint)")
        if not targets:
            continue
        con.executemany("insert into wanted values (?,?)",sorted(targets))
        query = """select recording, whale, second from read_parquet(?)
                   join wanted using(recording,whale) where not echo order by second"""
        for stamp,n,t in con.execute(query,[str(path)]).fetchall():
            streams[amar+"."+stamp,n].append(round(t*1000000))
    con.close()
    return streams


def fit(x,y):
    # For each possible lag keep only the last consumed y position.
    hits = Counter({0:0})
    last = defaultdict(lambda:-1)
    for t in x:
        used = set()
        for j in range(bisect_left(y,t-1005000),bisect_right(y,t+1005000)):
            d = y[j]-t
            for lag in range(max(-1000,-((5000-d)//1000)),min(1000,(d+5000)//1000)+1):
                if lag not in used and j>last[lag]:
                    last[lag] = j
                    hits[lag] += 1
                    used.add(lag)
    winner = min(hits,key=lambda k:(-hits[k],abs(k),k))
    return winner,hits[winner]


def count(x,y):
    # Units here are 1/40 microsecond. x has already been translated.
    start = n = 0
    for t in x:
        start = bisect_left(y,t-200000,start)
        if start<len(y) and y[start]<=t+200000:
            n += 1
            start += 1
    return n


def evaluate(x,y):
    if not x or not y:
        return "missing"
    a,b = max(x[0],y[0]),min(x[-1],y[-1])
    if b-a<60000000:
        return "short"
    mid = (a+b)*20
    first,second = ([[t for t in z if a<=t<=b and (40*t<mid)==early]
                     for z in (x,y)] for early in (True,False))
    m,n = min(map(len,first)),min(map(len,second))
    if min(m,n)<20:
        return "sparse"
    lag,hits = fit(*first)
    u = [40*(t+lag*1000)-mid for t in second[0]]
    v = [40*t-mid for t in second[1]]
    null = max(count(u,sorted((t+k*(b-a))%(20*(b-a)) for t in v)) for k in range(1,20))
    return lag,hits,m,count(u,v),n,null


def report(results):
    sets = {"development":{"2022"},"spent":set(GROUPS[1:])}
    sets.update({"omit-"+g:sets["spent"]-{g} for g,_,_ in M["score"].GROUPS if g!="2022"})
    for name,keep in sets.items():
        for panel in ("positive","other","shared","context","all"):
            rows = [r for g,p,r in results if g in keep and
                    (p==panel or panel=="all" or (panel=="shared" and p!="context"))]
            ok = [r for r in rows if isinstance(r,tuple)]
            a = [Fraction(h,m) for _,h,m,*_ in ok]
            b = [Fraction(z,n) for _,_,_,z,n,_ in ok]
            yield dict(panel=name,subset=panel,total=len(rows),eligible=len(ok),
                       missing=rows.count("missing"),short=rows.count("short"),sparse=rows.count("sparse"),
                       train_max=max(a,default=""),test_max=max(b,default=""),
                       weaker_max=max(map(min,a,b),default=""),
                       flags=sum(2*h>=m and 2*z>=n and z>c for _,h,m,z,n,c in ok))


if __name__=="__main__":
    if len(sys.argv)>2:
        sys.path.insert(0,sys.argv[2])
    pairs = panels()
    streams = read(Path(sys.argv[1]),pairs)
    digest = sha256()
    results = []
    for key in sorted(pairs):
        g,r,i,j = key
        value = evaluate(streams[r,i],streams[r,j])
        results.append((g,pairs[key],value))
        if isinstance(value,tuple):
            digest.update((",".join(map(str,key+value))+"\n").encode("ascii"))
    print("eligible digest",digest.hexdigest())
    rows = list(report(results))
    with (HERE/"lagind.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
