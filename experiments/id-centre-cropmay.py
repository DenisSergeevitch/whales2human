"""S04 boundary sensitivity using the same worksheet targets across arms."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import xlrd

source = Path(sys.argv[2]).read_bytes()
if sha256(source).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Expected the published T-3306 strictagree script')
m = {}
exec(compile(source.split(b'\nexpected = ')[0],sys.argv[2],'exec'),m)


def screen(v):
    return (4<=len(v)<=7 and v[-1]-v[0]<=192000 and
            all(5760<=z<=43200 for z in np.diff(v)))


def process(x,line,counts):
    pad = {'padtype':'line'} if line else {}
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,8,5,**pad))
    t = m['detect'](y,24,960)
    groups,stats = m['proposals'](y,t,None)
    gap = groups['inclusive','gap']
    rms = groups['inclusive','level']
    counts.update(runs=1,peaks=len(t),edge=int(((t<=960)|(len(y)-1-t<=960)).sum()),
                  large=0,blocked=0,cuts=stats['inclusive','level']['accepted'])
    for ix in gap:
        if len(ix)<8:
            continue
        loc = []
        for p in t[ix]:
            start = max(0,p-144)
            loc.append(start+np.argmax(abs(y[start:p+145])))
        counts['large']+=1
        counts['blocked']+=int(min(loc)<48 or max(loc)+144>len(y))
    return t,[t[ix] for ix in rms if len(ix)>=2]


def score(result,times,start):
    peaks,outputs = result
    target = np.rint((times-start/60000)*96000).astype(int)
    assert min(np.diff(target))>384
    links = m['align'](peaks,target)
    complete = len(links)==len(target)
    hit = [v for v in outputs if len(v)==len(target) and max(abs(v-target))<=192]
    assert bool(hit)==(complete and any(set(v)==set(peaks[list(links.values())]) for v in outputs))
    return dict(complete=int(complete),rms=int(bool(hit)),screen=int(any(screen(v) for v in hit)))


arms = ('full','crop','line')
totals = defaultdict(Counter)
for date,files in m['inventory']('S04'):
    x,fs = m['sf'].read(files['.flac'])
    assert fs==60000 and x.ndim==1 and m['sf'].info(files['.flac']).subtype=='PCM_16'
    table = xlrd.open_workbook(str(files['.xls'])).sheet_by_index(0)
    common = Counter(files=1,listed=table.nrows-1,invalid=0,left_short=0,right_short=0,eligible=0)
    stats = {arm:Counter() for arm in arms}
    full = process(x,False,stats['full'])
    for i in range(1,table.nrows):
        row = table.row_values(i)
        times = np.array(sorted(z for z in row[4:] if isinstance(z,float)))
        if len(times)<2 or row[0]!=len(times) or not np.isfinite(times).all():
            common['invalid']+=1
            continue
        lo,hi = round(times[0]*fs)-30000,round(times[-1]*fs)+30000
        common['left_short']+=int(lo<0)
        common['right_short']+=int(hi>len(x))
        if lo<0 or hi>len(x):
            continue
        common['eligible']+=1
        scores = {'full':score(full,times,0)}
        for arm in ('crop','line'):
            scores[arm] = score(process(x[lo:hi],arm=='line',stats[arm]),times,lo)
        for arm in arms:
            stats[arm].update(scores[arm])
            for ref in ('full','crop'):
                for key,val in scores[arm].items():
                    delta = val-scores[ref][key]
                    stats[arm][key+'_gain_vs_'+ref]+=int(delta>0)
                    stats[arm][key+'_loss_vs_'+ref]+=int(delta<0)
    for arm in arms:
        for label in ('all',date):
            totals[label,arm].update(common)
            totals[label,arm].update(stats[arm])
assert totals['all','full']['listed']==758
out = []
for (date,arm),c in totals.items():
    for ref in ('full','crop'):
        for k in ('complete','rms','screen'):
            assert c[k]-totals[date,ref][k]==c[k+'_gain_vs_'+ref]-c[k+'_loss_vs_'+ref]
    out.append(dict(date=date,arm=arm,**c))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
