"""Retain the published median gap in the moving-bottom controls."""
from pathlib import Path
import csv
import sys
import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0,str(Path(__file__).resolve().parent))
from score import C,EPS,M,panel,witness
from forward import paths,signals,grade
from audit import spectrum


def retime(t, sol, gap):
    n, a = t.n, t.n//4
    speed, sign, r0,z0,r1,z1 = sol
    nt = n-1
    central = 0 if 4*a>nt else (1 if nt%2 else 2)
    m = 2*a+central
    assert m > nt/2
    intervals = np.full(nt,(t.sec-m*gap)/(nt-m))
    intervals[:a] = intervals[-a:] = gap
    if central:
        i = (nt-central)//2
        intervals[i:i+central] = gap
    if intervals.min()<.3 or intervals.max()>15:
        return 'gap',None
    moving = t.sec-2*a*gap
    travel = speed*(t.sec+(np.hypot(r0,t.H-z0)-np.hypot(r1,t.H-z1))/C)*(nt-2*a)/nt
    if moving <= travel/C or travel/(moving-travel/C) > 10-EPS:
        return 'speed',None
    direct = np.r_[0,np.cumsum(intervals)]
    phase = np.clip((direct-a*gap)/moving,0.,1.)
    r = r0+phase*(r1-r0)
    w = M*(t.med+(phase-.5)*sign*t.drift)
    z = w*np.sqrt(.25+r**2/(4*t.H**2-w**2))
    D,E,_,_ = paths(t,r,z)
    emit = direct-(D-D[0])/C
    stamp = emit+D/C
    delta = (E-D)/M
    assert np.all(np.hypot(np.diff(r),np.diff(z)) <= 10*np.diff(emit))
    assert abs(np.ptp(stamp)-t.sec)<EPS and abs(np.median(np.diff(stamp))-gap)<EPS
    assert abs(np.median(delta)-t.med)<EPS and abs(np.ptp(median_filter(delta,5))-t.drift)<EPS
    return f'{travel/(moving-travel/C):.6f}',(emit,r,z,w)


def main(path):
    tracks,_ = panel(path)
    with path.open(newline='') as f:
        gaps = {j:float(r['med_ici_s']) for j,r in enumerate(csv.DictReader(f,delimiter='\t'),2)}
    print('line gap speed_bound | selected direct half and pass (moving fixed single internal) | recovers')
    for t in tracks:
        cert = min((q for s in (-1,1) if (q:=witness(t,s)) and q[0]<=10-EPS),default=None)
        if cert is None:
            continue
        speed,data = retime(t,cert,gaps[t.line])
        if data is None:
            print(t.line,gaps[t.line],'abstain',speed)
            continue
        emit,r,z,_ = data
        outcome = []
        for kind in ('moving','fixed','single','internal'):
            values = signals(t,data,kind)
            preferred, ok, _, rec = grade(t,values)
            x,y = (np.full_like(r,r[0]),np.full_like(z,z[0])) if kind=='fixed' else (r,z)
            j,judge,_ = spectrum(cert,kind,(emit,np.array(paths(t,x,y))))
            assert (preferred,ok) == ('d'+str(j+1),judge)
            outcome.append(preferred+'='+str(int(ok)))
            if kind == 'moving':
                recovers = rec
        print(t.line,gaps[t.line],speed,*outcome,int(recovers))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
