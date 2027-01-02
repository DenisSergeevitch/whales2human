"""Separate recount from the published columns without importing compare.py."""
from datetime import date
from pathlib import Path
from hashlib import sha256
from collections import defaultdict

root = Path(__file__).resolve().parents[1]/"twilight/pieces"
start = date(2018,11,6).toordinal()
stop = date(2019,5,6).toordinal()
expected = [-210,-150,-60,-45,-30,-15,75,135]


def tally(file,digest):
    raw = (root/file).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw.replace(b"\n", b"\r\n")).hexdigest()!=digest:
        raise ValueError(file)
    by_day = defaultdict(list)
    for line in raw.decode().splitlines()[1:]:
        offset,day,sec,count,*_ = line.split(",")
        slot = round(100*float(offset))
        val = int(float(count)>=3)*(1 if slot<-100 or slot>0 else -1)
        by_day[date.fromisoformat(day).toordinal()].append((slot,float(sec),val))
    return {d:sum(v for _,_,v in group) for d,group in by_day.items()
            if sorted(s for s,_,_ in group)==expected and min(t for _,t,_ in group)>0}


x = tally("dep02_s3.csv","742026c248cb4e24d245d3f71bfa3e4603b8b40e4ba658cfabd34b32f70826f7")
y = tally("dep02_s9_2.csv","8d06a38ab48dd587e1c354c40a7a9c157ed618161f794d43701010c00588f253")
wins = losses = ties = paired = matched = swapped = 0
for base in range(start,stop+1,4):
    valid = False
    score = 0
    for i in (base,base+2):
        j = i+1
        if j>stop or not all(d in x and d in y for d in (i,j)):
            continue
        valid = True
        paired += 1
        same = x[i]*y[i]+x[j]*y[j]
        other = x[i]*y[j]+x[j]*y[i]
        matched += same
        swapped += other
        score += same-other
    if valid:
        wins += score>0
        losses += score<0
        ties += score==0
print("pairs W L T products",paired,wins,losses,ties,matched,swapped)
for weight in (1,3):
    ways = [1]
    for _ in range(wins+losses):
        ways = [a+weight*b for a,b in zip(ways+[0],[0]+ways)]
    if weight==1:
        print("tail",sum(ways[wins:])/sum(ways))
        accepted = [k for k in range(len(ways))
                    if 20*sum(ways[k:])<=sum(ways) and k-1>wins+losses-k]
    print("first passing count, probability",min(accepted,default=None),
          sum(ways[k] for k in accepted)/sum(ways))
