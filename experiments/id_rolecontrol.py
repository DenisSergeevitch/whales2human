"""Role reversal audit on #1511's exact overlaps."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy
import numpy as np

with redirect_stdout(io.StringIO()):
    src = runpy.run_path(str(Path(__file__).with_name('id_coincident.py')))
    links = list(src['intersections']())
    selected = list(src['select'](links,True))
shifts = {(i,j):d for i,j,d in links}
audio,labels,marks,p = [src[k] for k in ('audio','label','marks','p')]


def peak(x,times,offset):
    ac = np.mean([p['curve'](x[t-offset:t-offset+441]) for t in times],axis=0)
    return p['lags'][ac.argmax()]


rows = []
for i,j,a,b in selected:
    if {str(labels[i]),str(labels[j])}!={'5560','5561'} or src['kind'][i]!='1+1+3':
        continue
    d = shifts[i,j]
    if str(labels[i])!='5560':
        i,j,a,b,d = j,i,b,a,-d
    lo = max(0,d)
    hi = min(len(audio[i]),len(audio[j])+d)
    assert np.array_equal(audio[i][lo:hi],audio[j][lo-d:hi-d])
    onset = marks[j][0]+d-marks[i][0]
    trains = [t[(t>=lo+1764)&(t<hi-441)] for t in (a,b+d)]
    assert min(map(len,trains))>=4
    peaks = np.array([[peak(audio[i],t,k) for t in trains] for k in (88,1411)])
    rows.append((str(src['day'][i]),i,j,onset,peaks))
rows.sort()
assert len(rows)==10 and all(r[0]=='2005-01-23' for r in rows[:4])
gallery = np.stack([r[-1] for r in rows[:4]])
print('date clips onset_samples then peaks for aligned and earlier windows')
for day,i,j,onset,x in rows:
    print(day,i,j,onset,*x.flatten())
for m in range(2):
    print('aligned' if m==0 else 'earlier','clips cost matrix in samples, order credit, peak credit, true false double neither')
    total = []
    for day,i,j,onset,x in rows[4:]:
        assert day>'2005-01-23'
        cost = np.median(abs(x[m,:,None]-gallery[:,m,None,:]),axis=0)
        gap = np.trace(cost[:,::-1])-np.trace(cost)
        accepted = cost<=4.41
        result = [int(onset<0),(np.sign(gap)+1)/2,np.trace(accepted),np.trace(accepted[:,::-1]),
                  accepted.all(1).sum(),(~accepted.any(1)).sum()]
        print(i,j,*cost.flatten(),*result)
        total.append(result)
    print('sum',*np.sum(total,axis=0))
