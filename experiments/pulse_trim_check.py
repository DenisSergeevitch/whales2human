"""Independent whole-sheet and exact-input recount of trimmed-step forecasts."""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import median, fmean
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def records(path):
    assert sha256(path.read_bytes()).hexdigest()=='8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
    groups=defaultdict(list)
    with ZipFile(path) as z:
        shared = [''.join(r.itertext()) for r in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for sheet in range(1,8):
            doc = ET.fromstring(z.read(f'xl/worksheets/sheet{sheet}.xml'))
            for row in doc.find('{*}sheetData')[1:]:
                vals = {}
                for cell in row:
                    s = cell.findtext('{*}v','')
                    vals[cell.get('r')[0]] = shared[int(s)] if cell.get('t')=='s' and s else s
                try:
                    key = int(float(vals['C'])), vals['D'].strip()
                    t = Decimal(vals['E'])
                except (ArithmeticError,ValueError,KeyError):
                    continue
                if not key[1] or not t.is_finite():
                    continue
                ipi = None
                try:
                    v = [Decimal(vals[h]) for h in 'FGH']
                    if all(x.is_finite() and x>0 for x in v):
                        ipi = median(v)
                except (ArithmeticError,ValueError,KeyError):
                    pass
                groups[key].append((t,ipi,sheet))
            del doc
    return groups


def workbook(groups, offset):
    blocks = defaultdict(list)
    for (d,_),rows in sorted(groups.items()):
        if len({v[2] for v in rows})>1:
            continue
        rows.sort(key=lambda v:v[0])
        count=Counter(v[0] for v in rows)
        for k in range(offset+10,len(rows)+1,10):
            seq = rows[k-10:k]
            if not all(v is not None and count[t]==1 for t,v,_ in seq):
                continue
            if not any(q[0]-p[0]>2 for p,q in zip(seq,seq[1:])):
                blocks[d].append([v[1] for v in seq])
    return blocks


def tags(path):
    assert sha256(path.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    allrows=list(csv.DictReader(path.open()))
    dates={2014:'106a 114a 119a',2015:'061b 078a 085a 090a 091a 097a 100a',2016:'103a 115b'}
    serial={k:(date(y,1,1)-date(1899,12,30)).days+int(k[:3])-1 for y,v in dates.items() for k in v.split()}
    pool = []
    counts=Counter((row['Tag'],Decimal(row['TsTo'])) for row in allrows)
    for r in allrows:
        n=int(r['nClicks'])
        if 10<=n<=41 and r['Focal']=='1.0':
            cohort=r['Tag'][2:5],n
            steps=[Decimal(r[f'ICI{j}'] or 0) for j in range(1,n)]
            pool.append((cohort,steps,r))
    cases=defaultdict(list)
    for group,x,r in pool:
        if r['Tag'][2:] not in serial or r['Whale']!='1' or int(r['IDN'])<=0:
            continue
        t = Decimal(r['TsTo'])
        if counts[r['Tag'],t]!=1 or not all(Decimal('.01')<=v<=2 for v in x):
            continue
        if any(g==group and r['Tag']!=other['Tag'] and
               all(abs(a-b)<=Decimal('.002') for a,b in zip(x,y)) for g,y,other in pool):
            continue
        ipi=[Decimal(r[f'IPI{j}'] or 0) for j in range(1,11)]
        if all(1<=v<=10 for v in ipi):
            cases[serial[r['Tag'][2:]]].append((t,ipi))
    return {d:[v for _,v in sorted(seq)] for d,seq in cases.items()}


def score(groups):
    def changes(v):
        return [abs(a-b) for a,b in zip(v,v[1:])]
    prepared=defaultdict(list)
    for d,seq in groups.items():
        for row in seq:
            p=changes(row[:5])
            y=sum(changes(row[5:]))/4
            trimmed=(sum(p)-max(p))/3
            prepared[d].append((trimmed,sum(p)/4,median(p),y))
    daily=[]
    for d,seq in sorted(prepared.items()):
        rival=median(x[-1] for k,v in prepared.items() if k!=d for x in v)
        shift=seq[len(seq)//2:]+seq[:len(seq)//2]
        all_losses=[]
        for (t,u,m,y),r in zip(seq,shift):
            all_losses.append([float(abs(w-y)) for w in (t,u,m,rival,(rival+u)/2,r[0])])
        daily.append(list(map(fmean,zip(*all_losses))))
    print(len(daily),sum(map(len,groups.values())),*(round(v,10) for v in map(fmean,zip(*daily))))


if __name__=='__main__':
    archive, retag = map(Path,sys.argv[1:])
    data=records(archive)
    score(workbook(data,0))
    score(workbook(data,5))
    sample=tags(retag)
    score(sample)
    score({k:v for k,v in sample.items() if k not in {d for d,_ in data}})
