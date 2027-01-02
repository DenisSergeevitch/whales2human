"""Standalone second count of the four-click check. Uses only Python's standard library."""
import csv
import hashlib
import sys
from pathlib import Path
from bisect import bisect_left, bisect_right
from decimal import Decimal as D
from itertools import pairwise
from collections import Counter, namedtuple

ROOT = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
PINS = {
    'S19A.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'clall.txt': '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
    'experiments/behaviour-labels/deployments.csv': 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
}
MAP = [('061b','061a',4986),('061b','061c',-3832),('090a','090c',-4789),('090b','090c',-3340)]
DAYS = ['061b','090a','090b']
SHIFTS = range(-300,301,60)
Record=namedtuple('Record','tag role rec start end gaps')

def read():
    for path, digest in PINS.items():
        with (ROOT/path).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() != digest:
                raise ValueError(path)
    with (ROOT/'experiments/behaviour-labels/deployments.csv').open() as f:
        wear={r['tag'][-4:]:(D(r['on_whale_s'])+60,D(r['off_whale_s'])-60)
              for r in csv.DictReader(f) if r['tag'].startswith(('sw15_061','sw15_090'))}
    clicks={key:[] for key in wear}
    codes={f'"sw15_{key}"'.encode():key for key in clicks}
    with (ROOT/'clall.txt').open('rb') as f:
        assert next(f).split()==[b'"sss"',b'"tag"',b'"z"']
        for line in f:
            if b'sw15_061' in line or b'sw15_090' in line:
                _,x,tag,_=line.split()
                v=D(x.decode())
                if v.is_finite() and tag in codes:
                    clicks[codes[tag]].append(v)
    for tag in sorted(clicks):
        v=clicks[tag]
        clicks[tag]=sorted(set(v))
        print(tag,'listed',len(v),'distinct',len(clicks[tag]))
    records=[]
    raw=Counter()
    with (ROOT/'S19A.csv').open() as f:
        for r in csv.DictReader(f):
            tag=r['Tag'].removeprefix('sw')
            if tag not in DAYS: continue
            raw[tag]+=1
            if int(r['nClicks']) < 4: continue
            start,dur,*gaps = [D(r[x] or 'NaN') for x in ('TsTo','Duration','ICI1','ICI2','ICI3')]
            if not start.is_finite() or not all(v.is_finite() and v>0 for v in [dur]+gaps):
                continue
            records.append(Record(tag,int(D(r['Focal'])),r['REC'],start,start+max(dur,sum(gaps)),gaps))
    return wear, clicks, records, raw

def fits(r,tag,offset,radius):
    low,high=wear[tag]
    return (r.start+offset-radius >= low and r.end+offset+radius <= high)

def coverage(label,rs):
    pos={r.rec for r in rs if r.role}
    neg={r.rec for r in rs if not r.role}
    assert all(r.role in (0,1) and r.rec for r in rs)
    print(label,len(rs),sum(r.role for r in rs),sum(1-r.role for r in rs),len(pos|neg),len(pos&neg))

def score(rs,tag,offset,tolerance):
    ts=clicks[tag]
    if not ts or not rs:
        return None
    any_hits=singles=0
    blocks=set()
    for r in rs:
        predicted=r.start+offset
        i,j=bisect_left(ts,predicted-5),bisect_right(ts,predicted+5)
        matches=0
        for ix in range(i,min(j,len(ts)-3)):
            residual=[abs((b-a)-gap) for gap,(a,b) in zip(r.gaps,pairwise(ts[ix:ix+4]))]
            if max(residual)<=tolerance:
                matches+=1
        any_hits += matches>0
        if matches==1:
            singles+=1
            blocks.add(r.rec)
    return any_hits,singles,len(blocks)

if __name__ == "__main__":
    wear,clicks,records,raw=read()
    print("COVERAGE label total focal nonfocal REC mixed_REC")
    panels={}
    for src in DAYS:
        good=[r for r in records if r.tag==src]
        print(src,"raw",raw[src])
        coverage(src+"/valid",good)
        own=[r for r in good if fits(r,src,0,0)]
        coverage(src+"/source",own)
        panels[src]=(own,[r for r in own if fits(r,src,0,5)])
        coverage(src+"/ownwide",panels[src][1])
    for src,tgt,off in MAP:
        name=src+"->"+tgt
        eligible=panels[src][0]
        nominal=[r for r in eligible if fits(r,tgt,off,0)]
        wide=[r for r in nominal if fits(r,tgt,off,5)]
        common=[r for r in wide if all(fits(r,tgt,off+q,5) for q in SHIFTS)]
        panels[name]=(wide,common)
        coverage(name+"/nominal",nominal)
        coverage(name+"/wide",wide)
        coverage(name+"/common",common)
    print("TIMING (any hit, exactly one, REC with exactly-one rows)")
    for tol in [D("0.003"),D("0.010")]:
        print("GAP",tol)
        for src in DAYS:
            own,wide=panels[src]
            print(src,"source and source ±5",score(own,src,0,tol),score(wide,src,0,tol))
        for src,tgt,off in MAP:
            name=src+"->"+tgt
            wide,common=panels[name]
            print(name,"wide target",score(wide,tgt,off,tol),"wide source",score(wide,src,0,tol),"common source",score(common,src,0,tol))
            print("common target",[(q,score(common,tgt,off+q,tol)) for q in SHIFTS])
