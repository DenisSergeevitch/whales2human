"""Fixed gap-center RMS against whole-late RMS in the #3398 turnover replay."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def load(directory):
    driver = directory/'id-centre-rejointurn.py'
    if sha256(driver.read_bytes()).hexdigest()!='62522e9aa69cf7650aa4fd60dd873c19b717c45152b8b6a455eb1fd91f00b51e':
        raise ValueError('Expected #3398 id-centre-rejointurn.py')
    m = runpy.run_path(str(driver))
    return m,m['load'](directory/'id-centre-rejoin.py')


def midpoint(x):
    t = x[:,0]
    delays = x[:,1:]-t[:,None]
    dt = t-t.mean()
    slope = dt@(delays-delays.mean(axis=0))/(dt@dt)
    estimate = delays.mean(axis=0)+(5-t.mean())*slope
    fit = np.linalg.lstsq(np.c_[np.ones(len(t)),t],delays,rcond=None)[0]
    assert np.max(abs(estimate-np.array([1.,5.])@fit))<1e-12
    return estimate


def costs(m,pre,post):
    left = np.stack([midpoint(pre[i]) for i in range(5)])
    right = np.stack([midpoint(post[i]) for i in range(6)])
    mid = np.sqrt(np.mean((left[:,None,:]-right[None,:,:])**2,axis=2))
    return {'late':m['matrix'](pre,post),'mid':mid}


def totals(c):
    c = c.copy()
    c['turn_errors'] = c['wrong']+c['departed_issued']
    c['all_errors'] = c['turn_errors']+c['intact_wrong']
    return c


def replay(m,g,rate):
    calibration = defaultdict(list)
    thresholds = {}
    stats = defaultdict(Counter)
    paired = defaultdict(Counter)
    for run,index,pre,post in m['scenes'](g,rate):
        matrices = costs(m,pre,post)
        if run==0:
            for name,c in matrices.items():
                calibration[name].extend(c.diagonal())
            continue
        if not thresholds:
            for name,v in calibration.items():
                assert len(v)==155
                thresholds[name] = sorted(v)[147]
            assert thresholds['late']==m['threshold'](g,rate)
        scene = {name:totals(m['evaluate'](c,thresholds[name])['both']) for name,c in matrices.items()}
        for panel in (run,'all'):
            for name,c in scene.items():
                stats[panel,name].update(c)
            for k in ('intact_wrong','turn_errors','all_errors'):
                diff = scene['mid'][k]-scene['late'][k]
                direction = 'fewer' if diff<0 else 'more' if diff>0 else 'same'
                paired[panel][k+'_'+direction]+=1
    for run in (1,2,3,'all'):
        late,mid = stats[run,'late'],stats[run,'mid']
        comparisons = {k+'_'+d:paired[run][k+'_'+d] for k in ('intact_wrong','turn_errors','all_errors')
                       for d in ('fewer','same','more')}
        assert sum(comparisons.values())==3*late['scenes']
        for name,c in [('late',late),('mid',mid)]:
            yield dict(rate=rate or 'clean',run=run,method=name,threshold_seconds=format(thresholds[name],'.9g'),**c,**comparisons)


if __name__=='__main__':
    m,g = load(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
    output = [r for rate in m['rates'] for r in replay(m,g,rate)]
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
