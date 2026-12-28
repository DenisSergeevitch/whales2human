"""Single pooled mark omissions in complete S62R gap groups."""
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
    return np.array(pooled), np.split(np.arange(len(pooled)),cuts), truth


def partition(indices, peaks, y, method):
    if len(indices)<8:
        return 'small', set()
    seen, spectra = set(), []
    for p in peaks:
        if p is None or p<48 or p+144>len(y):
            return 'incomplete', set()
        if p in seen:
            return 'repeat', set()
        seen.add(p)
        if method=='rms':
            rms = np.sqrt(np.mean(y[p-48:p+144]**2))
            if not rms:
                return 'zero', set()
            spectra.append([np.log(rms)])
            continue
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
methods = ('gap','spectrum','rms')
days = {86:2,104:3,116:4,157:7,184:10,205:13,221:13,225:13}
summary = defaultdict(Counter)
pairs = defaultdict(Counter)
baseline = Counter()
for block in panels.values():
    label = '+'.join(sorted(n.split('-')[1] for n in block))
    for name in block:
        day = days.get(number(name))
        views = ['all','block_'+label,'March_%02d'%day if day else 'unknown']
        if not any(days.get(number(n))==13 for n in block):
            views.append('omit_March13_blocks')
        t,groups,truth = worksheet(name)
        data,fs = sf.read(folder/(name+'.WAV'),always_2d=True)
        assert fs==96000
        y = sosfiltfilt(sos,data[:,0])
        peaks = [peak(j,y) for j in np.rint(t*fs).astype(int)]

        def decide(ix):
            output = {m:set() for m in methods}
            if len(ix):
                for part in np.split(ix,np.flatnonzero(np.diff(t[ix])>.55)+1):
                    output['gap'].add(frozenset(part))
                    for m in methods[1:]:
                        _,cut = partition(part,[peaks[j] for j in part],y,m)
                        output[m].update(cut or {frozenset(part)})
            for parts in output.values():
                assert sorted(j for k in parts for j in k)==ix.tolist()
            return output

        included = set()
        for ix in groups:
            listed = {k for k in truth if k.issubset(ix)}
            included.update(listed)
            orig = decide(ix)
            changes = {j:decide(ix[ix!=j]) for j in ix}
            broken = {j for j in ix if len(changes[j]['gap'])>1}
            for m in methods:
                baseline[m] += sum(truth[k] for k in orig[m])
                hits = listed & orig[m]
                old = Counter(groups=1,marks=len(ix),listed=len(listed),exact=len(hits),
                              breakup=int(bool(broken)),empty=int(len(ix)==1))
                lost = Counter()
                for kind in ('intact','short'):
                    for k in hits:
                        applicable = [j for j in ix if (j in k)==(kind=='short')
                                      and (kind=='intact' or len(k)>=3)]
                        failures = [j for j in applicable if k-{j} not in changes[j][m]]
                        old[kind+'_eligible'] += bool(applicable)
                        old[kind+'_lost'] += bool(failures)
                        lost.update(failures)
                old['max_loss_'+str(max(lost.values(),default=0))] += 1
                for view in views:
                    summary[view,m].update(old)
            targets = {m:v for m,v in orig.items() if len(v)==2 and v<=listed}
            if len(targets)==2 and orig['spectrum']==orig['rms']:
                targets['shared'] = orig['rms']
            for source,children in targets.items():
                for m in methods:
                    outcome = {}
                    for j,outputs in changes.items():
                        sibling,affected = sorted(children,key=lambda k:j in k)
                        assert j in affected and j not in sibling and len(affected)>=3
                        outcome[j] = (sibling in outputs[m],affected-{j} in outputs[m])
                    n = len(ix)
                    failed = {j for j,v in outcome.items() if not all(v)}
                    c = Counter(groups=1,ever_break=int(bool(broken)),
                                fail_break=int(bool(failed & broken)),
                                fail_unbroken=int(bool(failed-broken)),
                                intact_lost=int(any(not a for a,b in outcome.values())),
                                short_lost=int(any(not b for a,b in outcome.values())),
                                both_lost_somewhere=int(any(not a and not b for a,b in outcome.values())),
                                eight=int(n==8),eight_fail=int(n==8 and bool(failed)),
                                larger_fail=int(n>8 and bool(failed)))
                    c['worst_'+str(min(map(sum,outcome.values())))] += 1
                    for i,key in enumerate(('intact','short','both')):
                        c['mean_'+key] += sum(v[i] if i<2 else all(v) for v in outcome.values())/n
                    for view in views:
                        pairs[view,source,m].update(c)
        for view in views:
            for m in methods:
                summary[view,m]['cross_boundary'] += len(set(truth)-included)
assert [baseline[m] for m in methods]==[444,614,691]
assert [pairs['all',m,m]['groups'] for m in methods[1:]]==[74,104]
assert summary['all','gap']['groups']==613
for suffix,fields,table in [('pairs',['panel','target','method'],pairs),
                            ('rows',['panel','method'],summary)]:
    columns = sorted(set().union(*table.values()))
    with (here/f'id-bandcopy-wardmiss-{suffix}.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(fields+columns)
        for key,row in sorted(table.items()):
            if suffix=='pairs':
                assert sum(row['worst_'+str(i)] for i in range(3))==row['groups']
                assert row['worst_0']==row['both_lost_somewhere']
                assert row['worst_2']+row['eight_fail']+row['larger_fail']==row['groups']
            else:
                assert sum(row['max_loss_'+str(i)] for i in range(3))==row['groups']
            writer.writerow([*key,*[round(row[k]/row['groups'],6) if k.startswith('mean_')
                                    else row[k] for k in columns]])
