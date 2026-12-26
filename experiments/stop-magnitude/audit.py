"""Second implementation. One file at a time, direct counts on lists of timestamps."""
import csv
from collections import Counter, defaultdict
from datetime import date
import gzip
import hashlib
from itertools import chain, groupby
import json
from pathlib import Path
import sys
import duckdb
import numpy as np

HERE=Path(__file__).resolve().parent


def read(path):
    with (gzip.open(path,"rt") if path.suffix==".gz" else path.open()) as f:
        return list(csv.DictReader(f))


def ready(xs,k):
    blocks=xs[k-3:k]
    if min(map(len,blocks))<3 or blocks[2][-1][0]<5*k-2:
        return False
    times=[t for t,_ in chain.from_iterable(blocks)]
    gaps=[j-i for i,j in zip(times,times[1:])]
    return sum(.35<p<1.6 and .35<q<1.6 and abs(q-p)<q/5
               for p,q in zip(gaps,gaps[1:]))>=4


def evaluate(rows,n,mode,code,stamp,expected):
    trains=defaultdict(lambda:[[] for _ in range(n)])
    for _,time,az,level in rows:
        k=int(time//5)
        if 0<=k<n:
            j=round(az*10)%3600//120
            trains[j][k].append((time,round(level*10)))
    heads=defaultdict(set)
    active=defaultdict(set)
    for j,xs in trains.items():
        for k,block in enumerate(xs):
            if len(block)>=3 and block[-1][0]>=k*5+3:
                active[k].add(j)
                if 3<=k<n-2 and ready(xs,k+1):
                    heads[k+1].add(j)

    def number(j,k):
        return len(trains[j][k]) if j in trains else 0

    def wide(j,k):
        return sum(number(v%30,k) for v in [j-1,j,j+1])

    def history(j,k,length):
        return [number(j,i) for i in range(k-3,k-3+length)]

    for k,jj in heads.items():
        if len(jj)<2:
            continue
        for a in jj:
            if number(a,k):
                continue
            for immediate in mode:
                candidates=[b for b in jj if 4<=(a-b)%30<=26 and (immediate or b in active[k])]
                if not candidates:
                    continue
                length=3 if immediate else 4
                b=min(candidates,key=lambda v:(-sum(history(v,k,length)),v))
                pair={a,b}
                choices=[]
                for u,vv in heads.items():
                    if not (6<=abs(u-k)<=36 and pair<=vv and a in active[u]):
                        continue
                    if not immediate and b not in active[u]:
                        continue
                    old=history(a,u,3)+history(b,u,length)
                    new=history(a,k,3)+history(b,k,length)
                    if abs(old[-1]-new[-1])<=2:
                        choices.append((sum(abs(i-j) for i,j in zip(old,new)),abs(u-k),u))
                cost,_,z=min((c for c in choices if c[2]<k),default=(None,None,None))
                if immediate and z is None:
                    continue
                offset=int(not immediate)
                hit=number(b,k+offset)<2
                result={"drop":hit}
                if z is not None:
                    ctrl=number(b,z+offset)<2
                    result.update(earlier=z,distance=cost,control=ctrl,
                                  before=number(b,k-4)<2,prior=number(b,z-4)<2,
                                  wideA=wide(a,k)==0,wideB=wide(b,k+offset)<2,
                                  wideControl=wide(b,z+offset)<2)
                    if immediate:
                        a_time=trains[a][k-1][-1][0]
                        b_time=trains[b][k-1][-1][0]
                        hi=[max(v for _,v in trains[a][i]) for i in (k-2,k-1)]
                        result.update(order=(b_time>a_time)-(b_time<a_time),fade=hi[0]>=hi[1]+30,
                                      next=number(b,k+1)<2,nextControl=number(b,z+1)<2,
                                      both=hit and number(b,k+1)<2,bothControl=ctrl and number(b,z+1)<2)
                    else:
                        later=min((c for c in choices if c[2]>k),default=(0,0,None))[2]
                        result.update(zero=number(b,k+1)==0,zeroControl=number(b,z+1)==0)
                        if later is not None:
                            result.update(later=later,late=number(b,later+1)<2)
                key=(code,stamp,k,a,b)
                assert expected[immediate].pop(key)==result,key


def estimate(rows,reference):
    counts=Counter()
    for r in rows:
        if not r["earlier"]:
            continue
        stamp=r["recording"][:8]
        day=date(int(stamp[:4]),int(stamp[4:6]),int(stamp[6:]))
        w=day.toordinal()-day.weekday()
        counts[w,"N"]+=1
        counts[w,"A"]+=int(r["drop"])
        counts[w,"B"]+=int(r["control"])
    weeks=sorted({w for w,_ in counts})
    total,a,b=[sum(counts[w,key] for w in weeks) for key in "NAB"]
    assert [total,a,b]==[reference[x] for x in ("n","after","control")]
    ix=np.random.default_rng(2069).choice(len(weeks),size=(10000,len(weeks)))
    estimates=[]
    for draw in ix.tolist():
        block=[weeks[j] for j in draw]
        estimates.append(100*sum(counts[w,"A"]-counts[w,"B"] for w in block)/sum(counts[w,"N"] for w in block))
    limits=[round(x,6) for x in np.quantile(estimates,[.025,.975]).tolist()]
    assert limits==reference["ci"]
    print(f"{total} pairs in {len(weeks)} weeks, {a} versus {b}, limits {limits}")


def main(folder,out):
    if not __debug__:
        raise RuntimeError("Enable assertions")
    meta=HERE.parent/"whale-minutes"
    checked=[]
    for line in (HERE/"inputs.sha256").read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256(((folder if name.endswith(".parquet") else meta)/name).read_bytes()).hexdigest()==sha
        if name.endswith(".parquet"):
            checked.append(Path(name).stem)
    assert len(checked)==5
    days={(r["recorder"],r["day"]) for r in read(meta/"days.csv") if r["kind"]=="sperm"}
    expected,raw={},{}
    for immediate,label in [(False,"main"),(True,"immediate-main")]:
        raw[immediate]=read(out/(label+".csv"))
        expected[immediate]={(r["code"],r["recording"],int(r["k"]),int(r["A"]),int(r["B"])):
                             {k:int(v) for k,v in list(r.items())[5:] if v!=""} for r in raw[immediate]}
        assert len(expected[immediate])==len(raw[immediate])
    db=duckdb.connect()
    for code in checked:
        durations={r["recording"]:int(r["seconds"])//5 for r in read(meta/"recordings"/(code+".csv.gz"))
                   if float(r["fit"] or 0)>=70 and (code,r["recording"][:8]) in days}
        cur=db.execute("""select recording, second, bearing, loud from read_parquet(?)
            where khz<4.595 and loud>=12 and height between -30 and 30 order by recording,second""",
            [str(folder/(code+".parquet"))])
        stream=chain.from_iterable(iter(lambda:cur.fetchmany(50000),[]))
        for stamp,rows in groupby(stream,lambda r:r[0]):
            if stamp in durations:
                evaluate(rows,durations[stamp],(False,True),code,stamp,expected)
    assert not any(expected.values())
    print("All 11 digests, sources, primary-grid sector choices, controls and endpoint flags agree.")
    for immediate,label in [(False,"summary"),(True,"immediate")]:
        estimate(raw[immediate],json.loads((out/(label+".json")).read_text())["main"])


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
