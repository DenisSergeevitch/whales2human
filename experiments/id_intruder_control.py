"""Hold the original RMS partition constant while changing spectral membership."""
import csv
from pathlib import Path
import runpy

import numpy as np
import soundfile as sf


here = Path(__file__).resolve().parent
main = runpy.run_path(str(here/'id_intruder.py'))
decisions = main['read'](here/'id-intruder-decisions.csv',
                         'd6454c1e2ae771639e3f0e109b6847aae3229eeaa03a0c63e12ec67a180dafc3')
primary = {(r['panel'],r['stem'],int(r['start'])):r for r in decisions
           if r['rank']=='1' and r['position']=='4'}
data = []
for remote in (True,False):
    training,files,windows,_ = main['verify'](remote)
    threshold = main['params'][training][0]
    panel = 'Remote' if remote else 'S04'
    previous = None
    unsupported = 0
    for meta,t,cuts,raw in windows:
        if meta['tracks']!=1:
            continue
        name = meta['stem']
        key = (panel,name,meta['start'])
        if key not in primary:
            unsupported += 1
            continue
        r = primary[key]
        if name!=previous:
            previous = name
            file = files[name]
            x,fs = sf.read(file.get('.wav',file.get('.flac')),always_2d=True,dtype='int16')
        peak = int(r['peak'])
        changed = cuts.copy()
        changed[3] = x[peak-fs//500:peak+fs//125,0]
        _,_,original_level = main['acoustic'](cuts.astype(float))
        features,groups,_ = main['acoustic'](changed.astype(float))
        assert len(groups)==1
        g = groups[0]
        isolated = int((g==g[3]).sum()==1)
        assert isolated==int(r['isolate'])
        fixed = int(len(original_level)==1 and np.array_equal(g,original_level[0]))
        result = dict(panel=panel,stem=name,start=meta['start'],delta_db=float(r['delta_db']),
                      isolate=isolated,agree=int(features[3]),fixed_agree=fixed)
        for label,flag in [('original',features[3]),('fixed',fixed),('zero',0)]:
            p = main['predictors'][training](np.r_[features[:3],flag])
            if label=='original':
                assert abs(float(r['prob'])-p)<1e-12
            result[label] = int(p>=threshold)*isolated
        data.append(result)
    rows = [r for r in data if r['panel']==panel]
    print(panel,len(rows),'unsupported',unsupported,'signed db quartiles',
          np.round(np.quantile([r['delta_db'] for r in rows],[.25,.5,.75]),4))
    print('isolated original fixed zero',*[sum(r[k] for r in rows)
                                          for k in ('isolate','original','fixed','zero')])
assert len(data)==len(primary)
with (here/'id-intruder-control.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
