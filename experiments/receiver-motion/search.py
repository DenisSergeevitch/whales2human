"""Find eight exact witnesses. Use a new empty output directory.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python search.py DATA DEST
    python verify.py DATA DEST/*.json
"""
from pathlib import Path
import json,sys

from inputs import raw,problem
from linear import initial
from proposal import build
from verify import certify


def search(data,start,stress,fixed):
    p = problem(data,start,stress,fixed)
    fast = dict(prefer='feasible',max_shift=8,fit=.50,khi=.85)
    methods = [fast,{}] if start==2173 and not fixed else [{},fast]
    for settings in methods:
        point = initial(p,vz=2,timeout=60,**settings)
        if point is None:
            continue
        for R in [1000,500,1250,1750,3750,7500,15000]:
            w = build(p,point,R)
            try:
                report = certify(p,w,generate=True)
            except AssertionError as exc:
                print('candidate failed',R,exc)
                continue
            if report['near']:
                return w,report
    raise RuntimeError('inconclusive search')


def main(data_path,out):
    out.mkdir(exist_ok=True,parents=True)
    if list(out.iterdir()):
        raise RuntimeError('choose an empty output directory')
    data = raw(data_path)
    for start in (2173,2092):
        for stress in (False,True):
            for fixed in (True,False):
                w,report = search(data,start,stress,fixed)
                filename = f"{start}_{'stress' if stress else 'primary'}_{'fixed' if fixed else 'free'}.json"
                with (out/filename).open('x') as f:
                    json.dump(w,f)
                print(json.dumps(report,sort_keys=True),flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
