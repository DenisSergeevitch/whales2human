"""Link the two filtered track lists without depth. Audit T-3834's count."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import csv
import gzip
from hashlib import sha256
from itertools import groupby
from math import atan2, cos, degrees, hypot, radians, sin, pi, isfinite
from pathlib import Path
from statistics import median

HERE=Path(__file__).resolve().parent
DEV=('ble384','ble705')
BANDS=(2000,2500,3000,3500)
SLOW=(300,300,400,400,650)
FAST=(300,450,1100,1650,2000)
HEAVY={'20180910','20180911'}


def read():
    tables=[]
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest,name=line.split()
        f=HERE.parents[1]/name
        assert sha256(f.read_bytes()).hexdigest()==digest
        with (gzip.open if f.suffix=='.gz' else open)(f,'rt') as handle:
            tables.append(list(csv.DictReader(handle)))
    return tables


def separation(a,b):
    return abs((a-b+180)%360-180)


def numerical(old,test,dev,ends,more):
    assert len(ends)==len(more)==4399
    for i,(a,b) in enumerate(zip(ends,more)):
        assert all(a[key]==b[key] for key in ('deployment','file','first','last'))
        a['dep']=a['deployment']
        a['stamp']=a['file']
        a['clock']=datetime.strptime(a['file'],'%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc).timestamp()
        a['speed']=float(b['sideways'] or 'nan')
        for k in ('bearing','range','first','last','from1','till0','x0','y0','x1','y1'):
            a[k]=float(a[k])
    for sample,rows in (('old',old),('test',test),('dev',dev)):
        for r in rows:
            r['part']=sample,r['station']
            r['dep']=r['station']+r['recording'][4:7]
            r['stamp']=r['recording'].split('.')[1][:15]
            assert r['stamp'][:8]==r['station_day'][-8:]
            for k in ('bearing','range','course','hour'):
                r[k]=float(r[k] or 'nan')
    return old,test+dev,ends


def unique(candidates):
    left=Counter(i for i,j in candidates)
    right=Counter(j for i,j in candidates)
    return {i:j for i,j in candidates if left[i]==right[j]==1}


def connect(rows,ends):
    pool=defaultdict(list)
    for j,b in enumerate(ends):
        pool[b['dep'],b['stamp']].append(j)
    near=[]
    for i,a in enumerate(rows):
        if isfinite(a['course']):
            for j in pool[a['dep'],a['stamp']]:
                if separation(a['bearing'],ends[j]['bearing'])<=5:
                    near.append((i,j))
    single=unique(near)
    ratios=defaultdict(list)
    for i,j in single.items():
        c=rows[i]['course']
        if abs(c)>.5:
            z=ends[j]['speed']/c
            if isfinite(z) and z>0:
                ratios[rows[i]['part']].append(z)
    factor={k:median(v) for k,v in ratios.items() if len(v)>=10}
    fits=[(i,j) for i,j in near if rows[i]['part'] in factor and
          abs(ends[j]['speed']-factor[rows[i]['part']]*rows[i]['course'])<=.002]
    link=unique(fits)
    print('table site anchors speed-factor finite-course bearing-only speed-checked')
    for key in sorted({a['part'] for a in rows}):
        ids={i for i,a in enumerate(rows) if a['part']==key and isfinite(a['course'])}
        print(*key,len(ratios[key]),'%.7f'%factor.get(key,float('nan')),len(ids),
              len(ids & single.keys()),len(ids & link.keys()))
    print('links',len(link),'including unique by angle',len(set(single.items())&set(link.items())))
    return link,single


def eligible(ends):
    verified=Counter()
    pairs={}
    order=sorted(range(len(ends)),key=lambda i:(ends[i]['dep'],ends[i]['clock']+ends[i]['first']))
    for dep,block in groupby(order,lambda i:ends[i]['dep']):
        ids=list(block)
        for h,i in enumerate(ids):
            a=ends[i]
            for j in ids[h+1:]:
                b=ends[j]
                dt=b['clock']-a['clock']
                wait=dt+b['first']-a['last']
                if wait>=2700:
                    break
                if wait<60:
                    continue
                reach=2.5/(1-2.5/1500)*(dt+b['till0']-a['from1']+1)
                band=sum(max(a['range'],b['range'])>=q for q in BANDS)
                margin=(SLOW if dep in DEV else FAST)[band]
                x=complex(a['x1'],a['y1'])
                y=complex(b['x0'],b['y0'])
                sure=abs(x-y)>reach+margin
                cross=x/y
                angle=min(pi/2,abs(atan2(cross.imag,cross.real)))
                hard=.7*min(abs(x),abs(y))*sin(angle)>reach+100
                key=tuple(sorted((i,j)))
                assert key not in pairs
                pairs[key]=(i,j,sure,hard,wait)
                verified[dep in DEV]+=sure
    print('eligible',len(pairs),'sure dev',verified[True],'test',verified[False])
    assert (verified[True],verified[False])==(2302,1437)
    return pairs


if __name__=='__main__':
    _,rows,ends=numerical(*read())
    connect(rows,ends)
    eligible(ends)
