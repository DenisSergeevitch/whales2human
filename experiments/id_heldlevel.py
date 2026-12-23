"""Reorder fixed row recoveries by level measured on disjoint worksheet marks."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


here = Path(__file__).resolve().parent
root,table = map(Path,sys.argv[1:])
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def worksheet(panel,name,ms):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    by_times = {}
    for i in range(int(panel=='S04'),sheet.nrows):
        times = tuple(round(v*(1000*ms)) for v in sheet.row_values(i)[4*int(panel=='S04'):]
                      if isinstance(v,(int,float)))
        by_times.setdefault(times,i+1)
    all_marks = sorted(q for times in by_times for q in times)
    isolated = {q for i,q in enumerate(all_marks)
                if (not i or q-all_marks[i-1]>10*ms)
                and (i+1==len(all_marks) or all_marks[i+1]-q>10*ms)}
    return {i:times for times,i in by_times.items()},isolated


def measure(r,f,rows,isolated):
    fs = f.samplerate
    ms = fs//1000
    j = int(r['second'])
    lo,hi = j*fs-20*ms,(j+1)*fs+20*ms
    ids = sorted([int(r['low_row']),int(r['high_row'])])
    info = dict(panel=r['panel'],file=r['file'],day=r['day'],second=j,pair=' '.join(map(str,ids)),
                tie_in=int(r['tie']),clip=int(r['clip']) or int(r['cut_clip']),clip_out=0)
    levels = {}
    for name in ['low','high']:
        times = rows[int(r[name+'_row'])]
        assert sum(t//fs==j for t in times)==int(r[name+'_n'])
        outside = [t for t in times if t>=2*ms and t+8*ms<=len(f)
                   and (t+8*ms<=lo or t-2*ms>=hi)]
        kept = [t for t in outside if t in isolated]
        info[name+'_available'] = len(outside)
        info[name+'_kept'] = len(kept)
        info[name+'_samples'] = ' '.join(map(str,kept))
        rms = []
        for t in kept:
            f.seek(t-2*ms)
            x = f.read(10*ms,always_2d=True)[:,0]
            assert len(x)==10*ms
            info['clip_out'] |= int(abs(x).max()>=.999)
            rms.append(x.std())
        levels[name] = np.median(rms) if rms else ''
        info[name+'_external'] = levels[name]
    info['minimum'] = min(info['low_kept'],info['high_kept'])
    info['tie_out'] = int(info['minimum']>0 and levels['low']==levels['high'])
    ok = info['minimum'] and not (info['tie_out'] or info['tie_in'])
    info['reverse'] = int(levels['low']>levels['high']) if ok else ''
    for key in ('auto','known'):
        diff = float(r[key+'_diff'])
        info[key+'_in'] = diff
        info[key+'_out'] = diff*(1-2*info['reverse']) if ok else ''
    return info


def collect():
    groups = defaultdict(list)
    with checked(table,'7c98d030ce48b33a3d196c2066d57ebac6ffb79e7ad11eb4d16e9ee6d0442045').open() as f:
        for r in csv.DictReader(f):
            groups[r['panel'],r['file']].append(r)
    for (panel,name),group in groups.items():
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        with sf.SoundFile(root/rel) as f:
            assert f.samplerate==(96000 if panel=='Remote' else 60000) and f.subtype=='PCM_16'
            rows,isolated = worksheet(panel,name,f.samplerate//1000)
            for r in group:
                yield measure(r,f,rows,isolated)


def summary(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        for threshold in [2,1]:
            eligible = [r for r in data if r['minimum']>=threshold]
            valid = [r for r in eligible if r['reverse']!='']
            print(panel,threshold,len(data),len(eligible),sum(r['tie_in'] for r in eligible),
                  sum(r['tie_out'] for r in eligible),len(valid))
            groups = [('all','',valid),('unclipped','',[r for r in valid if not (r['clip'] or r['clip_out'])])]
            for attr in ['file','day']:
                for value in sorted({r[attr] for r in valid}):
                    groups.append((attr,value,[r for r in valid if r[attr]==value]))
                    if attr=='day':
                        groups.append(('drop_day',value,[r for r in valid if r[attr]!=value]))
            for scope,value,sub in groups:
                if not sub:
                    continue
                pairs = [(r['file'],r['pair']) for r in sub]
                freq = Counter(pairs)
                weights = [1/freq[p] for p in pairs]
                result = dict(panel=panel,minimum=threshold,scope=scope,key=value,n=len(sub),
                              pairs=len(freq),files=len({r['file'] for r in sub}),days=len({r['day'] for r in sub}),
                              reversed=sum(r['reverse'] for r in sub))
                for key in ['auto_in','auto_out','known_in','known_out']:
                    values = [r[key] for r in sub]
                    result[key] = np.mean(values)
                    result[key+'_pair'] = np.average(values,weights=weights)
                yield result


rows = list(collect())
assert len(rows)==577
for name,data in [('seconds',rows),('summary',list(summary(rows)))]:
    with (here/f'id-heldlevel-{name}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
