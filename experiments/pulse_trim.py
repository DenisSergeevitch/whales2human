"""Forecast changes of measured pulse intervals in two kinds of record."""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import median, fmean, quantiles
from random import Random
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

BOOK = '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
RETAG = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(path)
    return path


def number(s):
    try:
        v = D(s)
    except InvalidOperation:
        return None
    return v if v.is_finite() else None


def workbook(path):
    sheets = defaultdict(set)
    rows = defaultdict(list)
    with ZipFile(checked(path,BOOK)) as z:
        names = [''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for i in range(1,8):
            with z.open(f'xl/worksheets/sheet{i}.xml') as sheet:
                for _,row in ET.iterparse(sheet):
                    if not row.tag.endswith('}row') or row.get('r')=='1':
                        continue
                    cols = {}
                    index=int(row.get('r'))
                    for c in row:
                        v = c.findtext('{*}v','')
                        cols[c.get('r')[0]] = names[int(v)] if v and c.get('t')=='s' else v
                    row.clear()
                    day, seconds, *ipi = [number(cols.get(k,'')) for k in 'CEFGH']
                    file = cols.get('D','').strip()
                    if day is None or seconds is None or not file:
                        continue
                    key = date(1899,12,30)+timedelta(days=int(day)),file
                    sheets[key].add(i)
                    valid = all(v is not None and v>0 for v in ipi)
                    rows[key].append((seconds,median(ipi) if valid else None,(i,index)))
    print('recording keys, multi-sheet',len(rows),sum(len(v)>1 for v in sheets.values()))
    return {k:sorted(v,key=lambda r:r[0]) for k,v in rows.items() if len(sheets[k])==1}, {d for d,f in rows}


def point(values,ref):
    steps = [float(abs(a-b)) for a,b in pairwise(values)]
    history = sorted(steps[:4])
    return (ref,fmean(steps[5:]),fmean(history[:3]),fmean(history),median(history))


def blocks(series,offset):
    groups = defaultdict(list)
    counts = Counter()
    for (day,file),rows in sorted(series.items()):
        freq=Counter(t for t,_,_ in rows)
        for i in range(offset,len(rows)-9,10):
            times,values,locator = zip(*rows[i:i+10])
            if not all(values) or any(freq[t]!=1 for t in times):
                counts['invalid/duplicate'] += 1
            elif max(b-a for a,b in pairwise(times))>2:
                counts['long gap'] += 1
            else:
                counts['eligible'] += 1
                groups[day].append(point(values,locator[0]))
    print('offset',offset,dict(counts))
    return groups


def retag(path):
    bydate = defaultdict(list)
    duplicate = Counter()
    excluded = Counter()
    with checked(path,RETAG).open(encoding='utf-8-sig') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            tag = r['Tag'][2:]
            dd,mm,yyyy = r['Date'].replace('מרץ','03').replace('מאי','05').split('-')
            day = date(int(yyyy),int(mm),int(dd))
            start = D(r['TsTo'])
            duplicate[tag,start]+=1
            n = int(r['nClicks'])
            if r['Focal']!='1.0' or n<10:
                continue
            gaps = [D(r.get(f'ICI{j}') or '0') for j in range(1,n)]
            bydate[day,n].append((tag,start,i,r,gaps))
    groups = defaultdict(list)
    for (day,n),rows in bydate.items():
        for tag,t,i,r,gaps in rows:
            if tag not in TAGS or r['Whale']!='1' or int(r['IDN'])<=0:
                continue
            x = [D(r[f'IPI{j}'] or '0') for j in range(1,11)]
            if duplicate[tag,t]>1:
                excluded['duplicate']+=1
            elif min(gaps)<D('.010') or max(gaps)>2:
                excluded['gap']+=1
            elif any(tag!=u and max(abs(a-b) for a,b in zip(gaps,v))<=D('.002')
                     for u,_,_,_,v in rows):
                excluded['disputed']+=1
            elif min(x)<1 or max(x)>10:
                excluded['IPI']+=1
            else:
                excluded['eligible']+=1
                groups[day].append((t,point(x,i)))
    print('long wearer calls',dict(excluded))
    return {d:[p for t,p in sorted(rows)] for d,rows in groups.items()}


def evaluate(label,data):
    print(label,'dates and cases',len(data),sum(map(len,data.values())))
    if len(data)<2:
        return
    worst,best=[],[]
    panel = []
    for d,rows in sorted(data.items()):
        typical=median(r[1] for day,seq in data.items() if day!=d for r in seq)
        errors=[]
        for i,(index,target,trim,avg,med) in enumerate(rows):
            rotated=rows[(i+len(rows)//2)%len(rows)][2]
            e = [abs(target-q) for q in (trim,avg,med,typical,(typical+avg)/2,rotated)]
            if '--rows' in sys.argv[3:]:
                print('case',d,index,'target',round(target,9),'losses',*(round(v,9) for v in e))
            errors.append(e)
            worst.append((e[3]-e[0],str(d),index,target,trim,typical))
            best.append((e[1]-e[0],str(d),index,target,trim,avg))
        scores = tuple(map(fmean,zip(*errors)))
        print(d,len(rows),*(round(x,8) for x in scores))
        panel.append(scores)
    print(label,'losses',*(round(fmean(v),10) for v in zip(*panel)))
    for i,name in enumerate(('mean','median','typical','midpoint','rotation'),1):
        diff=[x[i]-x[0] for x in panel]
        omit=[(sum(diff)-v)/(len(diff)-1) for v in diff]
        print(name,'wins, gain, omissions',sum(x>1e-12 for x in diff),*map(lambda x:round(x,8),
              (fmean(diff),min(omit),max(omit))))
    # Descriptive post hoc sensitivity, conditional on the original fitted medians.
    diffs = [x[4]-x[0] for x in panel]
    rng = Random(37839)
    samples = [fmean(rng.choices(diffs,k=len(diffs))) for _ in range(9999)]
    q = quantiles(samples,n=40,method='inclusive')
    print('date bootstrap vs midpoint',round(q[0],8),round(q[-1],8))
    days = sorted(data)
    for year in sorted({d.year for d in days}):
        group = [v for d,v in zip(days,diffs) if d.year==year]
        print('year vs midpoint',year,len(group),round(fmean(group),8))
    print('worst vs typical',min(worst))
    print('worst best vs mean',min(best),max(best))


if __name__=='__main__':
    archive, calls = map(Path,sys.argv[1:3])
    series, dates=workbook(archive)
    evaluate('workbook',blocks(series,0))
    evaluate('offset',blocks(series,5))
    sample=retag(calls)
    print('dates shared',sorted(map(str,dates.intersection(sample))))
    evaluate('wearer',sample)
    evaluate('separate',{d:v for d,v in sample.items() if d not in dates})
