"""Fresh synthetic runs, frozen thresholds, clean versus independent continuous errors."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def load(directory):
    path = Path(directory)/'id-bandnull-rejoinmid.py'
    if sha256(path.read_bytes()).hexdigest()!='2dda00b338d74f72d7bdbc671d8693a3861c2eaf734a9283fb20dd6e8b7cede9':
        raise ValueError('Expected integrated #3398 id-bandnull-rejoinmid.py')
    mid = runpy.run_path(str(path))
    turn,g = mid['load'](path.parent)
    return turn,g,mid


def cutoffs(turn,g,mid):
    calibration = defaultdict(list)
    for run,index,pre,post in turn['scenes'](g,1000):
        if run:
            break
        for method,c in mid['costs'](turn,pre,post).items():
            calibration[method].extend(c.diagonal())
    assert all(len(v)==155 for v in calibration.values())
    cuts = {k:sorted(v)[147] for k,v in calibration.items()}
    assert cuts['late']==turn['threshold'](g,1000)
    return cuts


def arrivals(g,run,index,side,noisy=True):
    x = g['source'](run,index,side)
    if noisy:
        x = x+np.random.default_rng([3398,run,index,side]).uniform(-.0005,.0005,size=x.shape)
    return x


def scenes(g,noisy=True):
    for run in (4,5,6):
        for index in range(31):
            pre,post = {},{}
            for side in range(6):
                clean = arrivals(g,run,index,side,False)
                values = arrivals(g,run,index,side,True) if noisy else clean
                if side<5:
                    pre[side] = values[clean[:,0]<4]
                post[side] = values[clean[:,0]>=6]
            assert min(map(len,[*pre.values(),*post.values()]))>=4
            yield run,index,pre,post


def shared(turn,matrices,cuts):
    decisions = {}
    for name,c in matrices.items():
        decisions[name] = {}
        for j,ids,cost in turn['variants'](c):
            v = turn['choose'](cost,cuts[name])['both']
            decisions[name][j] = np.where(v<0,-1,ids[v])
    summary = Counter()
    for j,a in decisions['late'].items():
        b = decisions['mid'][j]
        truth = np.arange(5)
        for group,mask in ([('intact',truth>=0)] if j is None else
                           [('turn',truth>=0),('departed',truth==j),('survivor',truth!=j)]):
            wrong = mask & (a>=0) & (b>=0) & (a!=truth) & (b!=truth)
            summary[group+'_joint_wrong'] += int(wrong.sum())
            summary[group+'_same_wrong'] += int((wrong & (a==b)).sum())
    for k in ('_joint_wrong','_same_wrong'):
        assert summary['turn'+k]==summary['departed'+k]+summary['survivor'+k]
    return summary


def score(turn,g,mid,cuts,noisy):
    stats = defaultdict(Counter)
    paired = defaultdict(Counter)
    for run,index,pre,post in scenes(g,noisy):
        matrices = mid['costs'](turn,pre,post)
        summary = shared(turn,matrices,cuts)
        counts = {name:mid['totals'](turn['evaluate'](c,cuts[name])['both']) for name,c in matrices.items()}
        for panel in (run,'all'):
            paired[panel].update(summary)
            for name,c in counts.items():
                stats[panel,name].update(c)
            for key in ('intact_wrong','turn_errors','correct'):
                diff = counts['mid'][key]-counts['late'][key]
                direction = 'fewer' if diff<0 else 'more' if diff>0 else 'same'
                paired[panel][key+'_'+direction]+=1
    for run in (4,5,6,'all'):
        for name in ('late','mid'):
            c = stats[run,name]
            assert c['scenes']==(93 if run=='all' else 31)
            d = paired[run]
            for k in ('intact_wrong','turn_errors','correct'):
                for direction in ('fewer','same','more'):
                    d[k+'_'+direction]+=0
            assert d['turn_same_wrong']<=d['turn_joint_wrong']<=c['turn_errors']
            yield dict(condition='uniform' if noisy else 'clean',run=run,method=name,
                       cutoff_seconds=format(cuts[name],'.9g'),**c,**d)


if __name__=='__main__':
    turn,g,mid = load(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent)
    cuts = cutoffs(turn,g,mid)
    out = [r for noisy in (False,True) for r in score(turn,g,mid,cuts,noisy)]
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
