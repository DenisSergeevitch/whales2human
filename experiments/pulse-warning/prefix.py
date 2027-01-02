"""Audit issue times using only the available side measurements."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import read, roster, load
from warn import FS, pins, side_data, prediction


def resampling():
    rng = np.random.default_rng(4908)
    x = rng.standard_normal(3*100000)
    def convert(y):
        return resample_poly(y,4,25,window=('kaiser',5.0),padtype='constant')
    reference = convert(x)
    for i in range(32000,32004):
        last = ((i+71)*25+250)//4
        if last*4>=(i+82)*25:
            raise ValueError('Insufficient resampling guard')
        suffix = x.copy()
        suffix[last+1:] = 1000.
        for test in [convert(x[:last+1]),convert(suffix)]:
            np.testing.assert_array_equal(reference[:i+72],test[:i+72])
    print('raw prefixes and loud suffixes, all four resampling phases OK')


def cropped(raw,i,d,loud):
    """At i+82 even a loud suffix cannot change the detector at i."""
    stop = i+82
    frame = np.full((3,((stop+FS-1)//FS)*FS),.9 if loud else 0.,dtype=raw.dtype)
    frame[:,:stop] = raw[:,:stop]
    marks = d.detect(frame)
    return marks[marks[:,0]<=i]


def arrival(row):
    if row['state']=='unlinked':
        return None
    return int(row['fifth']) if row['fifth'] else int(row['w4'])+19200


def audit(row,views,marks,positions,p):
    """For selection, expose no mark after t on the target or t−960 elsewhere."""
    t,b = int(row['anchor']),row['target']
    cut = {k:[x for x in seq if x.end<=(t if k==b else t-960)] for k,seq in views.items()}
    if not cut[b] or cut[b][-1].end!=t:
        raise ValueError('Lost local anchor')
    # Only the selected buoy can contribute one subsequent arrival.
    after = {}
    if row['station']:
        k = row['station']
        after[k] = marks[k][marks[k][:,0]<=arrival(row)]
    fixes = {k:v[:1+t//FS] for k,v in positions.items()} if row['mode']=='positions' else None
    got = prediction(row['day'],cut[b][-1],cut,fixes,after,p)
    for field,value in row.items():
        if field in ('x','y'):
            if abs(float(value)-float(got[field]))>1e-10:
                raise ValueError('Different projection')
        elif str(got.get(field,''))!=value:
            raise ValueError((row['day'],b,t,field,got.get(field),value))


def replay(r,rows,hashes,data,d,p):
    day = r['file'][:10]
    sound,tracks = side_data(data,hashes,r)
    marks = {b:d.detect(raw) for b,raw in sound.items()}
    views = {b:p.trains(b,mm) for b,mm in marks.items()}
    for row in rows:
        audit(row,views,marks,tracks,p)
    subset = [x for x in rows if x['mode']=='positions']
    chosen = {}
    alerts = [x for x in subset if x['state']=='issued']
    if alerts:
        chosen['issued'] = min(alerts,key=lambda r:(int(r['issue']),r['target'],int(r['anchor'])))
    for row in sorted(subset,key=lambda r:(int(r['anchor']),r['target'])):
        chosen.setdefault('first '+row['state'],row)
    unique = {(r['target'],r['anchor']):r for r in chosen.values()}
    for row in unique.values():
        t = int(row['anchor'])
        limits = {k:(t if k==row['target'] else t-960) for k in sound}
        if row['station']:
            k = row['station']
            limits[k]=max(limits[k],arrival(row))
        for loud in (False,True):
            partial = {k:cropped(sound[k],i,d,loud) for k,i in limits.items()}
            for k,m in partial.items():
                old = marks[k][marks[k][:,0]<=limits[k]]
                np.testing.assert_array_equal(m[:,0],old[:,0])
                np.testing.assert_allclose(m[:,1:],old[:,1:],atol=1e-10,rtol=0.)
            history = {k:p.trains(k,m) for k,m in partial.items()}
            audit(row,history,partial,tracks,p)
    print(day,len(rows),'decisions',len(unique),'waveform checks twice, alerts checked',
          sum(x['state']=='issued' for x in unique.values()),flush=True)


if __name__=='__main__':
    a = ArgumentParser(description=__doc__)
    a.add_argument('reader',type=Path)
    a.add_argument('data',type=Path)
    a.add_argument('warnings',type=Path)
    args=a.parse_args()
    d,p = load(args.reader,['detect','predict'])
    resampling()
    hashes = pins(args.data,'sides')
    by = defaultdict(list)
    for row in read(args.warnings):
        by[row['day']].append(row)
    for r in roster():
        replay(r,by.pop(r['file'][:10],[]),hashes,args.data,d,p)
    if by:
        raise ValueError('Unexpected dates')
