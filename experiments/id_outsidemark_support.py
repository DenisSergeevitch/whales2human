"""Timing and sample availability only. No signal scoring."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import soundfile as sf
import xlrd


here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
folder = Path(sys.argv[2]) if len(sys.argv)>2 else here
paths = runpy.run_path(str(here/'id_bootstrap.py'))['paths']


def read(file,digest):
    if sha256(file.read_bytes()).hexdigest()!=digest:
        raise ValueError(f'Unexpected SHA-256 for {file}')
    with file.open() as f:
        return list(csv.DictReader(f))


natural = read(folder/'id-intruder-original.csv','b512dfcafd46a7bccb99202e71403db4a90e7f42e27ec6a326733ddf6618ea4e')
changes = read(folder/'id-intruder-decisions.csv','d6454c1e2ae771639e3f0e109b6847aae3229eeaa03a0c63e12ec67a180dafc3')
selected = defaultdict(list)
for r in natural:
    if r['tracks']=='2' and r['minor']=='1':
        selected[r['panel'],r['stem']].append((r,'natural'))
for r in changes:
    if r['rank']=='1' and r['position']=='4':
        selected[r['panel'],r['stem']].append((r,'replacement'))


def audit(panel):
    remote = panel=='Remote'
    data = []
    for name,file in sorted(paths(root,remote).items()):
        audio = sf.info(file['.wav' if remote else '.flac'])
        fs = audio.samplerate
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {}
        for j in range(0 if remote else 1,sheet.nrows):
            t = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                      if isinstance(v,(int,float)))
            if t:
                rows.setdefault(t,j+1)
        raw = sorted((t,j) for row,j in rows.items() for t in row)
        marks = [(v,j) for k,(v,j) in enumerate(raw)
                 if (k==0 or v-raw[k-1][0]>fs//100)
                 and (k==len(raw)-1 or raw[k+1][0]-v>fs//100)]
        for r,kind in selected[panel,name]:
            start = int(r['start'])
            t,ids = zip(*marks[start:start+7])
            singleton = None
            if kind=='natural':
                singleton = next(j for j,n in Counter(ids).items() if n==1)
                position = ids.index(singleton)
                issued = int(r['issue']=='1' and r['credit']=='1')
                if issued:
                    assert int(r['singleton'])==position+1
            else:
                assert len(set(t))==7 and len(set(ids))==1
                stamp = int(r['peak'])
                assert t[0]<stamp<t[-1] and all(abs(stamp-v)>fs//100 for v,_ in raw)
                issued = int(r['issue']=='1' and r['isolate']=='1')
            lo,hi = t[0]-round(.62*fs),t[-1]+round(.62*fs)
            before = [j for v,j in marks if fs//100<t[0]-v<=round(.6*fs)]
            after = [j for v,j in marks if fs//100<v-t[-1]<=round(.6*fs)]
            data.append(dict(panel=panel,stem=name,block=r['block'],start=start,kind=kind,
                             issued=issued,lo=lo,hi=hi,
                             full=int(lo>=0 and hi<audio.frames),any_before=len(before),
                             any_after=len(after),same_before=before.count(singleton),
                             same_after=after.count(singleton)))
    return data


def summary(label,rows):
    full = [r for r in rows if r['full']]
    support = [r for r in full if r['same_before']+r['same_after']]
    end = {}
    groups = 0
    for r in sorted(full,key=lambda r:r['lo']):
        if r['lo']>end.get(r['stem'],-1):
            groups += 1
        end[r['stem']] = max(end.get(r['stem'],-1),r['hi'])
    print(label,len(rows),len(full),len(set(r['stem'] for r in full)),groups,
          sum(r['any_before']+r['any_after']>0 for r in full),
          sum(r['same_before']>0 for r in full),sum(r['same_after']>0 for r in full),len(support),
          len(set(r['stem'] for r in support)),len(set(r['block'] for r in support)))


data = []
print('subset n full files disjoint any before after same supported_files supported_blocks')
for panel in ('Remote','S04'):
    rows = audit(panel)
    data.extend(rows)
    for kind in ('natural','replacement'):
        sub = [r for r in rows if r['kind']==kind]
        summary(panel+' '+kind,sub)
        issued = [r for r in sub if r['issued']]
        summary(panel+' '+kind+' issued',issued)
        for key in ('stem','block'):
            for v in sorted({r[key] for r in issued}):
                summary(key+' '+v,[r for r in issued if r[key]==v])
    summary(panel+' combined issued',[r for r in rows if r['issued']])
with (here/'id-outsidemark-support.csv').open('w') as f:
    fields = ('panel','stem','block','start','kind','issued','full',
              'any_before','any_after','same_before','same_after')
    out = csv.DictWriter(f,fieldnames=fields,lineterminator='\n')
    out.writeheader()
    out.writerows({k:r[k] for k in fields} for r in data)
