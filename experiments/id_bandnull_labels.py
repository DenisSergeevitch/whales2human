"""Audit alternate click clocks and identical stereo windows, without relabelling."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
m = runpy.run_path(str(here/'stereo_caller_label.py'))
m['verify'](root)
fs = m['FS']
rows = m['load_rows'](root/m['S19A_NAME'])
clips = dict(m['join_clips'](rows))
isolated = {}
m['measure'](rows, root/'S07', Counter(), isolated)
sos = butter(4, [2000,45000], fs=fs, btype='bandpass', output='sos')
dialogues = root/'S01/sperm-whale-dialogues.csv'
assert sha256(dialogues.read_bytes()).hexdigest() == '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
alt = []
with dialogues.open(encoding='utf-8-sig', newline='') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        if not r['REC'].startswith('sw061b'):
            continue
        n = int(r['nClicks'])
        t = [float(r['TsTo'])]
        for k in range(1, n):
            gap = m['num'](r.get(f'ICI{k}'))
            if gap <= 0:
                break
            t.append(t[-1]+gap)
        alt.append(dict(line=line, rec=r['REC'], whale=r['Whale'], start=t[0],
                        t=np.array(t), complete=len(t)==n))

eps = .0001 + 1e-10


def link(c, strict):
    def match(a,b):
        return (not strict or a['rec']==b['rec']) and abs(a['start']-b['start'])<=eps
    options = [a for a in alt if match(a,c)]
    if len(options)==1 and sum(match(options[0], b) for b in rows)==1:
        return options[0]


def clock(table):
    stamps = np.concatenate([b['t'] for b in table])
    lines = np.repeat([b['line'] for b in table], [len(b['t']) for b in table])
    order = np.argsort(stamps)
    return stamps[order], lines[order]


clocks = {id(table):clock(table) for table in (rows, alt)}


def nearby(table, c, t):
    stamps, lines = clocks[id(table)]
    lo, hi = np.searchsorted(stamps, [t-.003,t+.003])
    return np.any(lines[lo:hi] != (c['line'] if c else -1))


with (here/'id-bandnull-solos-clicks.csv').open() as f:
    panel = {(int(r['clip']), int(r['rank'])):int(r['pred_wrong'])>0
             for r in csv.DictReader(f) if int(r['supported'])}
selected = {i for i,k in panel}
assert len(panel)==566 and sum(panel.values())==5 and len(selected)==90
stereo = {int(p.stem) for p in (root/'S07').glob('*.wav')
          if sf.info(p).samplerate==fs and sf.info(p).channels==2}
assert stereo == set(clips)|{1390}
assert sha256((root/'S07/1390.wav').read_bytes()).hexdigest()=='948be8c7fe892f84ca9954d3c9f7bbc6064311cf23aeca39a0ae996c137efc43'
pcm, origins, records = {}, {}, {}
for i in sorted(stereo):
    raw, rate = sf.read(root/f'S07/{i}.wav', dtype='int16')
    pcm[i] = raw.astype('<i2').tobytes()
    if i not in clips:
        continue
    c = clips[i]
    a, strict = link(c,False), link(c,True)
    y = sosfiltfilt(sos, raw/32768., axis=0)
    floor = np.median(abs(y), axis=0)
    ds = []
    for k,t in enumerate(c['t'],1):
        j = round((t-c['start']+.5)*fs)
        if j-240<1200 or j+241>len(y)-1200 or nearby(rows,c,t):
            continue
        p = j-240+int(np.argmax(abs(y[j-240:j+241]).sum(axis=1)))
        if np.max(abs(raw[p-60:p+61]/32768.))>=.999 or not (abs(y[p-3:p+4]).max(axis=0)>10*floor).all():
            continue
        d,ncc,edge = m['delay_m1'](y[p-60:p+60])
        if edge or ncc<m['NCC_MIN']:
            continue
        ds.append(d)
        origins[i,k] = p
        if (i,k) not in panel:
            continue
        peak = c['start']-.5+p/fs
        r = dict(clip=i,rank=k,wrong=int(panel[i,k]),role=c['role'],
                 incomplete19=int(not c['complete']),no_rec=int(not strict),no_tag=int(not a),
                 near19peak=int(nearby(rows,c,peak)),
                 any01mark=int(np.any(abs(clocks[id(alt)][0]-t)<=eps)),
                 near01mark=int(nearby(alt,a,t)),near01peak=int(nearby(alt,a,peak)))
        if a:
            b = min(len(a['t']),len(c['t']))
            r.update(incomplete01=int(not a['complete']),counter_change=int(a['whale']!=c['whale']),
                     prefix_length_change=int(len(a['t'])!=len(c['t'])),
                     gap_change=int(np.any(abs(np.diff(a['t'][:b])-np.diff(c['t'][:b]))>eps)),
                     rank_absent=int(k>len(a['t'])),
                     rank_shift_us=round((a['t'][k-1]-t)*1e6,3) if k<=len(a['t']) else '',
                     rank_mismatch=int(k>len(a['t']) or abs(a['t'][k-1]-t)>eps),
                     same_row_mark=int(np.any(abs(a['t']-t)<=eps)))
        records[i,k] = r
    assert ds == isolated[c['line']]
assert records.keys()==panel.keys()
windows = defaultdict(list)
for key in records:
    p = origins[key]
    windows[pcm[key[0]][4*(p-60):4*(p+60)]].append(key)
initial = np.array([int.from_bytes(w[:4],'little') for w in windows], dtype='<u4')
copies = defaultdict(list)
centers = {(i,p) for (i,k),p in origins.items()}
for i,x in pcm.items():
    for j in np.flatnonzero(np.isin(np.frombuffer(x,dtype='<u4'),initial,kind='sort')):
        for key in windows.get(x[4*j:4*(j+120)],()):
            copies[key].append((i,j+60))
for key,r in records.items():
    copies[key].remove((key[0],origins[key]))
    hits = copies[key]
    r.update(reused=int(bool(hits)),selected_copy=sum(i in selected for i,p in hits),
             other_role=sum(i in clips and {clips[i]['role'],r['role']}=={'W','O'} for i,p in hits),
             accepted_copy=sum(x in centers for x in hits),
             copies=' '.join(str(i) for i,p in hits))
fields = list(dict.fromkeys(k for r in records.values() for k in r))
with (here/'id-bandnull-labels.csv').open('w',newline='') as f:
    out = csv.DictWriter(f, fieldnames=fields,lineterminator='\n')
    out.writeheader()
    out.writerows(records.values())
print('rows',len(rows),len(alt))
for wrong in (1,0):
    group = [r for r in records.values() if r['wrong']==wrong]
    print(wrong,len(group),{k:sum(r.get(k,0) for r in group) for k in fields
                             if k not in ('clip','rank','role','copies','rank_shift_us')})
