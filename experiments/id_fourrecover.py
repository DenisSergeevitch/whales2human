"""Feasibility of two-plus-two grouping after file-level selection."""
from collections import Counter, defaultdict
import csv
from itertools import combinations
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





def feasible(options):
    # Assign two distinct peaks to each of two labels if possible.
    for a,b in combinations(set().union(*options),2):
        na = sum(a in v for v in options)
        nb = sum(b in v for v in options)
        union = sum(a in v or b in v for v in options)
        if min(na,nb)>=2 and union>=4:
            return True
    return False


def measure(r, fs, marks, raw):
    counts = Counter(label for t,label in marks)
    dual = len(counts)==2
    enough = dual and min(counts.values())>=2
    assert int(r['count'])==len(marks) and raw['gap']==int(r['k'])
    info = {k:r[k] for k in ('panel','file','day','second')}
    info.update(n=1, eligible=int(enough))
    positions = list(map(int,raw['picks'].split()))
    assert min(np.diff(sorted(positions)))>fs//100
    strict,possible,ties = [],[],[]
    for p in positions:
        nearby = [(abs(p-t),label) for t,label in marks if abs(p-t)<=fs//500]
        nearest = [label for d,label in nearby if d==min(nearby)[0]]
        strict.append(set(nearest) if len(nearest)==1 else set())
        possible.append({label for d,label in nearby})
        ties.append(len(nearest)>1)
    for mode in ('raw','gated'):
        b = int(r[mode+'_slots'])
        assert sum(map(bool,possible[:b]))==int(r[mode+'_hit'])
        trial = b>=4
        clean = all(strict[:4])
        first = feasible(strict[:4])
        oracle = feasible(strict[:b])
        loose = feasible(possible[:4])
        upper = feasible(possible[:b])
        assert (not first or loose) and (not oracle or upper)
        flags = dict(trial=True,empty=not counts,single=len(counts)==1,
                     dual=dual,many=len(counts)>2,enough=enough,
                     unmatched=not all(possible[:4]),tie=any(ties[:4]),
                     ambiguous=any(len(v)>1 for v in possible[:4]),
                     clean=clean,clean_dual=clean and dual,
                     imbalanced=clean and dual and not first,
                     strict=dual and first,relaxed=first,
                     optimistic=dual and loose,possible=loose,
                     oracle=dual and oracle,oracle_relaxed=oracle,
                     oracle_optimistic=dual and upper,oracle_possible=upper,
                     impossible=not loose,oracle_impossible=not upper,
                     rescued=dual and oracle and not first)
        info.update({mode+'_'+k:int(trial and v) for k,v in flags.items()})
        info[mode+'_lost'] = int(enough and not trial)
        info[mode+'_bad_peaks'] = sum(not v for v in possible[:4]) if trial else 0
    return info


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
        for r in rows:
            j = int(r['second'])
            yield measure(r,fs,annotation[j],raw[j])


def summarize(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,sub in subsets:

            summary = {k:sum(r[k] for r in sub) for k in list(rows[0])[4:]}
            yield dict(panel=panel,scope=scope,key=key,**summary)


def save(kind,rows):
    with (here/f'id-fourrecover-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(collect())
assert len(rows)==7414
save('seconds',rows)
save('summary',list(summarize(rows)))
