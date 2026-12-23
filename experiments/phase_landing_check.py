"""Exact phase distances with the decimal reader and dual ridge from T-984."""

import sys
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise, accumulate
from fractions import Fraction
from math import log
from pathlib import Path
from statistics import fmean, pstdev, median

import numpy as np
import xlrd


def worksheet_rows(path):
    """Pin only S04 worksheet digests and names, independent of row order."""
    rows = []
    for line in path.read_text(encoding='utf-8').splitlines():
        fields = line.split(maxsplit=1)
        if len(fields) == 2 and fields[1].startswith('S04/') and fields[1].endswith('.xls'):
            rows.append(tuple(fields))
    payload = ''.join(f'{digest} {name}\n' for digest, name in sorted(rows))
    if sha256(payload.encode()).hexdigest() != 'cf634e3466f079769b46773121ed27d02d9109a48bef70333670b24839554ad1':
        raise ValueError('Check the 27 S04 worksheet entries')
    return rows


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
    for hashval, filename in worksheet_rows(manifest):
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
    x = []
    periods = []
    for seq in (p,a):
        u = [log(v/tick) for v in seq]
        x.extend([log(len(seq)),log(sum(seq)/tick),u[0],u[-1],fmean(u),pstdev(u)])
        periods.append((seq[0],seq[-1],Fraction(median(seq)),Fraction(sum(seq),len(seq)))[j//4])
    def distance(delta,denom):
        frac = Fraction(delta,denom)%1
        return min(frac,1-frac)
    start = pa-sum(p)
    first = distance(start,periods[0])
    final = distance(start+sum(a),periods[0])
    x.extend([log(pa/tick),log(start/tick),*[log(t/tick) for t in periods],float(first),float(first-final)])
    def focus(elapsed,period):
        errors = [distance(t,period) for t in accumulate(b,initial=elapsed)]
        return (errors[0],errors[-1],sum(errors[1:-1])/(len(errors)-2),max(errors))[j%4]
    return x,float(focus(start+ab,periods[0])-focus(ab-sum(a),periods[1]))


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
        (base,_), (full,slope) = refit(17),refit(18)
        test = [design(c,j) for c in cases_by_date[day].values()]
        losses = []
        for i,(v,target) in enumerate(test):
            def error(t):
                return abs(target-min(.5,max(-.5,t)))
            subs = [error(full(v[:-1]+[other[-1]])) for k,(other,_) in enumerate(test) if i!=k]
            losses.append([error(t) for t in (base(v),full(v),median(y),0)]+[fmean(subs)])
        out[day] = np.r_[np.mean(losses,axis=0),slope]
    return out


if __name__=='__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import contextlib,io
    import phase_landing as main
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
                    seen[date.fromisoformat(v[4])] = np.array(v[6:12],float)
            assert checks.keys()==seen.keys()
            error = max(abs(seen[d]-checks[d]).max() for d in seen)
            assert error<1e-10
            print('checked',mode,main.KEYS[j],len(rows),len(seen),'max',error)
