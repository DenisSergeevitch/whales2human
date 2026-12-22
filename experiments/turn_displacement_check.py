"""Independent landmark calculation with T-1007 decimal reader and dual ridge."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
from statistics import fmean, pstdev, median

import numpy as np
import xlrd


def may_rows(manifest):
    # Only these 27 named recordings belong to the study.
    clips = {
        'sw140a': (2, 3, 15, 16),
        'sw140b': (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38),
        'sw143a': range(1, 10),
    }
    wanted = {f'S04/{tag}_Coda_{i}.xls' for tag in clips for i in clips[tag]}
    expected = '95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c'
    rows = []
    for line in manifest.read_text(encoding='utf-8').splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] in wanted:
            rows.append((parts[1], parts[0]))
    rows.sort()
    canonical = ''.join(f'{h}  {path}\n' for path, h in rows)
    if sha256(canonical.encode()).hexdigest() != expected:
        raise ValueError(f'Changed or missing entries in {manifest.name}')
    return [(h, path) for path, h in rows]


def records(table, root, manifest):
    digest = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if sha256(table.read_bytes()).hexdigest() != digest:
        raise ValueError("Expected the pinned S19A data")
    dates = defaultdict(list)
    with table.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            year = int(r["Date"][-4:])
            day = date(year, 1, 1) + timedelta(days=int(r["Tag"][2:5])-1)
            name = int(r["IDN"])
            focal = (r["Focal"], r["Whale"]) == ("1.0", "1") and name > 0
            other = (r["Focal"], r["Whale"], name) == ("0.0", "2", 0)
            n = int(r["nClicks"])
            gaps = []
            if 3 <= n <= 41:
                gaps = [round(Decimal(r[f"ICI{j}"] or "0")*10**7) for j in range(1, n)]
                if any(t <= 0 for t in gaps):
                    gaps = []
            dates[day].append(dict(tag=r["Tag"], rec=r["REC"], row=i, first=round(Decimal(r["TsTo"])*10**7),
                                   g=gaps, wearer=focal, other=other, animal=name))
    sheets = 0
    for hashval, filename in may_rows(manifest):
        path = root / filename
        if sha256(path.read_bytes()).hexdigest() != hashval:
            raise ValueError(path.name)
        book = xlrd.open_workbook(str(path))
        sheet = book.sheet_by_name(book.sheet_names()[0])
        day = date(2018, 1, 1) + timedelta(days=int(path.stem[2:5])-1)
        for j in range(1, sheet.nrows):
            marks = [round(sheet.cell_value(j, k)*60000) for k in range(4, sheet.ncols)
                     if sheet.cell_value(j, k) != ""]
            flag = sheet.cell_value(j, 1)
            dates[day].append(dict(tag=path.stem[:6], rec=path.stem, row=j+1, first=marks[0],
                                   g=[b-a for a, b in pairwise(marks)], wearer=flag == 1,
                                   other=flag == 0, animal=1))
        sheets += 1
    assert sheets == 27
    return dates


def cases(day,rows,thin):
    may = day.year==2018
    tick = 60000 if may else 10**7
    weights = Counter(r["tag"] for r in rows if r["wearer"] and r["animal"]!=9999
                      and r["g"] and "_" in r["rec"])
    tag = min((r["tag"] for r in rows),key=lambda t:(-weights[t],t))
    recordings = defaultdict(list)
    for c in rows:
        if may or (c["tag"]==tag and "_" in c["rec"]):
            recordings[c["rec"]].append(c)
    queue = []
    for rec,group in recordings.items():
        if rec in ("sw140b_Coda_27","sw143a_Coda_8"):
            continue
        seq = sorted(group,key=lambda r:r["first"])
        onsets = [r["first"] for r in seq]
        for k in range(2,len(seq)):
            p,a,b = tri = seq[k-2:k+1]
            if not (p["wearer"] and a["other"] and b["wearer"]):
                continue
            if p["animal"]!=b["animal"] or p["animal"]==9999:
                continue
            if any(onsets.count(c["first"])!=1 or len(c["g"])<2 or
                   100*min(c["g"])<tick for c in tri):
                continue
            pa = a["first"]-p["first"]
            ab = b["first"]-a["first"]
            if pa<=sum(p["g"]) or max(pa,ab)>30*tick:
                continue
            if 20*(ab-sum(a["g"]))<tick:
                continue
            if any(c["tag"]!=v["tag"] and (may or c["wearer"] and v["wearer"])
                   and len(c["g"])==len(v["g"])
                   and 500*max(abs(x-y) for x,y in zip(c["g"],v["g"]))<tick
                   for c in tri for v in rows):
                continue
            key = (rec,*(r["row"] for r in tri))
            order = (rec,b["first"]) if may else (b["first"],rec)
            queue.append((order,key,tuple(c["g"] for c in tri),pa,ab,tick))
    seen,output = set(),{}
    for order,key,*case in sorted(queue):
        items = {(key[0],i) for i in key[1:]}
        if thin and seen & items:
            continue
        seen |= items
        output[key] = case
    return output



def design(case,j):
    (p,a,b),pa,ab,tick = case
    features = []
    for seq in (p,a):
        v = [log(t/tick) for t in seq]
        features.extend([log(len(seq)),log(sum(seq)/tick),v[0],v[-1],fmean(v),pstdev(v)])
    def marks(g):
        return np.cumsum([0,*g]).tolist()
    origin,landmark = divmod(j,4)
    u,v = (marks(g)[[0,1,-2,-1][origin]] for g in (p,a))
    x,y,z = (marks(g)[[1,2,-2,-1][landmark]] for g in (p,a,b))
    drift = (ab-pa)+(u-v)
    # Compare differences before and after moving the two recipient clocks.
    delta = abs(ab-v-pa+u)-abs((ab-v+z)-(pa-u+x))
    direction = (drift>0)-(drift<0)
    features.extend([log(pa/tick),log((pa-sum(p))/tick),(pa-u)/tick,(ab-v)/tick,
                     drift/tick,abs(drift)/tick,direction,y/tick,x/tick,direction*(x-y)/tick])
    return features,delta/tick


def score(cases_by_date,j):
    out = {}
    for day in cases_by_date:
        train = [design(c,j) for d,seq in cases_by_date.items() if d!=day and d.year<2018
                 for c in seq.values()]
        x,y = map(np.array,zip(*(a[:2] for a in train)))
        def refit(num):
            # Dual form with one coefficient per training case.
            mu = x[:,:num].mean(0)
            s = x[:,:num].std(0)
            s[s<1e-12] = 1
            z = (x[:,:num]-mu)/s
            alpha = np.linalg.solve(z@z.T+10*np.eye(len(z)),y-y.mean())
            return (lambda v: y.mean()+((v[:num]-mu)/s)@z.T@alpha), (z.T@alpha)[-1]
        (base,_), (full,slope) = refit(21),refit(22)
        test = [design(c,j) for c in cases_by_date[day].values()]
        losses = []
        for i,(v,target) in enumerate(test):
            bound = v[-5]
            trial = bound-abs((v[15]+v[19])-(v[14]+v[20]))
            def error(t):
                return abs(target-min(bound,t))
            subs = [error(full(v[:-1]+[other[-1]])) for k,(other,_) in enumerate(test) if i!=k]
            losses.append([error(t) for t in (base(v),full(v),median(y),0,trial)]+[fmean(subs)])
        out[day] = np.r_[np.mean(losses,axis=0),slope]
    return out


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import contextlib,io
    import turn_displacement as main
    table,root = map(Path,sys.argv[1:3])
    manifest = Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name('inputs.sha256')
    src = records(table,root,manifest)
    for mode in ('full','thin'):
        thin = mode=='thin'
        sel = {d:t for d,seq in src.items() if len(t:=cases(d,seq,thin))>=2}
        first = main.select(main.read(table,root,manifest),thin,False)
        rows = [main.row(d,*t) for d in first for t in first[d]]
        assert {(d,k) for d,k,*_ in rows}=={(d.isoformat(),k) for d in sel for k in sel[d]}
        for j in range(16):
            checks = score(sel,j)
            stream = io.StringIO()
            with contextlib.redirect_stdout(stream):
                main.evaluate([r for r in rows if r[0] not in main.MAY],'early',main.KEYS[j],j,thin)
                train = np.array([r[0] not in main.MAY for r in rows])
                for label in main.MAY:
                    main.evaluate(rows,label,main.KEYS[j],j,thin,train)
            seen = {}
            for line in stream.getvalue().splitlines():
                if line.startswith('day '):
                    v = line.split()
                    seen[date.fromisoformat(v[4])] = np.array(v[6:13],float)
            assert checks.keys()==seen.keys()
            error = max(abs(seen[d]-checks[d]).max() for d in seen)
            assert error<1e-10
            print('checked',mode,main.KEYS[j],len(rows),len(seen),'max',error)
