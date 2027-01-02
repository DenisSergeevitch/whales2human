"""Dominica exchange alarms under a short same-tag role restriction."""
from collections import defaultdict, namedtuple
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D
import io
from pathlib import Path
import runpy
from statistics import mean
import sys

Row = namedtuple("Row", "pace key letters tag role onset day")


def eligible(folder):
    audit = runpy.run_path(str(Path(__file__).resolve().parents[1]/"spectrum-export"/"audit.py"))
    with redirect_stdout(io.StringIO()):
        data, _ = audit["data"](folder)
    with (folder/"time.csv").open(encoding="utf-8-sig", newline="") as stream:
        tags = {int(r["codaNUM2018"]): r for r in csv.DictReader(stream)}
    for day, key, text, gaps in data:
        if len(text) < 5 or not all(map(audit["valid"], gaps[:4])):
            continue
        r = tags[key]
        yield Row(D(r["ICI1"])+D(r["ICI2"]), key, text, r["Tag"], int(float(r["Focal"])),
                  D(r["TsTo"] or "NaN"), day)


def near(a, b):
    return (a.tag == b.tag and a.role == b.role and a.onset.is_finite()
            and b.onset.is_finite() and abs(a.onset-b.onset) <= 60)


def pairs(rows, local):
    groups = defaultdict(list)
    for r in rows:
        key = (r.day, len(r.letters))
        if local:
            if not r.onset.is_finite():
                continue
            key += (r.tag, r.role)
        groups[key].append(r)
    for group in groups.values():
        group.sort()
        i = 0
        while i+1 < len(group):
            a, b = group[i:i+2]
            if b.pace <= D("1.10")*a.pace and (not local or near(a,b)):
                yield a,b
                i += 1
            i += 1


def alarm(a,b,method):
    if method == "boundary":
        return a[2] != b[3]
    majority = "a" if a[:3].count("a") >= 2 else "i"
    return majority not in b[3:5]


def main(folder):
    rows = list(eligible(folder))
    base = list(pairs(rows, False))
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("panel method day_ordinal eligible pairs intact swapped intact_rate swap_rate gain omit_min omit_max".split())
    days = sorted({r.day for r in rows})
    for panel, roster in [("base",base), ("subset",[(a,b) for a,b in base if near(a,b)]),
                          ("local",list(pairs(rows,True)))]:
        assert len({r.key for p in roster for r in p}) == 2*len(roster)
        for method in ("majority","boundary"):
            daily = []
            for idx, day in enumerate(days, 1):
                calls = [(x.letters,y.letters) for a,b in roster if a.day==day for x,y in ((a,b),(b,a))]
                n = len(calls)
                f = sum(alarm(x,x,method) for x,y in calls)
                s = sum(alarm(x,y,method) for x,y in calls)
                rates = [f/n,s/n,(s-f)/n] if n else []
                if n:
                    daily.append((n//2,f,s,*rates))
                out.writerow([panel,method,idx,sum(r.day==day for r in rows),n//2,f,s,
                              *([f"{z:.6f}" for z in rates] if n else [""]*3),"",""])
            if daily:
                p,f,s,i,j,g = zip(*daily)
                leave = [(sum(g)-z)/(len(g)-1) for z in g] if len(g)>1 else []
                out.writerow([panel,method,"all",len(rows),sum(p),sum(f),sum(s),
                              *(f"{z:.6f}" for z in (mean(i),mean(j),mean(g))),
                              *([f"{min(leave):.6f}",f"{max(leave):.6f}"] if leave else ["",""])])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
