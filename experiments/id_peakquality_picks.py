"""Export unfiltered picks for an offline BLE agreement check."""
import json
from pathlib import Path
import sys
import numpy as np


def export(src,mono,root):
    sys.path[:0] = [str(d.resolve()) for d in (Path(__file__).parent,src,mono)]
    import adeon_listener
    import id_crossmono as raw
    import id_crossmono_repeat as repeat
    import id_peakquality as fit
    fit.listener = adeon_listener
    mu, sd, full, level = fit.train(src,root)
    for direction, stamp, j, ka, kb, q, target, others, offset, name, first in fit.trials(src,root):
        with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as z:
            stream = z['times']-offset
            x = z['x']
        early = raw.cut(stream, j, 0, 10)
        late = raw.cut(stream, j, 9.01, 19)
        picks = repeat.search(q,[early,late])
        ix = np.searchsorted(stream,picks+20*j)
        np.testing.assert_allclose(stream[ix]-20*j,picks,rtol=0,atol=1e-9)
        v = (x[ix]-mu)/sd
        flags = np.stack([picks,v[:,0]*level[1]+level[0],v@full[1:]+full[0]],axis=1)
        yield dict(direction=direction,file=stamp,block=j,a=int(ka),b=int(kb),first=first,
                   target=target.tolist(),other=others.tolist(),picks=flags.tolist())


def check(path):
    totals = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        for i, method in enumerate(['raw','level','full']):
            picked = sorted(p[0] for p in row['picks'] if not i or p[i]>=0)
            if len(picked)<4:
                picked = []
            remaining = list(row['target'])
            hits = other = 0
            for t in picked:
                match = next((u for u in remaining if abs(t-u)<=.0010000001),None)
                if match is not None:
                    hits += 1
                    remaining.remove(match)
                else:
                    other += any(abs(t-u)<=.0010000001 for u in row['other'])
            key = row['direction'],method
            totals.setdefault(key,np.zeros(7,int))
            totals[key] += [1,bool(picked),len(picked),hits,other,len(row['target']),
                            hits>=4 and 5*hits>=4*len(picked)]
    print('sample method queries issued picks hits other total recovered')
    for key,v in totals.items():
        print(*key,*v)


if __name__ == '__main__':
    if len(sys.argv)>1:
        src,mono,root,out = map(Path,sys.argv[1:])
        with out.open('w') as f:
            for row in export(src,mono,root):
                print(json.dumps(row,separators=(',',':'),allow_nan=False),file=f)
    else:
        check(Path(__file__).with_name('id-peakquality-picks.jsonl'))
