"""Clock-adjusted connected components before pulse exclusions."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from math import floor
from pathlib import Path
from runpy import run_path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
PIN = "92127770ec797ec9c782581a13efea1c7bb73a03f0e3fb7972a1d9f038f4331d"


def components(path,helper):
    if sha256(helper.read_bytes()).hexdigest()!=PIN:
        raise ValueError("Check split.py")
    m = run_path(str(helper))
    old = m["M"]
    valid = {}
    for view in m["views"](path):
        key = view["tag"],view["t"][0]
        assert key not in valid
        valid[key] = dict(m["scores"](view),tracker="right" if view["tracker"] else "wrong")
    _,rows,_ = old["load"](path)
    confirmed = defaultdict(set)
    clock = {}
    for a,b in old["DEV"]+old["HELD"]:
        delta = old["offset"](rows,a,b)[0]
        clock[a],clock[b] = (delta,0) if a.startswith("sw078") else (0,-delta)
        for tag,ref,off in ((a,b,delta),(b,a,-delta)):
            confirmed[tag].update(k for k,v in old["outcomes"](rows,tag,ref,off).items() if v=="same")
    groups = defaultdict(list)
    for tag in clock:
        role = "dev" if tag in old["DEV"][0] else "held"
        for cl in old["clusters"](rows,tag):
            if old["ctype"](rows,cl)!="overlapping" or not confirmed[tag].issuperset(cl["rows"]):
                continue
            if any(rows[k]["maxici"]>1 for k in cl["rows"]):
                continue
            t = float(cl["t"][0])
            result = valid.pop((tag,round(t*1e6)),None)
            groups[role,tag[:5]].append((tag,t+clock[tag],cl["truth"],result))
    assert not valid
    out = {}
    for key,views in groups.items():
        labels = list(range(len(views)))
        for i,j in combinations(range(len(views)),2):
            a,x,*_ = views[i]
            b,y,*_ = views[j]
            if a!=b and abs(x-y)<=.3:
                left,right = labels[i],labels[j]
                labels = [left if z==right else z for z in labels]
        out[key] = [[v for v,k in zip(views,labels) if k==index] for index in sorted(set(labels))]
    return out


def summarize(role,date,clusters):
    views = [v for c in clusters for v in c]
    eligible = [[v for v in c if v[3]] for c in clusters]
    occupied = [c for c in eligible if c]
    def blocks(rows):
        return {(v[0][:5],floor(v[1]/600)) for v in rows}
    loads = Counter((c[0][0][:5],floor(min(v[1] for v in c)/600))
                    for c,e in zip(clusters,eligible) if e)
    row = dict(role=role,date=date,views=len(views),clusters=len(clusters),
               repeated=sum(len(c)>1 for c in clusters),
               ambiguous=sum(len({v[0] for v in c})<len(c) or
                             max(v[1] for v in c)-min(v[1] for v in c)>.3 for c in clusters),
               blocks=len(blocks(views)),crossing=sum(len(blocks(c))>1 for c in clusters),
               first_blocks=len(blocks(min(c,key=lambda v:v[1]) for c in clusters)),
               eligible=sum(map(len,occupied)),covered=len(occupied),
               covered_blocks=len(blocks(v for c in occupied for v in c)),
               block_loads=" ".join(map(str,sorted(loads.values()))),
               repeated_eligible=sum(len(c)>1 for c in occupied),
               missing=len(clusters)-len(occupied),
               partial=sum(0<len(e)<len(c) for e,c in zip(eligible,clusters)),
               complete=sum(len(e)==len(c) for e,c in zip(eligible,clusters)),
               reference_conflict=sum(len({v[2] for v in c})>1 for c in occupied))
    for method in ("pulse","tempo","tracker"):
        outcomes = [[v[3][method] for v in c] for c in occupied]
        for label in ("right","wrong"):
            row[method+"_"+label] = sum(set(z)=={label} for z in outcomes)
        row[method+"_conflict"] = sum({"right","wrong"}<=set(z) for z in outcomes)
        row[method+"_tie"] = sum("hold" in z for z in outcomes)
        row[method+"_credit"] = round(mean(z.count("right")/len(z) for z in outcomes),6) if outcomes else ""
    return row


if __name__=="__main__":
    data = components(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE/"split.py")
    rows = [summarize(*key,c) for key,c in sorted(data.items())]
    for role,n in (("dev",56),("held",13)):
        rows.append(summarize(role,"all",[g for (r,d),cs in data.items() if r==role for g in cs]))
        assert rows[-1]["views"]==n
    with (HERE/"views.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
