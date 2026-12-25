"""T-945. Is a public 3,948-coda workbook a new sampling frame?"""
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def workbook(path):
    with ZipFile(path) as z:
        book=ET.fromstring(z.read('xl/workbook.xml'))
        assert [s.get('name') for s in book.findall('.//{*}sheet')]==['AllCodas']
        strings=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,r in ET.iterparse(z.open('xl/worksheets/sheet1.xml')):
            if not r.tag.endswith('}row'):
                continue
            entries={}
            for c in r:
                key=c.get('r').rstrip('0123456789')
                val=c.findtext('{*}v')
                entries[key]=strings[int(val)] if c.get('t')=='s' else val
            if r.get('r')=='1':
                header=entries
            else:
                row={header[k]:v for k,v in entries.items() if k in header}
                if row.get('codaNUM2018'):
                    yield row
            r.clear()


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def index(rows):
    by_id={int(r['codaNUM2018']):r for r in rows}
    assert len(by_id)==len(rows)
    return by_id


def audit(retag,shane,dominica,dialogues):
    for f,h in zip((retag,shane,dominica,dialogues),(
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d",
        "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")):
        if sha256(f.read_bytes()).hexdigest()!=h:
            raise ValueError(f)
    a=index(read(retag))
    b=index(list(workbook(shane)))
    c=index(read(dominica))
    d=read(dialogues)
    print("S01 dialogue rows and REC prefixes",len(d),len({r['REC'][:6] for r in d}))
    print("S19A, S81A, intersection",len(a),len(b),len(a.keys() & b.keys()))
    print("S81A extent and holes",min(b),max(b),max(b)-min(b)+1-len(b))
    print("S81A tags",sorted({r["Tag"] for r in b.values()}))
    union=a.keys() & b.keys()
    for name in ["Tag","REC","nClicks","TsTo"]:
        def get(r):
            return Decimal(r[name]) if name=="TsTo" else r[name]
        print("exact",name,sum(get(a[i])==get(b[i]) for i in union))
    delta={i:abs(Decimal(a[i]["TsTo"])-Decimal(b[i]["TsTo"])) for i in union}
    for unit in ("0.0000001","0.001"):
        print("within seconds",unit,sum(v<=Decimal(unit) for v in delta.values()))
    print("largest discrepancy seconds",max(delta.values()))
    print("S81A intervals",Counter(int(r['nClicks'])>=4 for r in b.values()))
    extra=b.keys()-a.keys()
    print("S81A only",len(extra),"also in DominicaCodas",len(extra & c.keys()))
    print("S81A only clicks",Counter(b[i]["nClicks"] for i in extra))
    print("same counts in DominicaCodas",sum(b[i]["nClicks"]==c[i]["nClicks"] for i in extra))
    print("S81A only with >=4 marks",sum(int(b[i]["nClicks"])>=4 for i in extra))
    print("S81A only, IDs",sorted(extra))


if __name__=="__main__":
    audit(*map(Path,sys.argv[1:]))
