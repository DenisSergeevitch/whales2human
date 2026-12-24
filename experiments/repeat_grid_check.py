"""Positional reader, integer comparisons and QR in the original units."""
from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import log,lcm
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import repeat_grid as main


def book(path):
    with ZipFile(path) as z:
        shared = [''.join(node.itertext()) for node in ET.parse(z.open('xl/sharedStrings.xml')).getroot()]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            number = int(row.attrib['r'])
            fields = ['']*21
            for c in row:
                key = c.attrib['r'].rstrip('0123456789')
                if len(key)==1 and 'G'<=key<='U':
                    val = c.findtext('{*}v') or ''
                    fields[ord(key)-65] = shared[int(val)] if val and c.get('t')=='s' else val
            if number>1:
                yield number,fields
            row.clear()


def source(files):
    calendar = set()
    pool = defaultdict(list)
    for path,k in zip(files,main.FILES,strict=True):
        assert sha256(path.read_bytes()).hexdigest()==main.FILES[k]
        if k=='S28V':
            raw = book(path)
        else:
            with path.open(encoding='utf-8-sig') as f:
                raw = list(enumerate(csv.reader(f)))[1:]
                raw = ((i+1,r) for i,r in raw)
        for i,row in raw:
            try:
                if k=='S01':
                    day = date(*reversed(list(map(int,row[1].replace('-','/').split('/')))))
                    n,start = int(row[2]),4
                elif k=='S02':
                    day = date(*map(int,row[6].split('-')))
                    n,start = int(row[10]),12
                else:
                    day = date(*map(int,row[6:9]))
                    n,start = int(row[12]),14
            except (ValueError,IndexError,TypeError):
                continue
            if k!='S28V':
                calendar.add(day)
            elif day in calendar:
                continue
            if n>=5:
                fields = row[start:start+min(n-1,7)]
                if k == 'S28V':
                    # Reconstruct the shortest round-trip decimal before encoding.
                    fields = [Decimal(str(float(t))) if t else t for t in fields]
                pool[k].append((day.isoformat(),i,fields))
    pool['late'] = [row for row in pool['S28V'] if '2019'<=row[0]<'2021']
    return pool


def encode(gaps,grid):
    scale = lcm(10000,*(t.denominator for t in gaps))
    data = [int(t*scale) for t in gaps]
    if grid:
        step = scale//1000
        data = [((v+step//2)//step)*step for v in data]
    if min(data)<=0:
        raise ValueError
    a,b,c,*future = data
    s = a+b+c
    l,m,h = sorted((a,b,c))
    vals = [log(t/scale) for t in (a,b,c,s)]+[v/s for v in (l,m,h)]
    base = [1.,*vals,*(t*t for t in vals),
            (b<a)-(a<b),(c<b)-(b<c),(a<c)-(c<a)]
    for k in (100,1000,10000):
        base.append(sum(z%(scale//k)==0 for z in (l,m,h)))
    base.append(log((scale+1000*min(m-l,h-m))/scale))
    return base,int(l==m or m==h),int(any(v==l or v==m or v==h for v in future))


def check_panel(pool,mode):
    rows = []
    for day,line,v in pool:
        try:
            g = list(map(Fraction,v[:4] if mode=='next' else v))
            rows.append((day,line,*encode(g,mode=='grid')))
        except (ValueError,ZeroDivisionError):
            continue
    n = Counter(d for d,*_ in rows)
    return tuple(map(np.asarray,zip(*(r for r in rows if n[r[0]]>1))))


def fit(x,y,z):
    scale = x.std(0)
    scale[scale<1e-12] = 1
    scale[0] = 0
    q,r = np.linalg.qr(np.vstack((x,np.diag(np.sqrt(10)*scale))))
    beta = np.linalg.solve(r,q[:len(y)].T@y)
    return np.clip(z@beta,0,1)


def calculate(train,test):
    _,_,x,u,t = train
    days,_,z,v,y = test
    group = defaultdict(list)
    for i,d in enumerate(days):
        group[d].append(i)
    rotated = np.zeros(len(y))
    for ids in group.values():
        for j,i in enumerate(ids):
            rotated[i] = v[ids[(j+len(ids)//2)%len(ids)]]
    return np.c_[fit(x[:,:18],t,z[:,:18]),
                 fit(np.c_[x[:,:18],u],t,np.c_[z[:,:18],v]),
                 fit(x,t,z),fit(np.c_[x,u],t,np.c_[z,v]),
                 np.full(len(y),sum(t)/len(t)),fit(np.c_[x,u],t,np.c_[z,rotated])]


if __name__=='__main__':
    paths = list(map(Path,sys.argv[1:]))
    raw = source(paths)
    count = 0
    errors = []
    for mode,data in main.panels(paths):
        second = {k:check_panel(v,mode) for k,v in raw.items()}
        for name,block in second.items():
            for j in (0,1,3,4):
                np.testing.assert_array_equal(block[j],data[name][j])
            np.testing.assert_allclose(block[2][:,1:],data[name][2],rtol=0,atol=1e-11)
        for src in ('S01','S02'):
            for dst in data:
                if src==dst:
                    continue
                forecast = main.forecasts(data[src],data[dst])[0]
                other = calculate(second[src],second[dst])
                diff = np.max(abs(forecast-other))
                assert diff<1e-9
                errors.append(diff)
                count += len(other)
                print('checked',mode,src,dst,len(other),diff)
    print('comparisons',count,'transfers',len(errors),'maximum error',max(errors))
