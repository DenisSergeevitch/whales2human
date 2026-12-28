"""Common annotation shifts in the frozen #3292 Ward comparison."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.cluster.hierarchy import linkage, cut_tree
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.distance import pdist, squareform
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
folder = Path(sys.argv[1])
shifts = (0,-192,-96,-48,48,96,192)
reference = here/'id-bandnull-remotesplit.csv'
raw = reference.read_bytes() if reference.exists() else subprocess.check_output(
    ['git','show','4d449d50b44849c6be3000fbe84b2673c5c49474:experiments/id-bandnull-remotesplit.csv'])
assert sha256(raw).hexdigest() == '448c1a9dcb46dd8f6422e0cd06ee10da7cb53f11d12c1c617138bbcc024423d3'
baseline = {r['panel']:r for r in csv.DictReader(raw.decode().splitlines())}
manifest = subprocess.check_output(['git','show','134c8a46e:experiments/paired-opening.sha256']).decode()
files = {}
for line in manifest.splitlines():
    if 'Remote/' in line:
        digest, path = line.split()
        path = folder/Path(path).name
        assert sha256(path.read_bytes()).hexdigest() == digest
        files[path] = digest
assert len(files) == 66


def number(name):
    return int(name.split('-')[1].rstrip('bc'))


def worksheet(name):
    sheet = xlrd.open_workbook(str(folder/(name+'.xls'))).sheet_by_index(0)
    rows = [[x for x in sheet.row_values(i) if isinstance(x,float)] for i in range(sheet.nrows)]
    rows = [r for r in rows if len(r)>=2]
    pooled, index = [], {}
    for t in sorted({x for row in rows for x in row}):
        if not pooled or t-pooled[-1] >= .0005:
            pooled.append(t)
        index[t] = len(pooled)-1
    truth = Counter(frozenset(index[x] for x in r) for r in rows)
    cuts = np.flatnonzero(np.diff(pooled)>.55)+1
    return np.rint(np.array(pooled)*96000).astype(int), np.split(np.arange(len(pooled)),cuts), truth


def partition(indices, peaks, y):
    if len(indices)<8:
        return 'small', set()
    seen, spectra = set(), []
    for p in peaks:
        if p is None or p<48 or p+144>len(y):
            return 'incomplete', set()
        if p in seen:
            return 'repeat', set()
        seen.add(p)
        spectrum = np.abs(np.fft.rfft(y[p-48:p+144]*np.hanning(192)))[4:49]
        norm = np.linalg.norm(spectrum)
        if not norm:
            return 'zero',set()
        spectra.append(spectrum/norm)
    d = pdist(spectra)
    first = cut_tree(linkage(d,method='ward'),n_clusters=2).ravel()==0
    if min(first.sum(),(~first).sum()) < 3:
        return 'size', set()
    distances = squareform(d)
    silhouette = []
    for i, row in enumerate(distances):
        same = first==first[i]
        within = row[same].sum()/(same.sum()-1)
        between = row[~same].mean()
        silhouette.append((between-within)/max(within,between) if max(within,between) else 0.)
    if np.mean(silhouette)<.5:
        return 'weak', set()
    return 'split',{frozenset(indices[first]),frozenset(indices[~first])}


def peak(center, y):
    left = max(0,center-144)
    right = min(len(y),center+145)
    return left+int(np.abs(y[left:right]).argmax()) if left<right else None


def measure(frames, groups, truth, y):
    counts = {s:Counter(rows=sum(truth.values()),distinct=len(truth),groups=len(groups)) for s in shifts}
    stable = Counter()
    for ix in groups:
        parent = frozenset(ix)
        forecast, peaks, final = {}, {}, {}
        for shift in shifts:
            c = counts[shift]
            p = [peak(j,y) for j in frames[ix]+shift] if len(ix)>=8 else []
            peaks[shift] = p
            c['searched'] += len(p)
            c['same_peak'] += sum(x==v and x is not None for x,v in zip(p,peaks[0]))
            reason, children = partition(ix,p,y)
            forecast[shift] = children
            final[shift] = children or {parent}
            c[reason] += 1
            for veto in ('incomplete','repeat','zero'):
                c[veto] += 0
            c['gap'] += truth[parent]
            c['lost'] += truth[parent] if children else 0
            c['gain'] += sum(truth[k] for k in children)
            c['gain_unique'] += len(children.intersection(truth))
            c['lost_unique'] += int(bool(children) and parent in truth)
            c['both_exact'] += int(bool(children) and children.issubset(truth))
            c['score'] += sum(truth[k] for k in final[shift])
            c['unique'] += len(final[shift].intersection(truth))
            c['false_children'] += len(children.difference(truth))
            c['new_false_children'] += len((children-forecast[0]).difference(truth))
            c['new_false_parents'] += int(not children and bool(forecast[0]) and parent not in truth)
            c['retained_children'] += len((children & forecast[0]).intersection(truth))
            c['lost_children'] += len((forecast[0]-children).intersection(truth))
            c['new_exact_children'] += len((children-forecast[0]).intersection(truth))
            c['rows_lost'] += sum(truth[k] for k in final[0]-final[shift])
            c['rows_new'] += sum(truth[k] for k in final[shift]-final[0])
            c['new_split'] += int(bool(children) and not forecast[0])
            if forecast[0]:
                mode = 'same' if children==forecast[0] else ('changed' if children else 'stopped')
                c['cut_'+mode] += 1
                if forecast[0].issubset(truth):
                    c['exact_'+mode] += 1
            assert set().union(*final[shift])==parent and sum(map(len,final[shift]))==len(parent)
        stable['original_splits'] += int(bool(forecast[0]))
        stable['original_both_exact'] += int(bool(forecast[0]) and forecast[0].issubset(truth))
        stable['original_exact_children'] += len(forecast[0].intersection(truth))
        same = bool(forecast[0]) and all(v==forecast[0] for v in forecast.values())
        stable['same_splits'] += int(same)
        stable['same_both_exact'] += int(same and forecast[0].issubset(truth))
        stable['same_exact_children'] += len(set.intersection(*forecast.values()).intersection(truth))
        stable['new_false_union'] += len((set.union(*forecast.values())-forecast[0]).difference(truth))
        stable['all_exact_rows'] += sum(truth[k] for k in set.intersection(*final.values()))
    return counts, stable


names = sorted((p.stem for p in files if p.suffix=='.xls'),key=lambda s:(s[:6],number(s),s))
panels = defaultdict(list)
g = -1
for j,name in enumerate(names):
    if not j or name[:6]!=names[j-1][:6] or number(name)-number(names[j-1])>3:
        g += 1
    if g%2:
        panels[g].append(name)
assert len(panels)==9
sos = butter(4,[2000,24000],fs=96000,btype='bandpass',output='sos')
results = {}
for group in panels.values():
    for name in group:
        data,fs = sf.read(folder/(name+'.WAV'),always_2d=True)
        assert fs==96000
        results[name] = measure(*worksheet(name),sosfiltfilt(sos,data[:,0]))

subsets = {'test':list(results)}
for group in panels.values():
    label = '+'.join(sorted(n.split('-')[1] for n in group))
    subsets['only_'+label] = group
    subsets['omit_'+label] = [n for n in results if n not in group]
subsets['omit_groups_March13'] = [n for v in panels.values()
                                  if {number(k) for k in v}.isdisjoint({205,221,225}) for n in v]
tables, common = [], []
for panel,subset in subsets.items():
    c = Counter()
    for n in subset:
        c.update(results[n][1])
    common.append(dict(panel=panel,files=len(subset),**c))
    for shift in shifts:
        x = Counter()
        for n in subset:
            x.update(results[n][0][shift])
        if shift==0:
            zero = x
            for field in ('rows','distinct','groups','small','incomplete','repeat','zero','size','weak',
                          'split','gap','gain','lost','gain_unique','lost_unique','score','unique'):
                assert x[field]==int(baseline[panel][field]),(panel,field)
        assert x['score']==zero['score']-x['rows_lost']+x['rows_new']==x['gap']+x['gain']-x['lost']
        assert sum(x['exact_'+v] for v in ('same','changed','stopped'))==zero['both_exact']
        assert x['retained_children']+x['lost_children']==zero['gain_unique']
        assert x['retained_children']+x['new_exact_children']==x['gain_unique']
        assert x['gain_unique']+x['false_children']==2*x['split']
        assert x['split']==x['cut_same']+x['cut_changed']+x['new_split']
        assert x['cut_same']+x['cut_changed']+x['cut_stopped']==zero['split']
        tables.append(dict(panel=panel,shift_ms=shift/96,**x))
for suffix,rows in [('shifts',tables),('stable',common)]:
    columns = list(dict.fromkeys(k for r in rows for k in r))
    with (here/f'id-bandcopy-wardshift-{suffix}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=columns,restval=0,lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
