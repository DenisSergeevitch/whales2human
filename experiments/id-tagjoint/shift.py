"""Hold calibration fixed and displace either or both test alignments."""
from contextlib import redirect_stdout
import csv
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE.parent/'tag-motion-clicks/check.py'))


def panels(clicks, data):
    meta = HERE.parent/'behaviour-labels'
    pins = {s.split()[-1]:s.split()[0] for s in m['lines'](meta/'inputs.sha256',m['PINS'])}
    wear = {r['tag']:(float(r['on_whale_s']),float(r['off_whale_s']))
            for r in csv.DictReader(m['lines'](meta/'deployments.csv',m['WEAR']))}
    results = {}
    with redirect_stdout(None):
        times = m['times'](clicks)
        for date,a,b,shift in m['DATES']:
            groups = m['blocks'](a,b,shift,wear,times)
            streams = [m['sensors'](data/name,pins[name]) for name in (a+'prh10.mat',b+'prh10.mat')]
            z = m['score'](streams,groups,a,shift,False)
            if z is None:
                continue
            joint = z[0,:3,None,:]+z[1,None,:3,:]
            results[date] = (1+np.sign(joint))/2
    return results


def main(clicks, data):
    panels_by_day = panels(clicks, data)
    assert m['METHODS'][:3] == ('fast','-17','+17')
    scores = []
    with (HERE/'shift.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('scope a_s b_s windows correct ties losses recoveries accuracy'.split())
        for day, grid in [*panels_by_day.items(),('pooled',np.concatenate(list(panels_by_day.values()),axis=2))]:
            for i,a in enumerate((0,-17,17)):
                for j,b in enumerate((0,-17,17)):
                    x = grid[i,j]
                    diff = x-grid[0,0]
                    out.writerow([day,a,b,len(x),sum(x==1),sum(x==.5),
                                  np.maximum(-diff,0).sum(),np.maximum(diff,0).sum(),f'{x.mean():.8f}'])
            if day != 'pooled':
                u = grid.mean(axis=2)
                scores.append([u[0,0],u[1:,0].mean(),u[0,1:].mean(),
                               (u[1,1]+u[2,2])/2,(u[1,2]+u[2,1])/2])
    s = np.array(scores)
    print('neither, A, B, both same, both opposed')
    for day, row in zip(panels_by_day,s):
        print(day, row)
    print('equal date',s.mean(axis=0))
    drops = s[:,:1]-s[:,1:]
    omit = (drops.sum(axis=0)-drops)/(len(s)-1)
    print('omitted drop ranges',omit.min(axis=0),omit.max(axis=0))


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
