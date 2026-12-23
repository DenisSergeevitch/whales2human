"""Trace search misses and link unmatched picks to full worksheets."""
import csv
from collections import defaultdict
from hashlib import file_digest
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, find_peaks, sosfiltfilt

here = Path(__file__).resolve().parent
root, table = map(Path, sys.argv[1:])
manifest = {}
for key in ['inputs', 'paired-opening', 'may-audio']:
    for line in (here / (key+'.sha256')).read_text().splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path, expected):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(path)
    return path


def windows():
    groups = defaultdict(list)
    with checked(table, 'b63ee674571997588fbf9d2d5f68fcc74bbe60e3ddc31ae477d6974f2d2b4e24').open() as f:
        references = {}
        for r in csv.DictReader(f):
            key = r['panel'],r['file'],r['start']
            if r['stage']=='reference':
                references[key] = list(map(int,r['positions'].split()))
            elif r['stage']=='search':
                groups[key[:2]].append((references[key],r))
    for (panel,name),rows in groups.items():
        remote = panel=='Remote'
        def source(ext):
            rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
            return checked(root/rel,manifest[rel])

        x,fs = sf.read(source('wav' if remote else 'flac'),always_2d=True)
        sheet = xlrd.open_workbook(str(source('xls'))).sheet_by_index(0)
        labels = {}
        for i in range(0 if remote else 1,sheet.nrows):
            times = tuple(round(v*fs) for v in sheet.row_values(i)[0 if remote else 4:]
                          if isinstance(v,(int,float)))
            labels.setdefault(times,i+1)
        marks = [(t,row,j+1) for times,row in labels.items() for j,t in enumerate(times)]
        for t,r in rows:
            yield x[:,0],fs//1000,marks,t,r


def trace(audio,ms,marks,t,r):
    grid = 50*ms
    start = t[0]//grid*grid-25*ms
    end = -(-t[-1]//grid)*grid+25*ms
    lo = start-20*ms
    hi = end+20*ms
    sos = butter(4,[3000,20000],fs=1000*ms,btype='bandpass',output='sos')
    z = abs(sosfiltfilt(sos,audio[lo:hi+1]))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=20*ms)&(peaks<len(z)-20*ms)]
    ranked = peaks[np.argsort(-z[peaks],kind='stable')]+lo
    # Earliest admitted suppressor of every later peak.
    blocker = np.zeros(len(z),int)
    picks = []
    for p in ranked:
        if not blocker[p-lo]:
            picks.append(int(p))
            a = blocker[p-lo-10*ms:p-lo+10*ms+1]
            a[a==0] = len(picks)
    assert sorted(picks[:7])==list(map(int,r['positions'].split()))
    target_rows = {i for q,i,j in marks if q in t}
    assert len(target_rows)==int(r['tracks'])
    assert all(sum(abs(q-v)<=10*ms for q,i,j in marks)==1 for v in t)
    other = [(q,i,j) for q,i,j in marks if start-2*ms<=q<=end+2*ms and q not in t]
    key = {k:r[k] for k in ('panel','file','day','start')}
    misses,extras = [],[]
    for v in t:
        if any(abs(q-v)<=2*ms for q in picks[:7]):
            continue
        candidates = ranked[abs(ranked-v)<=2*ms]
        hit = [j for j,q in enumerate(picks,1) if abs(q-v)<=2*ms]
        assert len(hit)<=1
        why = 'rank' if hit else ('suppressed' if len(candidates) else 'absent')
        first,location = '',''
        if why=='suppressed':
            ids = blocker[candidates-lo]
            assert min(ids)>0
            blocks = np.array(picks)[ids-1]
            assert all(abs(blocks-candidates)<=10*ms)
            assert all(z[blocks-lo]>=z[candidates-lo])
            first,location = int(ids[0]),int(blocks[0])
        misses.append(dict(**key,target=v,reason=why,candidates=len(candidates),
                           late_rank=hit[0] if hit else '',blocker_rank=first,blocker_sample=location,
                           initial_blocker=int(first!='' and first<=7)))
    for q in picks[:7]:
        if any(abs(q-v)<=2*ms for v in t):
            continue
        links = [(v,i,j) for v,i,j in other if abs(v-q)<=2*ms]
        if len(links)==1:
            kind = 'same' if links[0][1] in target_rows else 'other'
        else:
            kind = 'multiple' if links else 'unlinked'
        extras.append(dict(**key,pick=q,kind=kind,links=len(links),
                           sample_row_mark=' '.join(f'{v}:{i}:{j}' for v,i,j in links)))
    assert len(misses)==len(extras)==7-int(r['marks2'])
    loss = Counter(a['reason'] for a in misses)
    link = Counter(a['kind'] for a in extras)
    counts = dict(n=1,incomplete=int(bool(misses)),extra_count=len(other),
                  inside_count=sum(start<=v<=end for v,i,j in other))
    for k in ['calls','correct','errors','original','retained','missing']:
        counts[k] = int(r[k])
    counts.update(rank=loss['rank'],suppressed=loss['suppressed'],absent=loss['absent'],
                  early=sum(a['initial_blocker'] for a in misses),
                  rank_only=int(set(loss)=={'rank'}),supp_only=int(set(loss)=={'suppressed'}),
                  mixed=int(set(loss)=={'rank','suppressed'}),no_peak=int(bool(loss['absent'])),
                  same=link['same'],other=link['other'],multiple=link['multiple'],unlinked=link['unlinked'],
                  any_unique=int(bool(link['same']+link['other'])),
                  ambiguous_only=int(bool(link['multiple']) and not (link['same']+link['other'])),
                  no_links=int(set(link)=={'unlinked'}))
    assert counts['incomplete']==sum(counts[k] for k in ('rank_only','supp_only','mixed','no_peak'))
    assert counts['incomplete']==sum(counts[k] for k in ('any_unique','ambiguous_only','no_links'))
    return dict(**key,**counts),misses,extras


def summarize(rows):
    fields = list(rows[0])[4:]
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,subset in subsets:
            for field in ('all','extra_count','inside_count'):
                for label in (['all'] if field=='all' else ['clean','extra']):
                    eligible = [r for r in subset if field=='all' or bool(r[field])==(label=='extra')]
                    for target,group in [('all',eligible),('lost',[r for r in eligible if r['missing']]),
                                         ('incomplete_calls',[r for r in eligible if r['incomplete'] and r['calls']])]:
                        totals = {k:sum(r[k] for r in group) for k in fields}
                        yield dict(panel=panel,scope=scope,key=key,field=field,label=label,target=target,**totals)


def save(kind,rows):
    with (here/f'id-markcompetition-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows,misses,extras = [],[],[]
for args in windows():
    row,m,e = trace(*args)
    rows.append(row)
    misses.extend(m)
    extras.extend(e)
assert len(rows)==537
save('windows',rows)
save('misses',misses)
save('extras',extras)
save('summary',list(summarize(rows)))
