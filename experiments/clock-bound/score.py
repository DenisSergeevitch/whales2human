"""Bounds for two first-to-last click spans on a shared one-second clock."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import sys


def load(path, pin):
    assert sha256(Path(path).read_bytes()).hexdigest() == pin
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def similar(a,b,threshold):
    return a[1] == b[1] and max(abs(x-y) for x,y in zip(a[2],b[2])) <= threshold


def roster(rows, marks):
    bydate = defaultdict(set)
    for i,r in rows.items():
        bydate[r["date"]].add(i)
    clock = defaultdict(list)
    for r in marks:
        clock[r["time"][:10]].append(r)
    for day, entries in sorted(clock.items()):
        if day >= "2013" or any(e["gaps"] == "doubled" for e in entries):
            continue
        ids = [int(e["row"]) for e in entries]
        complete = set(ids) == bydate[day] and len(ids) == len(set(ids)) and all(
            e["step_s"] == "1" and e["note"] != "year differs" for e in entries)
        kept = []
        groups = defaultdict(list)
        for e in sorted(entries,key=lambda r:r["time"]):
            if e["note"] == "year differs":
                continue
            row = rows[int(e["row"])]
            assert row["coda_number"] == e["coda_number"]
            tm = datetime.fromisoformat(e["time"])
            t = tm.hour*3600+tm.minute*60+tm.second
            n = int(row["nclicks"])
            gaps = [Decimal(x) if x not in ("","NA","#N/A") else Decimal(0)
                    for x in (row[f"ICI{k}"] for k in range(1,31))]
            dur = sum(gaps[:n-1]) if 2 <= n <= 31 and min(gaps[:n-1]) > 0 else None
            event = t,n,tuple(map(float,gaps)),dur,row["coda_type"].strip()
            if n >= 4 and any(t-v[0] <= 2 and similar(event,v,.001) for v in kept[-30:]):
                continue
            kept.append(event)
            if event[-1] not in ("","#N/A"):
                groups[t].append(event)
        yield day,complete,groups


def count(groups,delta,guard):
    totals = Counter(days=1)
    for t,events in groups.items():
        pairs = product(events,groups.get(t+1,())) if delta else combinations(events,2)
        forced = size = 0
        for a,b in pairs:
            if guard and a[1] >= 3 and similar(a,b,.010):
                continue
            if a[3] is None or b[3] is None:
                totals["missing"] += 1
                continue
            slack = 1+delta-(a[3] if delta else min(a[3],b[3]))
            match = a[-1] == b[-1]
            size += 1
            forced += slack <= 0
            totals["same"] += match
            totals["same_forced"] += match and slack <= 0
            totals["boundary"] += slack == 0
            totals["over100"] += slack > Decimal(".1")
            totals["over500"] += slack > Decimal(".5")
        totals["pairs"] += size
        totals["forced"] += forced
        totals["units"] += int(size>0) if delta else size
        totals["forced_units"] += int(size>0 and forced==size) if delta else forced
    totals["possible"] = totals["pairs"] - totals["forced"]
    return totals


cols = "days units forced_units pairs missing forced boundary possible over100 over500 same same_forced".split()


def show(label,delta,c):
    print(label,delta,*(c[k] for k in cols))


if __name__ == "__main__":
    rows = load(sys.argv[1],"96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    stamps = load(sys.argv[2],"8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01")
    data = list(roster(dict(enumerate(rows,1)),stamps))
    print("screen delta",*cols)
    for delta in [0,1]:
        for label in ["main","complete","guard","five"]:
            total = Counter()
            for day,complete,groups in data:
                if label == "complete" and not complete:
                    continue
                c = count(groups,delta,label=="guard")
                if c["units"] < (5 if label=="five" else 1):
                    continue
                total.update(c)
                if label=="main":
                    show(day,delta,c)
            show(label,delta,total)
