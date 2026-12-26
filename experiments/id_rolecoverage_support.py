"""Audit support by Focal without opening saved peak choices."""
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import sys
import numpy as np
import soundfile as sf


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


SHEET = 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
SHEET_HASH = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
SUPPORT_HASH = 'b58060914f43d4fba4f04777fdde086d34575e71aada884c1e144e49c8043db6'
DECISIONS_HASH = '1c375bf3ce9d492f7e9a1ec9b11d13033c71fff367db6aac6145b3b2dade3c1d'


def annotations(root):
    """Return local (sample, source line, flag) per second and clip origins."""
    sheet = Path(root)/SHEET
    if sha256(sheet.read_bytes()).hexdigest()!=SHEET_HASH:
        raise ValueError(sheet)
    marks = defaultdict(list)
    records = defaultdict(list)
    for i,r in enumerate(read(sheet),2):
        if r['Tag']!='sw061b':
            continue
        if i<=219:
            records[r['REC']].append((int(float(r['Whale'] or 0)),i,float(r['TsTo'])))
        role = int(float(r['Focal']))
        assert role in (0,1) and role==int(r['Whale']=='1')
        t = float(r['TsTo'])
        for j in range(min(41,int(float(r['nClicks'])))):
            if j:
                delta = float(r['ICI'+str(j)] or 0)
                if delta<=0:
                    break
                t += delta
            s,p = divmod(round(t*120000),120000)
            marks[s].append((p,i,role))
    starts = [t for batch in records.values() for _,_,t in sorted(batch)]
    clips = (j for j in range(1204,1423) if j!=1390)
    origins = {j:round((t-.5)*120000) for j,t in zip(clips,starts,strict=True)}
    for seq in marks.values():
        seq.sort()
    return marks,origins


def cells(root,support):
    if sha256(support.read_bytes()).hexdigest()!=SUPPORT_HASH:
        raise ValueError(support)
    marks,origins = annotations(root)
    for row in read(support):
        if row['eligible']!='1':
            continue
        sec = int(row['second'])
        seq = marks[sec]
        assert len(seq)==int(row['entries'])
        start = sec*120000-origins[int(row['clip'])]
        if len(set(r for p,i,r in seq))!=2:
            continue
        wav,rate = sf.read(root/'S07'/(row['clip']+'.wav'),always_2d=True)
        assert rate==120000 and 2400<=start and start+122400<=len(wav)
        levels = []
        for p,i,r in seq:
            a = p+start
            x = wav[a-240:a+960]
            assert x.shape==(1200,2)
            levels.append(np.std(x,axis=0))
        yield row,seq,np.array(levels)


if __name__=='__main__':
    data = list(cells(*map(Path,sys.argv[1:])))
    print('mixed',len(data),'clusters',Counter(r['cluster'] for r,s,l in data))
    print('counts 1,0',Counter(tuple(sum(k==role for p,i,k in s) for role in [1,0]) for r,s,l in data))
    print('rows',Counter(len(set(i for p,i,k in s)) for r,s,l in data))
    print('cells with close times',[(cut,sum(any(np.diff([p for p,i,k in s])<=cut) for r,s,l in data))
                                     for cut in (0,480,1200)])
    for c in (0,1):
        diff = []
        for r,s,l in data:
            a,b = [l[[k==role for p,i,k in s],c] for role in [1,0]]
            diff.append((np.median(a)>np.median(b),min(a)>max(b),
                         min(abs(20*np.log10(x/y)) for x in a for y in b)<=3))
        print('channel, Focal 1 louder median, complete separation, within 3 dB',c+1,np.sum(diff,axis=0))
