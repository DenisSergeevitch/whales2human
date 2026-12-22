"""T-1008 follow-up. T-1005 external panels. Both calculation paths."""
import argparse
from collections import Counter
import csv
from datetime import date,datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import hidden_time as original
import hidden_time_check as check

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S782M": ("%m/%d/%Y", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    "S03": ("%Y%m%d", "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"),
}
def full(path):
    with ZipFile(path) as z:
        book = ET.fromstring(z.read('xl/workbook.xml'))
        assert book.find('{*}sheets')[1].get('name') == 'FULL'
        strings = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,row in ET.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if not row.tag.endswith('}row'):
                continue
            i = int(row.get('r'))
            fields = {}
            for c in row:
                value = c.findtext('{*}v')
                if value:
                    fields[c.get('r').rstrip('0123456789')] = (
                        strings[int(value)] if c.get('t')=='s' else value)
            row.clear()
            if i==1:
                names = fields
                continue
            yield i,{names[k]:v for k,v in fields.items()}
        assert i==18064



V_HASH = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"


def table(paths):
    earlier = set().union(*(original.read(k,p)[1] for k,p in zip(original.FILES,paths)))
    archive = set(earlier)
    panels = {}
    for key,path in zip(('S782M','S03','S28V'),paths[2:]):
        blocked = set(archive) if key=='S28V' else earlier
        content = []
        if key=='S28V':
            pin = V_HASH
            rows = full(path)
        else:
            fmt,pin = FILES[key]
            with path.open(encoding='utf-8-sig',newline='') as stream:
                rows = list(enumerate(csv.DictReader(stream),2))
        assert sha256(path.read_bytes()).hexdigest()==pin
        for i,r in rows:
            try:
                if key=='S28V':
                    day = date(*(int(r[k]) for k in ('Year','Month','Day'))).isoformat()
                    n = int(r['NumClicks'])
                else:
                    day = datetime.strptime(r['date'].strip(),fmt).date().isoformat()
                    n = 7 if key=='S03' else int(r['nclicks'])
                archive.add(day)
                if day in blocked or n<7:
                    continue
                v = tuple(Fraction(r[f'ICI{j}']) for j in range(1,7))
                if min(v)>0:
                    content.append((day,i,v))
            except (KeyError,ValueError,ZeroDivisionError):
                continue
        unique = {(d,v):i for d,i,v in reversed(content)}
        freq = Counter(d for d,v in unique)
        selected = [(d,i,v) for d,i,v in content if freq[d]>1 and unique[d,v]==i]
        d,i,v = zip(*selected)
        assert len(d)>=30 and len(set(d))>=5
        print('external',key,len(content),len(unique),len(d),len(set(d)))
        panels[key] = np.array(d),np.array(i),v
    return panels


if __name__=='__main__':
    args = argparse.ArgumentParser()
    args.add_argument('paths',nargs=5,type=Path)
    args.add_argument('--dates',action='store_true')
    p = args.parse_args()
    train = original.data(p.paths[:2])
    test = table(p.paths)
    forecasts = 0
    for src,a in train.items():
        for dst,b in test.items():
            assert set(a[0]).isdisjoint(b[0])
            print('overlap',src,dst,len(set(a[2])&set(b[2])))
            for key in original.KEYS:
                gain,omit,bounds = original.evaluate(src,dst,a,b,key,p.dates,459)
                independent = check.verify(a,b,key)
                np.testing.assert_allclose(gain,independent[1:]-independent[0],atol=1e-12,rtol=0)
                forecasts += len(b[0])
    print('checked',forecasts)
