"""Independent recomputation with cumulative sample counts and explicit roughness losses."""
from collections import defaultdict
from datetime import datetime
from fractions import Fraction as F
from statistics import fmean
from hashlib import sha256
from pathlib import Path
import csv
import sys

INPUTS = {
'S01':('DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),
'S19A':('retag.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
'S02':('pacific_coda_data.csv','96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf'),
'S03':('codasp.galapagos.20260423.csv','7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'),
}


def independent(d,w):
    ids = set()
    keep = {'sw061b','sw078a','sw085a','sw090a','sw091a','sw097a','sw100a','sw103a',
            'sw106a','sw114a','sw115b','sw119a'}
    for src,(file,pin) in INPUTS.items():
        path = (w if src in ('S02','S03') else d)/src/file
        if sha256(path.read_bytes()).hexdigest()!=pin:
            raise ValueError(src)
        calls = []
        blocks = defaultdict(list)
        with path.open(encoding='utf-8-sig') as f:
            it = csv.reader(f)
            header = next(it)
            start = header.index('ICI1')
            for r in it:
                g = tuple(F(x or '0') for x in r[start:start+4])
                if src in ('S02','S03'):
                    try:
                        day = datetime.strptime(r[6] if src=='S02' else r[12],
                                                '%Y-%m-%d' if src=='S02' else '%Y%m%d').date()
                    except ValueError:
                        continue
                    if min(g)>0 and (src=='S03' or int(r[10])>=5):
                        calls.append((day,r[0] if src=='S02' else '',g))
                elif src=='S01':
                    if 2005<=int(r[1][-4:])<=2012:
                        ids.add(r[0])
                        if int(r[2])>=5 and min(g)>=F(1,100):
                            calls.append((datetime.strptime(r[1].replace('-','/'),'%d/%m/%Y').date(),
                                          r[header.index('Clan')],g))
                else:
                    assert r[header.index('codaNUM2018')] not in ids
                    n = int(r[header.index('nClicks')])
                    if r[4]=='1.0' and 5<=n<=41:
                        v = tuple(F(x or '0') for x in r[start:start+n-1])
                        if min(v)>=F(1,100):
                            blocks[r[0][:5],n].append((r[0],r[header.index('Whale')],v))
        for (day,n),rows in blocks.items():
            for tag,role,g in rows:
                if tag in keep and role=='1' and not any(q!=tag and
                   max(abs(a-b) for a,b in zip(g,h))<=F(1,500) for q,_,h in rows):
                    calls.append((day,'',g[:4]))
        yield src,calls
from math import log,ceil,fsum
import xlrd


def single_tag(path,manifest):
    assert sha256(manifest.read_bytes()).hexdigest()=='bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
    pins = {name:digest for digest,name in (line.split() for line in manifest.read_text().splitlines())}
    rows = []
    for idx in [2,3,15,16]:
        file = path/f'sw140a_Coda_{idx}.xls'
        if sha256(file.read_bytes()).hexdigest()!=pins[file.name]:
            raise ValueError(file)
        tab = xlrd.open_workbook(str(file)).sheet_by_index(0)
        for i in range(1,tab.nrows):
            row = tab.row_values(i)
            t = [int(round(s*60000)) for s in row[4:] if s!='']
            if row[0]!=len(t) or row[1] not in [0,1] or len(t)<5:
                continue
            g = [F(y-x,60000) for x,y in zip(t,t[1:])]
            if min(g)>0 and min(g[:4])>=F(1,100):
                rows.append(('2018-05-20','',g[:4]))
    return rows


def costs(g):
    a,b,c,d = map(log,g)
    return fsum([(a-b)**2,(b-c)**2,(c-d)**2])-fsum([(a-c)**2,(c-b)**2,(b-d)**2])


def check(d,w,local,manifest):
    records = dict(independent(d,w))
    records['S04'] = single_tag(local,manifest)
    for rounded in [False,True]:
        def seq(calls):
            for day,clan,g in calls:
                if g[1]==g[2]:
                    continue
                a,b,c,e = [int(1000*x+F(1,2)) for x in g] if rounded else g
                yield day,costs((a,b,c,e)), b,c
        train = sorted(x for t,x,b,c in seq(records['S01']))
        threshold = max(0,train[ceil(.995*len(train))-1])
        print('rounded, threshold',rounded,threshold)
        for name,calls in records.items():
            daily = defaultdict(list)
            for day,x,b,c in seq(calls):
                daily[day].append([.5 if x==0 else int(x<0), .5 if b==c else int(b<c),
                                   int(x< -threshold),int(x>threshold)])
            scores = [list(map(fmean,zip(*v))) for v in daily.values()]
            force,asc,r,f = map(fmean,zip(*scores))
            recovered = sum(sum(line[2] for line in items) for items in daily.values())
            false = sum(sum(line[3] for line in items) for items in daily.values())
            print(name,len(daily),force,asc)
            if name in ('S19A','S04'):
                print(' recovery, false, accuracy at 1%',recovered,false,.99*(1-f)+.01*r)
                expect = (629,1,.991782616386) if name=='S19A' else (42,0,.995833333333)
                assert (recovered,false)==expect[:2] and abs(.99*(1-f)+.01*r-expect[2])<1e-9


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]),Path(__file__).with_name('sensor-shape.sha256'))
