"""Use the published Remote whole-row evaluator with a fixed detector grid."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np

folder = Path(sys.argv[1]).resolve()
parent = '9781fad3d362390e6bda7c7fa15b61ca9ad76ff3:experiments/id-bandnull-warddetect.py'
source = Path(sys.argv[2]).read_bytes() if len(sys.argv)>2 else subprocess.check_output(['git','show',parent])
if sha256(source).hexdigest()!='6856cf2549ee6409a3838a3d7526d76ea42eaf48c91d4c07d4bd3763fa948231':
    raise ValueError('Unexpected #3292 evaluator')
with TemporaryDirectory() as tmp:
    path = Path(tmp)/'warddetect.py'
    path.write_bytes(source)
    with patch.object(sys,'argv',[str(path),str(folder)]):
        old = runpy.run_path(str(path))
    assert sha256(path.with_suffix('.csv').read_bytes()).hexdigest()=='44d3a2a152bd069dad10ff82bae94a4996ec39d61ec6db1626f002dc970eb7a6'
print('Published CSV reproduced',flush=True)
groups,number = old['groups'],old['number']
results = {(8,6):old['results'],(24,10):{},(24,6):{},(8,10):{}}


def detect(ordered,scale_ratio,factor,ms,length):
    radius = ms*96
    blocked = np.zeros(length,dtype=bool)
    retained = []
    for p in ordered[scale_ratio>=factor]:
        if not blocked[p]:
            retained.append(p)
            blocked[max(0,p-radius):p+radius+1] = True
    t = np.sort(np.asarray(retained,dtype=int))
    assert np.all(np.diff(t)>radius)
    return t


for n in groups:
    x,fs = old['sf'].read(folder/(n+'.WAV'),always_2d=True)
    y = old['sosfiltfilt'](old['sos'],np.ascontiguousarray(x[:,0]))
    del x
    scales = []
    for start in range(0,len(y),9600):
        v = y[start:start+9600]
        scales.append(max(1e-12,np.median(abs(v-np.median(v)))/.67448975))
    a = abs(y)
    peaks = np.flatnonzero((a[1:-1]>a[:-2]) & (a[1:-1]>=a[2:]))+1
    peaks = peaks[a[peaks]>=8*np.asarray(scales)[peaks//9600]]
    peaks = peaks[np.argsort(-a[peaks],kind='stable')]
    # Multiply thresholds in the parent's original arithmetic.
    factor_id = np.where(a[peaks]>=24*np.asarray(scales)[peaks//9600],24,8)
    del a
    for (factor,ms),per_file in results.items():
        t = detect(peaks,factor_id,factor,ms,len(y))
        if (factor,ms)==(8,6):
            assert np.array_equal(old['detect'](y),t)
            continue
        proposals = old['proposals'](y,t)
        per_file[n] = old['evaluate'](t,proposals,folder/(n+'.xls'))
    del y
    print(n,flush=True)


def panels():
    yield 'all',list(groups)
    for g in sorted(set(groups.values())):
        sub = [n for n in groups if groups[n]==g]
        tag = '+'.join(n.split('-')[1] for n in sub)
        yield 'only_'+tag,sub
        yield 'omit_'+tag,[n for n in groups if n not in sub]
    for label,removed in [('March13',{205,221,225}),('shared',{116,184}),
                          ('shared_inferred',{116,184,205,221,225}),
                          ('shared_possible',{116,184,205,221,225,86,104})]:
        banned = {groups[n] for n in groups if number(n) in removed}
        yield 'omit_groups_'+label,[n for n in groups if groups[n] not in banned]
    yield 'omit_files_three_days',[n for n in groups if number(n) not in (116,181,184,205,221,222,223,224,225)]


def combine(per_file,names,method):
    data = Counter()
    for n in names:
        data.update(per_file[n][method])
    data['max_size'] = max(per_file[n][method]['max_size'] for n in names)
    assert data['rows']==sum(data[k] for k in ('exact','extra','fragmented','missed'))
    return data


output = []
for (factor,ms),per_file in results.items():
    for label,subset in panels():
        for method in ('gap','spectrum','level'):
            c = combine(per_file,subset,method)
            if (factor,ms)==(8,6):
                assert dict(panel=label,method=method,**c)==old['out'][len(output)]
            equal = [combine(per_file,[n for n in subset if groups[n]==g],method)
                     for g in sorted({groups[n] for n in subset})]
            row = dict(noise=factor,ms=ms,panel=label,method=method,**c,numbered=len(equal))
            for metric,num,den in [('marks_found','matched','marks'),('fully_found','complete','rows'),
                                   ('recall','exact','rows'),('precision','hits','multi')]:
                vals = [g[num]/g[den] for g in equal if g[den]]
                row[metric] = c[num]/c[den] if c[den] else ''
                row['mean_'+metric] = mean(vals) if vals else ''
                row[metric+'_groups'] = len(vals)
            output.append(row)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=output[0],lineterminator='\n')
    w.writeheader()
    w.writerows(output)
