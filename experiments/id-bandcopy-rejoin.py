"""Known simulated tracks with one continuation hidden. No waveform processing."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import numpy as np

source = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('id-centre-rejoin.py')
block = source.read_bytes().split(b'\ndef costs(')[0]
assert sha256(block).hexdigest()=='405d9ac2d3f547113a7676d5d355ac24da4b2c1368879eb576e23fa694f5b40a'
m = {}
exec(compile(block,str(source),'exec'),m)
rules = ('nearest','mutual','threshold','both')


def residual(pre,post):
    t,z = m['features'](pre)
    u,w = m['features'](post)
    assert np.all(t<4) and np.all(u>=6) and min(len(t),len(u))>=4
    x = t-t.mean()
    slope = x@(z-z.mean(axis=0))/(x@x)
    predicted = z.mean(axis=0)+(u-t.mean())[:,None]*slope
    # Independent least-squares computation on the uncentered design.
    coefficients = np.linalg.lstsq(np.column_stack((np.ones_like(t),t)),z,rcond=None)[0]
    check = np.column_stack((np.ones_like(u),u))@coefficients
    assert np.max(abs(check-predicted))<1e-12
    return np.sqrt(np.mean((predicted-w)**2))


def choose(c,threshold):
    # Costs alone. All row and column minima computed on the supplied matrix.
    row = c==c.min(axis=1,keepdims=True)
    col = c==c.min(axis=0,keepdims=True)
    row &= row.sum(axis=1,keepdims=True)==1
    col &= col.sum(axis=0,keepdims=True)==1
    good = c<=threshold
    out = {}
    for rule,mask in zip(rules,(row,row&col,row&good,row&col&good)):
        assert np.all(mask.sum(axis=1)<=1)
        out[rule] = np.where(mask.any(axis=1),mask.argmax(axis=1),-1)
    return out


def evaluate(cost,threshold):
    result = {}
    intact = choose(cost,threshold)
    n = len(cost)
    ids = np.arange(n)
    for rule,v in intact.items():
        result[rule] = Counter(queries=n,correct=int(sum(v==ids)),wrong=int(sum((v>=0)&(v!=ids))),
                               held=int(sum(v<0)),absent_issue=0,absent_held=0,
                               correct_then_held=0,correct_then_issue=0,other_queries=0,
                               other_correct=0,other_wrong=0,other_held=0,other_changes=0)
    for j in ids:
        keep = ids[ids!=j]
        cropped = cost[:,keep]
        selected = choose(cropped,threshold)
        # Permuting the matrix cannot change decisions after undoing indexing.
        rev = choose(cropped[::-1,::-1],threshold)
        for rule,v in selected.items():
            w = rev[rule][::-1]
            assert np.array_equal(v,np.where(w<0,-1,len(keep)-1-w))
            v = np.where(v<0,-1,keep[v])
            c = result[rule]
            c.update(absent_issue=int(v[j]>=0),absent_held=int(v[j]<0),
                     correct_then_held=int(v[j]<0 and intact[rule][j]==j),
                     correct_then_issue=int(v[j]>=0 and intact[rule][j]==j),
                     other_queries=len(keep),other_correct=int(sum(v[keep]==keep)),
                     other_wrong=int(sum((v[keep]>=0)&(v[keep]!=keep))),
                     other_held=int(sum(v[keep]<0)),
                     other_changes=int(sum(v[keep]!=intact[rule][keep])))
    for c in result.values():
        c['scenes_with_false'] = int(c['absent_issue']>0)
        assert c['correct']==c['correct_then_held']+c['correct_then_issue']
        assert c['absent_issue']+c['absent_held']==c['queries']
        assert c['other_queries']==c['other_correct']+c['other_wrong']+c['other_held']
    return result


support = defaultdict(Counter)
totals = defaultdict(Counter)
calibration = []
seen = set()
threshold = None
for run,index,arrivals in m['scenes']():
    assert (run,index) not in seen and run in range(4)
    seen.add((run,index))
    pre,post = m['fragments'](arrivals)
    assert len(arrivals)==5
    support[run].update(scenes=1,pre=len(pre),post=len(post),eligible=int(len(pre)==len(post)==5))
    if len(pre)!=5 or len(post)!=5:
        continue
    ids = sorted(pre)
    assert set(ids)==set(post)
    if run==0:
        assert threshold is None
        calibration.extend(residual(pre[i],post[i]) for i in ids)
        continue
    if threshold is None:
        threshold = sorted(calibration)[(95*len(calibration)+99)//100-1]
    matrix = np.array([[residual(pre[i],post[j]) for j in ids] for i in ids])
    assert np.isfinite(matrix).all()
    for rule,c in evaluate(matrix,threshold).items():
        totals[run,rule].update(c)
        totals['held',rule].update(c)
assert len(calibration)==5*support[0]['eligible']
outputs = []
for run in (1,2,3,'held'):
    for rule in rules:
        c = totals[run,rule]
        assert c['queries']==5*(support[run]['eligible'] if run!='held' else sum(support[r]['eligible'] for r in (1,2,3)))
        outputs.append(dict(run=run,rule=rule,threshold_seconds=threshold,**c))
for suffix,rows in [('',outputs),('-support',[dict(run=k,**c) for k,c in sorted(support.items())])]:
    with Path(__file__).with_name('id-bandcopy-rejoin'+suffix+'.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
