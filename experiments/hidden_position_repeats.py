"""Post hoc CETI23 row sensitivity using T-986's audio overlap pairs."""
from decimal import Decimal
from itertools import combinations, pairwise, accumulate
import csv
from pathlib import Path
import sys

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))


# T-986. Filename suffix, both worksheet rows from one, shared windows of seven.
AUDIO = {
    ("037",7,47,7), ("037",30,70,7), ("038",9,10,3), ("203b",4,5,2),
    ("224",5,53,7), ("224",7,55,7), ("224",16,64,7), ("224",18,66,7),
    ("224",30,78,6), ("224",42,90,7),
}


# Additional annotation-only check, no S05 waveform comparison.
BIRTH = {
    ("278",633,634,7), ("279",1262,1263,7), ("287",2762,2763,7),
    ("283",2005,2006,6), ("279",1036,1037,1), ("279",1242,1243,1),
    ("292",4792,4793,1),
}


def birth_times(records, source):
    expected = {(name,i):tuple(g) for name,i,g in records}
    times = {}
    with source.open(encoding="utf-8-sig",newline="") as stream:
        for i,row in enumerate(csv.DictReader(stream),2):
            key = row["Recording"],i
            if key in expected:
                g = tuple(Decimal(row[f"ICI{j}"]) for j in range(1,7))
                assert g==expected[key]
                times[key] = tuple(accumulate(g,initial=Decimal(row["TfS"])))
    assert len(times)==len(expected)==386
    return times


def remote_times(records, inventory):
    """Match worksheet locations directly. Read only pinned source files."""
    lookup = {(name,i):tuple(gaps) for name,i,gaps in records}
    assert len(lookup)==146
    times = {}
    for old,path in inventory:
        if old or not path.stem.startswith("CETI23"):
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i,row in enumerate(sheet.get_rows(),1):
            key = path.stem,i
            if key in lookup:
                v = tuple(Decimal(str(c.value)) for c in row if c.ctype==2)[:7]
                assert tuple(b-a for a,b in pairwise(v))==lookup[key]
                times[key] = v
    assert times.keys()==lookup.keys()
    return times


def screens(records, times, expected):
    count = len({(k[0],t) for k,v in times.items() for t in v})
    print("locations",len(records),7*len(records),count)
    hits, exact, shared = set(),set(),set()
    for left,right in combinations(sorted(times),2):
        if left[0]!=right[0]:
            continue
        same = len(set(times[left]) & set(times[right]))
        if same:
            print("overlap",left[0],left[1],right[1],same)
            hits.add((left[0].split("-")[1],left[1],right[1],same))
            shared.add(right)
            if times[left]==times[right]:
                exact.add(right)
    assert hits==expected
    # Disjoint pairs imply that dropping the later rows retains one per component.
    assert len({(name,i) for name,a,b,k in hits for i in (a,b)})==2*len(hits)
    assert len(exact)==sum(t[-1]==7 for t in hits) and len(shared)==len(hits)
    for label,excluded in [("original",set()), ("unique",exact), ("separate",shared)]:
        yield label,[i for i,(name,line,gaps) in enumerate(records) if (name,line) not in excluded]


def run(paths):
    import hidden_position_transfer as transfer

    groups = transfer.load(paths)
    for key in ("CETI23","S05"):
        print("block",key)
        data = groups[key]
        times = (remote_times(data,transfer.inventory(paths)) if key=="CETI23"
                 else birth_times(data,paths[0]))
        for label,idx in screens(data,times,AUDIO if key=="CETI23" else BIRTH):
            checked = transfer.evaluate(label,[data[i] for i in idx])
            print("checked",label,checked)


if __name__=="__main__":
    run(list(map(Path,sys.argv[1:])))
