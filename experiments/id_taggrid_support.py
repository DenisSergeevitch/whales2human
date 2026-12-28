"""Audit coverage of complete sw061b integer seconds."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

here = Path(__file__).parent.resolve()
fs = 120000


def load(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def write(key,rows):
    if any({'targets','start'} & row.keys() for row in rows):
        raise ValueError('Keep annotation offsets and crop starts local')
    with (here/f'id-taggrid-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def manifest(key):
    for line in (here/(key+'.sha256')).read_text().splitlines():
        if line.strip():
            yield line.split(maxsplit=1)


def verify(root):
    train = {h for k in ('paired-opening','may-audio') for h,p in manifest(k)
             if p.lower().endswith(('.flac','.wav'))}
    stereo = set()
    entries = set(map(tuple, manifest('stereo-caller-label')))
    if ('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'S19A/dswp-2014-2016-retagged-maor-2025.csv') not in entries:
        raise ValueError('Unexpected S19A manifest')
    for digest,name in entries:
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
        if name.endswith('.wav'):
            stereo.add(digest)
    assert len(stereo)==219 and len(train)==60 and not stereo.intersection(train)


def reconstruct(root):
    verify(root)
    rows = []
    records = {}
    for i,r in enumerate(load(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv'),2):
        if r['Tag']!='sw061b':
            continue
        times = [float(r['TsTo'])]
        for j in range(1,41):
            delta = float(r[f'ICI{j}'] or 0)
            if delta<=0 or len(times)>=int(float(r['nClicks'])):
                break
            times.append(times[-1]+delta)
        rec = records.setdefault(r['REC'],len(records))
        rows.append(dict(start=times[0],times=times,duration=float(r['Duration']),line=i,
                         n=int(float(r['nClicks'])),order=(rec,int(float(r['Whale'] or 0)),i)))
    reach,cluster = -np.inf,-1
    for r in sorted(rows,key=lambda a:(a['start'],a['line'])):
        if r['start']>reach+30:
            cluster += 1
        r['cluster'] = cluster
        reach = max(reach,r['times'][-1])
    clips = (j for j in range(1204,1423) if j!=1390)
    joined = zip(clips,sorted([r for r in rows if r['line']<=219],key=lambda a:a['order']),strict=True)
    crops = defaultdict(list)
    origins = {}
    for j,r in joined:
        f = sf.info(root/'S07'/f'{j}.wav')
        assert f.samplerate==fs and f.channels==2
        origin = round((r['start']-.5)*fs)
        origins[j] = origin
        for sec in range(origin//fs,(origin+f.frames)//fs):
            if sec*fs-origin>=2400 and (sec+1)*fs-origin+2400<=f.frames:
                crops[sec].append(j)
    unique = {}
    for r in rows:
        t = tuple(round(v*fs) for v in r['times'])
        unique.setdefault(t,r)
    marks = defaultdict(list)
    for t,r in unique.items():
        for v in t:
            marks[v//fs].append((v%fs,r['cluster'],int(len(t)!=r['n'])))
    return rows, crops, origins, marks, len(unique)


def selections(root,prior):
    rows,crops,origins,marks,n_unique = reconstruct(root)
    if prior is None:
        prior = here/'id-eighthtag-support.csv'
    if sha256(prior.read_bytes()).hexdigest()!='2429e3c4013244e3c685ff952ea5b62f133138764c2ac8ac89c67ae71bbf5afd':
        raise ValueError(prior)
    intervals = []
    for r in load(prior):
        if any(int(r[k]) for k in ('clipped','constant','repeated')):
            continue
        t = [int(v)+origins[int(r['clip'])] for v in r['frames'].split()]
        intervals.append((min(t),max(t)))
    assert len(intervals)==71
    print('rows marks duplicate_rows truncated_rows',len(rows),sum(len(r['times']) for r in rows),
          len(rows)-n_unique,sum(len(r['times'])!=r['n'] for r in rows))
    for sec,clips in sorted(crops.items()):
        j = min(clips)
        ts = sorted(marks[sec])
        clusters = {item[1] for item in ts}
        assert len(clusters)<=1
        overlap = any(a<(sec+1)*fs and b>=sec*fs for a,b in intervals)
        partial = any(len(r['times'])!=r['n'] and round(r['start']*fs)<(sec+1)*fs and
                      round((r['start']+r['duration'])*fs)>=sec*fs for r in rows)
        yield dict(overlap=int(overlap),partial=int(partial),second=sec,clip=j,copies=len(clips),
                   cluster=next(iter(clusters),''),entries=len(ts),eligible=int(1<=len(ts)<=12),
                   truncated=sum(k for t,c,k in ts))


if __name__=='__main__':
    data = list(selections(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None))
    write('support',data)
    from collections import Counter
    print('copies',Counter(r['copies'] for r in data))
    print('counts',Counter(r['entries'] for r in data))
    print('total, eligible',len(data),sum(r['eligible'] for r in data))
    print('clusters',Counter(r['cluster'] for r in data if r['eligible']))
    print('truncated marks in eligible',sum(r['truncated'] for r in data if r['eligible']))
    print('eligible overlaps, partial rows, clips',sum(r['overlap'] for r in data if r['eligible']),
          sum(r['partial'] for r in data if r['eligible']),len({r['clip'] for r in data if r['eligible']}))
