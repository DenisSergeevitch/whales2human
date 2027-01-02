"""After the public lock, corroborate the first four-channel return with Top alone."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import HERE, load, locked, read, roster
from warn import array, pins


def peaks(y,d):
    idx = d.peaks(sosfilt(d.BAND,y.astype(float))**2)
    return idx[np.max(np.abs(y[idx[:,None]+np.arange(-32,32)]),axis=1)<.999]


def check(row,four,top,p):
    t = int(row['anchor'])
    q = p.first_after(four,np.array([float(row['x']),float(row['y'])]),t)
    status = 'missing' if q is None else 'early' if q-t<5600 else 'unconfirmed'
    match = ''
    if status=='unconfirmed':
        candidates = top[abs(top-q)<=16]
        if len(candidates)>1:
            raise ValueError('Suppression failure')
        if len(candidates):
            match = int(candidates[0])
            status = 'confirmed'
    return dict(day=row['day'],target=row['target'],anchor=t,four=q or '',top=match,state=status)


def main():
    a = ArgumentParser(description=__doc__)
    a.add_argument('reader',type=Path)
    a.add_argument('data',type=Path)
    a.add_argument('out',type=Path)
    args=a.parse_args()
    locked()
    d,p = load(args.reader,['detect','predict'])
    hashes = pins(args.data,'sides') | pins(args.data,'top')
    requests = defaultdict(list)
    for row in read(HERE/'warnings.csv'):
        if row['mode']=='positions':
            requests[row['day'],row['target']].append(row)
    out = []
    for r in roster():
        day = r['file'][:10]
        for b in r['targets']:
            raw = np.stack([array(args.data,hashes,day,b,c) for c in ('A','B','C','Top')])
            four,top = d.detect(raw),peaks(raw[-1],d)
            rows = requests.pop((day,b),[])
            out.extend(check(q,four,top,p) for q in rows)
            print(day,b,len(four),len(top),len(rows),flush=True)
    if requests or not out:
        raise ValueError('Forecast roster')
    p.write(args.out,list(out[0]),out)


if __name__=='__main__':
    main()
