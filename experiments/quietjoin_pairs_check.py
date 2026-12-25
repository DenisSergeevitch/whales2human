"""Independent T-789 recount in decimal seconds and post hoc AllCodas audit."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, combinations, pairwise
from pathlib import Path
import re
from statistics import mean, median
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def workbook(path):
    if sha256(path.read_bytes()).hexdigest() != "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d":
        raise ValueError(path)
    with ZipFile(path) as z:
        names = [s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')]
        assert names == ['AllCodas']
        strings = [''.join(x.itertext()) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
            if not row.tag.endswith('}row'):
                continue
            index = int(row.get('r'))
            data = {}
            for cell in row:
                col = re.match('[A-Z]+',cell.get('r'))[0]
                value = cell.findtext('{*}v')  # stored values only
                data[col] = strings[int(value)] if cell.get('t')=='s' else value
            if index==1:
                fields = data
            elif data.get("A"):
                yield index,{fields[k]:v for k,v in data.items() if k in fields}
            row.clear()


def read(path):
    if sha256(path.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError(path)
    with path.open(encoding="utf-8-sig") as f:
        return dict(enumerate(csv.DictReader(f),2))


def profile(r):
    return tuple(D(r.get(f"ICI{k}") or "0").quantize(D("0.0000001")) for k in range(1,int(r["nClicks"])))


def shifted(t):
    span = t[-1]-t[0]
    cyclic = t+[x+span for x in t[1:]]
    for k in range(len(t)-1):
        yield [v-cyclic[k]+t[0] for v in cyclic[k:k+len(t)]]


def score(x,y):
    vals = [max(v-u for u,v in pairwise(sorted(a+b)))*1000 for a in shifted(x) for b in shifted(y)]
    return vals[0],mean(vals),len(vals)


def recount(data):
    by_tag = defaultdict(list)
    segments = defaultdict(list)
    starts,steps,times,role = {},{},{},{}
    for i,r in data.items():
        starts[i] = D(r["TsTo"]).quantize(D("0.0000001"))
        steps[i] = profile(r)
        times[i] = list(accumulate(steps[i],initial=starts[i]))
        role[i] = int(float(r.get('Focal') or -1))
        by_tag[r["Tag"]].append(i)
        segments[r["REC"]].append(i)
    hits = defaultdict(list)
    conflict = set()
    for a,b in combinations(sorted(by_tag),2):
        if a[:5]!=b[:5]:
            continue
        for i in by_tag[a]:
            if len(steps[i])<2 or min(steps[i])<=0:
                continue
            for j in by_tag[b]:
                if len(steps[i])!=len(steps[j]) or min(steps[j])<=0:
                    continue
                if any(abs(x-y)>=D(".002") for x,y in zip(steps[i],steps[j])):
                    continue
                hits[a,b].append((i,j))
                if role[i]==role[j]==1:
                    conflict.update([i,j])

    total = Counter()
    for tags,links in hits.items():
        bins = Counter(round(starts[j]-starts[i]) for i,j in links)
        peaks = [b for b,n in bins.items() if n==max(bins.values()) and n>=5]
        if len(peaks)!=1:
            continue
        raw = [(i,j) for i,j in links if abs(starts[j]-starts[i]-peaks[0])<=D("1.5")]
        mult = Counter(u for pair in raw for u in pair)
        unique = [(i,j) for i,j in raw if mult[i]==mult[j]==1]
        total["unique"] += len(unique)
        directions = defaultdict(list)
        for i,j in unique:
            if {role[i],role[j]}=={0,1}:
                directions[role[i]].append((i,j))
        for i,j in directions[1]:
            for k,l in directions[0]:
                views = [(i,k),(j,l)]
                if any(data[u]['REC']!=data[v]['REC'] for u,v in views):
                    continue
                if any(max(starts[u],starts[v])>=min(times[u][-1],times[v][-1]) for u,v in views):
                    continue
                total["overlapping"] += 1
                names = {data[u]['IDN'] for u in (i,l)}-{None,"0","9999"}
                if len(names)!=2 or conflict.intersection((i,j,k,l)):
                    continue
                if any("_" not in data[u]["REC"] for u in (i,j,k,l)):
                    continue
                valid = True
                for u,v in views:
                    lo,hi = min(starts[u],starts[v]),max(times[u][-1],times[v][-1])
                    other = set(segments[data[u]['REC']])-{u,v}
                    if hi-lo>2 or any(starts[r]<=hi and times[r][-1]>=lo for r in other):
                        valid = False
                    if min(abs(x-y) for x in times[u] for y in times[v])<=D('.002'):
                        valid = False
                if valid:
                    total["usable"] += 1
                    print(tags,"rows by focal identity",i,k,j,l)
                    for u,v in views:
                        print("ms and combinations",*score(times[u],times[v]))
    print(len(data),dict(total))


def audit(x,y):
    shared = defaultdict(list)
    for i,r in y.items():
        shared[r["codaNUM2018"]].append(i)
    for i in (3509,3510,3604,3605):
        row = x[i]
        j, = shared[row["codaNUM2018"]]
        source = y[j]
        assert all(row[k]==source[k] for k in ("Tag","REC","Whale","IDN","Name","nClicks"))
        assert float(row["Focal"])==float(source["Focal"])
        assert abs(D(row["TsTo"])-D(source["TsTo"]))<D("1e-7") and profile(row)==profile(source)
        v = [D(source[f"IPI{k}"]) for k in range(1,int(source['nClicks'])+1)]
        assert all(abs(w-D(row[f"IPI{k}"]))<D("1e-7") for k,w in enumerate(v,1))
        print("S19A, AllCodas, IPI median",i,j,round(median(v),7))


if __name__=="__main__":
    source,book = map(Path,sys.argv[1:])
    rows = read(source)
    sheet = dict(workbook(book))
    recount(rows)
    recount(sheet)
    audit(rows,sheet)
