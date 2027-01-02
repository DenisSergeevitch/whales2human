"""Exact date-state search for W04 terminal annotation checks (Python 3.10+)."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def read(s, digest):
    data = (HERE/f"w04-transfer-{s}.csv").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == digest
    return list(csv.DictReader(data.decode().splitlines()))


cases = read("cases","71aa89c761d3f69995dafb7bbffcacdb37212b0186289ee23790bb9ee556ac60")
dates = read("by-date","00b83d9c4c84136cede789a64ffd97f14317c1a65000dc792ab079351e32e195")
entries, weights = {}, Counter()
start = defaultdict(lambda:[0,0,0])
slots = 0
for r in cases:
    peers = r["peer_codas"].split()
    clicks = r["peer_clicks"].split()
    assert len(peers) == len(clicks) and int(r["seven"]) == int(int(r["clicks"])>=7)
    if not peers:
        continue
    day = (r["date"], r["location"])
    start[day][0] += 1
    for uid,n,kind in [(r["coda"],r["clicks"],"S")]+[(u,c,"M") for u,c in zip(peers,clicks)]:
        v = day,kind,int(n)
        assert entries.setdefault(uid,v)==v
        if kind=="S":
            assert weights[uid]==0
            weights[uid]=6
            start[day][1] += int(n)>=7
        else:
            slots += 1
            weights[uid] += 6//len(peers)
            start[day][2] += (int(n)>=7)*(6//len(peers))
table = {(r["date"],r["location"]):[int(r[k]) for k in ["matched","matched_seven","expected_sixths"]]
         for r in dates if int(r["matched"])}
assert table==dict(start)
assert (len(cases),len(start),slots,len(entries),*map(sum,zip(*start.values())))==(24,9,53,60,19,7,2)
rules = ("double","margin","omit","votes","any")


def add(d, stats):
    O,E,top,votes = stats
    x,y = d
    return O+x,E+y,max(top,6*x-y),votes+(6*x>y)-(6*x<y)


def holds(s):
    O,E,top,votes = s
    ok = [6*O>=2*E, 6*O-E>=18, 6*O-E>top, votes>0]
    return ok+[all(ok)]


def possible(binary, arm):
    return [u for u,(d,k,n) in sorted(entries.items())
            if k in arm and ((k=="S" and (n>=7 if binary else n==7))
                             or (k=="M" and (n<7 if binary else n==6)))]


def local(d, choices):
    # State -> cheapest and largest harmful sets giving that state
    _,x,y = start[d]
    states = {(x,y):{()}}
    for u in choices:
        if entries[u][0]!=d:
            continue
        new = defaultdict(set)
        for (a,b), group in states.items():
            for prev in group:
                new[a,b].add(prev)
                loc = (a-1,b) if entries[u][1]=="S" else (a,b+weights[u])
                new[loc].add(prev+(u,))
        states = {key:ends(w) for key,w in new.items()}
    return states


def ends(w):
    ranked = sorted(w,key=lambda q:(len(q),q))
    return {ranked[0],ranked[-1]}


def search(choices, group_by_date=False):
    # State stores total hits, total E in sixths, largest daily
    # excess in sixths and net number of positive minus negative days.
    states = {(0,0,-100,0):{()}}
    for d in sorted(start):
        actions = local(d,choices)
        if group_by_date:
            # All harmful changes within a day are monotone.
            base = tuple(start[d][1:])
            worst = min(actions,key=lambda pair:6*pair[0]-pair[1])
            actions = {base:{()}} if worst==base else {base:{()},worst:{(d[0]+"/"+d[1],)}}
        out = defaultdict(set)
        for s,old in states.items():
            for delta,new in actions.items():
                nxt = add(delta,s)
                for i in old:
                    for j in new:
                        out[nxt].add(i+j)
        states = {key:ends(v) for key,v in out.items()}
    return states


def show(binary):
    print("binary" if binary else "one click")
    for arm,by_day in [("SM",False),("S",False),("M",False),("SM",True)]:
        available = possible(binary,arm)
        states = search(available,by_day)
        print(arm, "dates" if by_day else "IDs", len(available),"vulnerable IDs")
        for j,name in enumerate(rules):
            bad = [(len(u),u,s) for s,sets in states.items() if not holds(s)[j] for u in sets]
            if bad:
                m,u,s = min(bad)
                print(name,m,*u,"->",s)
            else:
                print(name,"unreachable")
        if arm=="SM" and not by_day:
            m,u,s = max((len(u),u,s) for s,sets in states.items() if holds(s)[-1] for u in sets)
            verify = sorted(set(available)-set(u))
            print("minimum clean checks",len(verify),*verify,"->",s)
            print("checking just sharp hits enough", all(holds(t)[-1] for t in search(possible(binary,"M"))))


if __name__=="__main__":
    print("state = O, six times E, six times largest daily excess, date votes")
    print("start",next(iter(search([]))))
    show(False)
    show(True)
