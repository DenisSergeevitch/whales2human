"""Recount T-977 cases. Use high precision log differences and dual ridge."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal, localcontext
from functools import lru_cache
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
                   100*min(c["g"][:2])<tick for c in tri):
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


@lru_cache(None)
def deviations(g):
    with localcontext() as ctx:
        ctx.prec = 55
        zero = Decimal(0)
        eps = Decimal("1e-42")
        x = [Decimal(t).ln() for t in g]
        seq = [x[k]-sum(x[:k])/k for k in range(1,len(x))]
        e = [z if abs(z)>eps else zero for z in seq]
        n = len(e)
        mass = sum(map(abs,e))
        peak = max(map(abs,e))
        first = next(i for i,z in enumerate(e,1) if abs(abs(z)-peak)<eps)
        run = [sum(e[:i]) for i in range(1,n+1)]
        def average(values):
            return sum(values)/Decimal(n)
        def neighbour(f):
            return sum(f(a,b) for a,b in pairwise(e))/Decimal(n-1) if n>1 else 0
        return [float(t) for t in (
            average(abs(z) for z in e), average(e), e[-1], peak,
            average(z for z in e if z>0), average(-z for z in e if z<0),
            average(int(z>0) for z in e), abs(e[-1])/mass if mass else 0,
            Decimal(first)/n, average((i+1)*abs(z)/mass for i,z in enumerate(e)) if mass else 0,
            max(map(abs,run))/n, (max(0,*run)-min(0,*run))/n, average(map(abs,run))/n,
            neighbour(lambda a,b: a*b<0), neighbour(lambda a,b: abs(a-b)),
            max((abs(a-b) for a,b in pairwise(e)),default=0), neighbour(lambda a,b: abs(a)-abs(b)>eps)
        )]


def stat(g,j):
    return deviations(tuple(g))[j]


def design(case,j):
    (p,a,b),pa,ab,tick = case
    x = []
    for seq in (p,a):
        u = [log(v/tick) for v in seq]
        x.extend([log(len(seq)),log(sum(seq)/tick),u[0],u[-1],fmean(u),pstdev(u)])
    x.extend([log(pa/tick),log((pa-sum(p))/tick),stat(p,j)])
    return x+[stat(a,j)],stat(b,j)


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
        (base,_), (full,slope) = refit(15),refit(16)
        test = [design(c,j) for c in cases_by_date[day].values()]
        losses = []
        for i,(v,target) in enumerate(test):
            subs = [abs(target-full(v[:-1]+[other[0][-1]]))
                    for k,other in enumerate(test) if k!=i]
            losses.append([abs(target-t) for t in (base(v),full(v),median(y),v[-2])]+[fmean(subs)])
        out[day] = np.r_[np.mean(losses,axis=0),slope]
    return out


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import contextlib,io
    import online_pace as main
    table,root = map(Path,sys.argv[1:3])
    manifest = Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).with_name('inputs.sha256')
    src = records(table,root,manifest)
    for mode in ('full','thin','omit'):
        thin = mode=='thin'
        sel = {d:t for d,seq in src.items() if len(t:=cases(d,seq,thin))>=2}
        first = main.select(main.read(table,root,manifest),thin,False)
        if mode=='omit':
            del sel[date(2015,3,31)]
            del first['2015-03-31']
        rows = [main.row(d,*t) for d in first for t in first[d]]
        assert {(d,k) for d,k,*_ in rows}=={(d.isoformat(),k) for d in sel for k in sel[d]}
        examples = [(2,2),(2,2,2),(2,8,4),(2,8,1),(2,8,16),(8,2,16)]
        for d,seq in sel.items():
            for calls,*rest in seq.values():
                examples += list(map(tuple,calls))
        for g in set(examples):
            np.testing.assert_allclose(main.profile(g),deviations(g),atol=1e-12,rtol=0)
        for j in range(17):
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
                    seen[date.fromisoformat(v[4])] = np.array(v[6:12],float)
            assert checks.keys()==seen.keys()
            error = max(abs(seen[d]-checks[d]).max() for d in seen)
            assert error<1e-10
            print('checked',mode,main.KEYS[j],len(rows),len(seen),'max',error)
