"""Open the four-channel target lists only after the prediction commit."""
from argparse import ArgumentParser
from collections import defaultdict
import hashlib
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from detect import one_device
from predict import first_after,load,write,BUOYS,MIN,hashes


def evaluate(marks,r):
    anchor = int(r['anchor'])
    uv = np.array([float(r['u']),float(r['v'])])
    nearest = first_after(marks,uv,anchor)
    code = 'missing' if nearest is None else 'early' if nearest-anchor<MIN else 'valid'
    return dict(file_date=r['file_date'],target=r['target'],anchor=anchor,
                detected=nearest or '',state=code)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('output',type=Path)
    a = p.parse_args()
    # Require the committed side-only estimates. No revised forecasts here.
    lock = HERE/'predictions.lock'
    for line in lock.read_text().splitlines():
        pin,name = line.split()
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=pin:
            raise ValueError('Prediction input differs: '+name)
    pins = hashes(a.folder,'sides') | hashes(a.folder,'top')
    by = defaultdict(list)
    for r in load(HERE/'predictions.csv'):
        by[r['file_date'],r['target']].append(r)
    results = []
    for section in load(HERE/'sections.csv'):
        day = section['file'][:10]
        for b in BUOYS:
            targets = one_device(a.folder,day,b,pins,four=True)
            queries = by.pop((day,b),[])
            results.extend(evaluate(targets,r) for r in queries)
            print(day,b,len(targets),'marks,',len(queries),'queries',flush=True)
    if by or not results:
        raise ValueError('Check the forecast roster')
    write(a.output,list(results[0]),results)


if __name__=='__main__':
    main()
