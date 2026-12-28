"""Alternative calculation. Rebuild blocks, then advance simultaneous lines directly."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal as D
from itertools import groupby
from pathlib import Path
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[1]
EPS = D(".002")
ECHO = {i+2 for i in (899,900,901,902,3783,3784,3785,3786,3798,3799)}


def rebuild(path, name, echoes=False):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        all_rows = list(enumerate(csv.DictReader(stream), 2))
    if name == "S19A":
        allowed = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()
        all_rows = [(i,r) for i,r in all_rows if r["Tag"][2:] in allowed]
        def key(x):
            return x[1]["Tag"], D(x[1]["TsTo"])
    else:
        def key(x):
            return (x[1]["deployment"],x[1]["file"]), D(x[1]["start"])

    grouped = sorted(all_rows, key=key)
    result = []
    previous = None
    for (file, start), rows in groupby(grouped, key=key):
        same = list(rows)
        if len(same)>1:
            previous = None
            continue
        i, r = same[0]
        if name == "S19A":
            if r["Focal"] not in ("1.0","0.0") or (echoes and i in ECHO):
                previous = None
                continue
            minute = file, r["REC"]
            day = "sw090a+091a" if file in ("sw090a","sw091a") else file
            clock = start
            count = int(D(r["nClicks"]))
            if any(not r.get(f"ICI{j}") for j in range(1,count)):
                previous = None
                continue
            gaps = [D(r[f"ICI{j}"]) for j in range(1,count)]
        else:
            clock = D(r["clock"])
            day = datetime.fromtimestamp(int(clock), timezone.utc).date().isoformat()
            if name == "SRHGOM" and "_s9" in file[0] and day >= "2020-04-02":
                previous = None
                continue
            count = int(r["clicks"])
            gaps = [D(x)*D(".001") for x in r["gaps"].split()]
            minute = file, (start//75 if name == "SPIPAN200" else 0)
            if name == "SPIPAN200" and (start+sum(gaps))//75 != start//75:
                previous = None
                continue
        if count < 2 or len(gaps) != count-1 or min(gaps)<D(".015"):
            previous = None
            continue
        if (not previous or (day,minute) != previous[:2] or start > previous[2]+10
                 or abs(clock-previous[3]-(start-previous[2]))>EPS):
            result.append((day,[]))
        previous = day,minute,start,clock
        marks = tuple(start+sum(gaps[:j]) for j in range(count))
        result[-1][1].append((i,marks))
    return result


def remove_close(panel):
    result = []
    for day, block in panel:
        marked = set()
        points = sorted((t,k) for k,x in block for t in x)
        for (t,a),(u,b) in zip(points,points[1:]):
            if u-t <= EPS:
                # All intervals in one row are at least 15 ms.
                assert a!=b
                marked.update((a,b))
        for keep, part in groupby(block, key=lambda p:p[0] not in marked):
            if keep:
                result.append((day,list(part)))
    return result


def fit(rows, k, relaxed=False, zero_only=False):
    # End slot = first legal successor position, 0 when already available.
    # A negative count records that another count intervened.
    states = {((0,0),)*k:0}
    starts = [x[0] for x in rows]
    for i, (_,end,n) in enumerate(rows):
        slot = bisect_left(starts,end-EPS) if relaxed else bisect_right(starts,end)
        new_line = (slot if slot>i+1 else 0,n)
        nxt = {}
        for tails,value in states.items():
            future = [(s if s>i+1 else 0, c if c==n else -abs(c)) for s,c in tails]
            for j,(s,c) in enumerate(tails):
                if s:
                    break
                if j and tails[j-1] == (s,c):
                    continue
                cost = value + (c == -n)
                if cost and zero_only:
                    continue
                key = tuple(sorted(future[:j]+future[j+1:]+[new_line]))
                nxt[key] = min(cost,nxt.get(key,cost))
        if not nxt:
            return None
        states = nxt
    return min(states.values())


def independent(rows, relaxed):
    k = 1
    while (a := fit(rows,k,relaxed)) is None:
        k += 1
    b = fit(rows,k+1,relaxed) if a else 0
    j = k
    while fit(rows,j,relaxed,True) is None:
        j += 1
    return k,j,a,b


def one(panel, name):
    for variant, blocks in [('main',panel),('screen',remove_close(panel)),('relaxed',panel)]:
        total = [0]*6
        digest = hashlib.sha256()
        for day, block in blocks:
            rows = [(x[0],x[-1],len(x)) for _,x in block]
            k,j,a,b = independent(rows, variant=='relaxed')
            digest.update(str(([i for i,_ in block], k, j, a, b)).encode("ascii"))
            total = [u+v for u,v in zip(total,(len(rows),1,k,j,a,b))]
            if name == "S19A" and variant == "screen" and b:
                counts = [0,0]
                for pos,(t,u,c) in enumerate(rows):
                    more = rows[:pos]+[(t,u,c+1)]+rows[pos+1:]
                    fewer = rows[:pos]+rows[pos+1:]
                    for h, trial in enumerate((more,fewer)):
                        counts[h] += fit(trial,k+1,zero_only=True)==0
                print("repairs", block[0][0], len(rows), *counts)
        print(name, variant, *total)
        print(name,variant,"signature",digest.hexdigest())


if __name__ == "__main__":
    p = Path(sys.argv[1])
    one(rebuild(p,"S19A"),"S19A")
    one(rebuild(p,"S19A",True),"echo-removed")
    for name, rel in [("SRHGOM","gulf-mended/gulf-fast-start"),
                      ("SPIPAN200","deep-callers/mended")]:
        one(rebuild(ROOT/rel/"whole.csv",name),name)
