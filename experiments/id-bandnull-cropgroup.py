"""Restrict proposal grouping while keeping S04 detections and signal fixed."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import soundfile as sf
import xlrd

inputs,driver = map(Path,sys.argv[1:])
src = driver.read_bytes()
if sha256(src).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Expected strictagree df756b024')
m = {}
exec(compile(src.split(b'\nexpected = ')[0],str(driver),'exec'),m)


def screen(v):
    return 4<=len(v)<=7 and v[-1]-v[0]<=192000 and min(np.diff(v))>=5760 and max(np.diff(v))<=43200


def outputs(y,peaks):
    if not len(peaks):
        return set(),set()
    calls,_ = m['proposals'](y,peaks,None)
    raw = {tuple(peaks[ix]) for ix in calls['inclusive','level'] if len(ix)>=2}
    return raw,{v for v in raw if screen(v)}


def direct(sets,ref):
    return any(len(v)==len(ref) and max(abs(v-ref))<=192 for v in sets)


def cut(p,edge):
    return 0<edge<len(p) and p[edge]-p[edge-1]<=52800


def sides(left,right):
    return 'both' if left and right else 'left' if left else 'right' if right else 'neither'


def process(day,files):
    x,rate = sf.read(files['.flac'])
    assert rate==60000 and x.ndim==1
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,8,5))
    p = m['detect'](y,24,960)
    full = outputs(y,p)
    marks,rows = m['references'](files['.xls'],True)
    match = m['align'](p,marks)
    parents = np.r_[0,np.cumsum(np.diff(p)>52800)]
    sheet = xlrd.open_workbook(str(files['.xls'])).sheet_by_index(0)
    originals = [np.array(sorted(round(z*96000) for z in sheet.row_values(i)[4:]
                                 if isinstance(z,float))) for i in range(1,sheet.nrows)]
    originals = [v for v in originals if len(v)>=2]
    totals = Counter(files=1,rows=len(rows),proposals=len(full[0]),screened=len(full[1]))
    for ref,keys in zip(originals,rows,strict=True):
        target = None
        if keys<=match.keys():
            ix = sorted(match[k] for k in keys)
            assert parents[ix[0]]==parents[ix[-1]]
            target = tuple(p[ix])
        before = tuple(int(target in arm) for arm in full)
        totals['hits']+=before[0]
        totals['screen_hits']+=before[1]
        a,b = int(ref[0])-48000,int(ref[-1])+48000
        if a<0 or b*5>len(x)*8:
            totals['excluded']+=1
            totals['excluded_hits']+=before[0]
            totals['excluded_screen_hits']+=before[1]
            continue
        lo,hi = np.searchsorted(p,[a,b+1])
        cropped = outputs(y,p[lo:hi])
        boundary = sides(cut(p,lo),cut(p,hi))
        if boundary=='neither':
            for old,new in zip(full,cropped):
                assert new=={v for v in old if a<=v[0] and v[-1]<=b}
        affected = 'missing'
        if target is not None:
            assert a<=target[0]<=target[-1]<=b
            host = parents[ix[0]]
            affected = sides(lo>0 and parents[lo-1]==host,hi<len(p) and parents[hi]==host)
        for k,stage in enumerate(('before','screen')):
            original = before[k]
            now = int(target in cropped[k])
            if affected=='neither':
                assert now==original
            d0,d1 = int(direct(full[k],ref)),int(direct(cropped[k],ref))
            observations.append(dict(day=day,boundary=boundary,target=affected,stage=stage,
                                     n=1,complete=int(target is not None),full=original,crop=now,
                                     kept=original*now,gain=(1-original)*now,loss=original*(1-now),
                                     direct_full=d0,direct_crop=d1,direct_gain=(1-d0)*d1,direct_loss=d0*(1-d1),
                                     direct_changed=int((d0,d1)!=(original,now))))
    return totals


observations = []
inventory = Counter()
for day,files in m['inventory']('S04'):
    inventory.update(process(day,files))
print(inventory)
assert [inventory[k] for k in ('files','rows','proposals','hits','screened','screen_hits')]==[27,758,1224,137,167,88]
output = []
for day in ('all','May20','May23'):
    for stage in ('before','screen'):
        rows = [r for r in observations if r['stage']==stage and (day=='all' or r['day']==day)]
        if day=='all':
            assert len(rows)==758-inventory['excluded']
        for field in ('all','boundary','target'):
            for value in (['all'] if field=='all' else sorted({r[field] for r in rows})):
                cells = [r for r in rows if field=='all' or r[field]==value]
                counts = {k:sum(r[k] for r in cells) for k in list(rows[0])[4:]}
                assert counts['kept']+counts['gain']==counts['crop']
                assert counts['kept']+counts['loss']==counts['full']
                output.append(dict(day=day,stage=stage,split=field,side=value,**counts))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=output[0],lineterminator='\n')
    w.writeheader()
    w.writerows(output)
