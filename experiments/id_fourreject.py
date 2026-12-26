"""Two-level grouping and within-file priority."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import xlrd
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt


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


def rows_for_file(panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    by_second = defaultdict(list)
    seen = set()
    for i in range(int(panel=='S04'),sheet.nrows):
        times = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):]
                      if isinstance(v,(int,float)))
        if times in seen:
            continue
        seen.add(times)
        for t in times:
            by_second[t//fs].append((t%fs,i+1))
    return by_second


def lookup(path,digest):
    with checked(path,digest).open() as f:
        return {(r['file'],r['second']):r for r in csv.DictReader(f)}






def ranking(rows,raw):
    proposals = defaultdict(list)
    for r in rows:
        b = int(r['raw_slots'])
        if b<4:
            continue
        j = int(r['second'])
        data = raw[j]
        assert int(r['k'])==data['gap']
        h = np.log(np.array(data['heights'].split(),float))
        for mode,tail in [('leading',4),('extremes',b)]:
            indices = [0,1,tail-2,tail-1]
            a,b1,c,d = h[indices]
            gap = b1-c
            spread = (a-b1)+(c-d)
            scaled = gap/spread if spread>0 else (np.inf if gap>0 else 0.)
            chosen = np.array(data['picks'].split(),int)[indices]
            proposals[mode].append(dict(panel=r['panel'],file=r['file'],day=r['day'],
                                        mode=mode,second=j,slots=b,
                                        picks=' '.join(map(str,chosen)),gap=gap,scaled=scaled))
    for mode,cases in proposals.items():
        for key in ['gap','scaled']:
            ranked = sorted(cases,key=lambda t:(-t[key],t['second']))
            for i,t in enumerate(ranked):
                t[key+'_issue'] = int(i<(len(cases)+1)//2)
        yield from cases


def score(case,fs,marks):
    positions = list(map(int,case['picks'].split()))
    assert min(np.diff(sorted(positions)))>fs//100
    labels = []
    for p in positions:
        nearby = sorted((abs(p-t),label) for t,label in marks if abs(p-t)<=fs//500)
        labels.append(nearby[0][1] if nearby and (len(nearby)==1 or nearby[0][0]<nearby[1][0]) else None)
    rows = len({label for _,label in marks})
    if rows!=2:
        outcome = 'count'
    elif None in labels:
        outcome = 'unclean'
    elif sorted(Counter(labels).values())!=[2,2]:
        outcome = 'imbalance'
    elif labels[0]!=labels[1]:
        outcome = 'wrong'
    else:
        outcome = 'exact'
    return dict(**case,labels=' '.join(str(v) for v in labels),rows=rows,outcome=outcome)


def peaks(f,sos,j):
    fs = f.samplerate
    margin = fs//50
    start,end = j*fs-margin,(j+1)*fs+margin
    lo,hi = max(start,0),min(end,len(f))
    f.seek(lo)
    audio = f.read(hi-lo,always_2d=True)[:,0]
    x = np.pad(audio,(lo-start,end-hi),mode='reflect')
    z = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(z)[0]
    candidates = candidates[(candidates>=margin)&(candidates<fs+margin)]
    picks = []
    for p in candidates[np.argsort(-z[candidates],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[picks]
    assert len(h)==13 and min(h)>0
    gaps = np.log(h[:-1]/h[1:])
    return dict(picks=' '.join(map(str,np.array(picks)-margin)),
                heights=' '.join(map(str,h)),gap=int(gaps.argmax())+1,
                log_gap=float(gaps.max()))


def collect():
    groups = defaultdict(list)
    for r in lookup(table,'f1133b9a77113f6c3585f52cf85843851008f5b4621aaba29511818c865a4259').values():
        groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():

        fs = 96000 if panel=='Remote' else 60000
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        with sf.SoundFile(checked(root/rel,manifest[rel])) as f:
            assert fs==f.samplerate and f.subtype=='PCM_16'
            sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
            raw = [peaks(f,sos,j) for j in range(len(f)//fs)]
        assert len(raw)==len(rows)
        annotation = rows_for_file(panel,name,fs)
        for case in ranking(rows,raw):
            yield score(case,fs,annotation[case['second']])


def summarize(rows):
    for panel in ['Remote','S04']:
        for mode in ['leading','extremes']:
            data = [r for r in rows if r['panel']==panel and r['mode']==mode]
            subsets = [('all','',data)]
            for attr in ['file','day']:
                for key in sorted({r[attr] for r in data}):
                    subsets.append((attr,key,[r for r in data if r[attr]==key]))
                    if attr=='day':
                        subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
            for scope,key,sub in subsets:
                for rule in ['all','gap','scaled']:
                    issued = [r for r in sub if rule=='all' or r[rule+'_issue']]
                    outcomes = Counter(r['outcome'] for r in issued)
                    scores = {k:outcomes[k] for k in ['count','unclean','imbalance','wrong','exact']}
                    yield dict(panel=panel,scope=scope,key=key,mode=mode,rule=rule,n=len(sub),
                               issued=len(issued),refused=len(sub)-len(issued),
                               false=len(issued)-scores['exact'],
                               missed=sum(r['outcome']=='exact' for r in sub)-scores['exact'],**scores)


def save(kind,rows):
    with (here/f'id-fourreject-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(collect())
assert len(rows)==2*(419+444)
save('seconds',rows)
save('summary',list(summarize(rows)))
