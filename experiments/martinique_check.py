"""Recount the trials directly from the XLSX XML, independently of openpyxl."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import median, mean
import sys
import xml.etree.ElementTree as ET
import zipfile


def workbook(path):
    with zipfile.ZipFile(path) as z:
        strings = [''.join(v.itertext()) for v in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rows = ET.fromstring(z.read('xl/worksheets/sheet2.xml')).find('{*}sheetData')
    meta, times = {}, defaultdict(list)
    for row in list(rows)[1:]:
        i = int(row.get('r'))
        r = {}
        for cell in row:
            v = cell.findtext('{*}v')
            if v:
                r[cell.get('r')[0]] = strings[int(v)] if cell.get('t')=='s' else Decimal(v)
        if 'F' in r:
            g = i
            date = (datetime(1899,12,30)+timedelta(days=int(r['C']))).strftime('%Y%m%d')
            meta[g] = (date, r.get('A'), round(r.get('B',0)*86400), r.get('D'), r.get('E'))
        if 'H' in r:
            times[g].append((round(r['H']*10**6),i))
    return meta,times


def regular(seq):
    three = sorted(y-x for x,y in zip(seq,seq[1:]))
    u,m,v = three
    return m if u>=350000 and v<=1300000 and 4*m<=5*u and 6*m>=5*v else 0


def recount(meta, times, late):
    for b,key in meta.items():
        if not all(key) or (key[0]>='20240401')!=late:
            continue
        tracks = [a for a in times if meta[a]==key and a!=b]
        for j in range(3,len(times[b])):
            t,issue = times[b][j]
            hb = [v for v,_ in times[b][j-3:j+1]]
            mb = regular(hb)
            if not mb or t+1500000>key[2]*10**6:
                continue
            candidates = []
            for a in tracks:
                u = [r for r in times[a] if r[0]<=t][-5:]
                if len(u)!=5:
                    continue
                ha = [v for v,_ in u]
                ma = regular(ha[:-1])
                y = ha[-1]-ha[-2]
                if not 350000<=y<=1300000 or not 10000<=t-ha[-1]<ma:
                    continue
                delta = [i-k for i in ha for k in hb]
                if any(-2000<=d<=2000 for d in delta):
                    continue
                if any(sum(d<=x<=d+5000 for x in delta)>=3 for d in delta):
                    continue
                candidates.append((ha[-1],a,u[-1][1],max(Fraction(-1,5),min(Fraction(1,5),Fraction(y-ma,ma)))))
            if not candidates:
                continue
            candidates.sort()
            if len(candidates)>1 and candidates[-1][0]==candidates[-2][0]:
                continue
            z,a,c,change = candidates[-1]
            hit,where = times[b][j+1] if j+1<len(times[b]) else (t-1,-1)
            gap = hit-t
            state = 'scored'
            if gap<0 or gap>1500000:
                state = 'missing'
            elif gap<=10000:
                state = 'underway'
            elif any(abs(x-hit)<=2000 for g in tracks for x,_ in times[g]):
                state = 'disputed'
            last = t-hb[-2]
            yield issue, (a,b,c,issue,where,state,mb,last,float(change),gap,t-z), change


def check(path,log,late):
    meta,times = workbook(path)
    got = {}
    for line in log.read_text().splitlines():
        p = line.split()
        if p[:2]==['trial','0']:
            assert p[5] not in got
            got[p[5]] = (*map(int,p[2:7]),p[7],int(p[8]),int(p[9]),float(p[10]),int(p[11]),int(p[12]))
    counts, records, native = Counter(), defaultdict(list), []
    for issue,row,change in recount(meta,times,late):
        observed = got.pop(str(issue))
        assert all(abs(q-v)<1e-10 if k==8 else q==v for k,(q,v) in enumerate(zip(row,observed)))
        a,b,c,_,where,status,mb,last,_,gap,_ = row
        counts[status] += 1
        if status=='scored':
            base = abs(mb-gap)
            alt = abs(mb+mb*change/10-gap)
            own = abs(last-gap)
            records[meta[b][0]].append((base,alt,own))
            native.append((base-alt,c,issue,where,base,alt))
    assert not got
    print('independent',log.stem,counts,len(records),len({x[1] for x in native}))
    print('mean',*[float(mean(mean(x[k] for x in day) for day in records.values())/1000)
                   for k in range(3)])
    for d,c,b,y,x,z in (min(native),max(native)):
        print('example',c,b,y,x/1000,float(z/1000))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    for name in ['early','april']:
        check(root/'peerj-13-19614-s011.xlsx',root/(name+'.log'),name=='april')
