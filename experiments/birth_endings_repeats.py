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
    import birth_endings as base
    import birth_endings_check as check

    train = {}
    for key,path in zip(("S01","S02"),paths):
        train.update(base.read(key,path,set()))
    data = base.extension(paths,train)[0]
    verify = check.additions(paths)
    sources = check.readers(paths)
    for key in ("CETI23","S05"):
        print("block",key)
        test = data[key]
        records = [(name,i,a+b) for name,i,a,b in zip(*test[:2],*test[4:])]
        times = (remote_times(records,base.inventory(paths)) if key=="CETI23"
                 else birth_times(records,paths[2]))
        groups = list(screens(records,times,AUDIO if key=="CETI23" else BIRTH))
        evaluate(test,verify[key],records,groups,train,sources)


def evaluate(test,other,records,groups,train,sources):
    import numpy as np
    import birth_endings as base
    import birth_endings_check as check
    for j in (0,1,3,4,5):
        np.testing.assert_array_equal(test[j],other[j])
    clock = []
    for _,_,g in records:
        ms = [1000*t for t in g]
        assert min(ms)>=1 and check.clock(ms)==base.change(ms)
        clock.append([float(t) for t in base.change(ms)[1]])
    for label,idx in groups:
        print("panel",label,len(idx),"files",len({records[i][0] for i in idx}),
              "events",*test[3][idx].sum(0),"clock",*np.round(np.mean(np.array(clock)[idx],0),9),
              "count",*np.round(np.sum(np.array(clock)[idx],0),6))

    forecasts = 0
    for src,data in train.items():
        nearest = base.donors(data,test)[:,0]
        alternate = check.verify(sources[src],other)[:,0]
        np.testing.assert_allclose(nearest,alternate,rtol=0,atol=1e-10)
        for j,task in enumerate(base.TASKS):
            p,beta = base.model(data,test,j)
            k = 30 if j==0 else 14
            x,z = [np.c_[m[:,:k],m[:,30+j]] for m in (sources[src][2],other[2])]
            y = sources[src][3][:,j]
            b,_ = check.ridge(x[:,:-1],y,z[:,:-1])
            f,slope = check.ridge(x,y,z)
            assert abs(beta-slope)<1e-9
            q = np.c_[b,f,np.full(len(z),y.mean()),alternate[:,j]]
            losses = (np.c_[p,nearest[:,j]]-test[3][:,j,None])**2
            for label,idx in groups:
                means = losses[idx].mean(0)
                alt = ((q[idx]-other[3][idx,j,None])**2).mean(0)
                np.testing.assert_allclose(means,alt,atol=1e-9,rtol=0)
                print("loss",label,src,task,*np.round(means,9))
            forecasts += len(z)
    print("checked forecasts before subsetting",forecasts)


if __name__=="__main__":
    run(list(map(Path,sys.argv[1:])))
