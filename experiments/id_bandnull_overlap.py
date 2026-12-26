"""Timing and raw-file availability only. No stereo performance calculation."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys
import wave

here = Path(__file__).parent
root = Path(sys.argv[1])


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


src = read(root/'S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')[:218]
rec = list(dict.fromkeys(r['REC'] for r in src))
idx = sorted(range(218),key=lambda j:(rec.index(src[j]['REC']),int(src[j]['Whale']),j))
mapping = dict(zip([i for i in range(1204,1423) if i!=1390],idx,strict=True))
dc = read(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
links = {int(r['clip']):dc[int(r['line'])-2] for r in read(here/'s07-join-audit/clip-rows.csv',
         '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
inventory = read(here/'id-audiochannel-inventory.csv','f6db221f3b334321a44255f4ce21cddf93c45e72bc9466733e59657ed2f91e69')
guard = read(here/'id-audiobackground-windows.csv','5c96bf1a28faf52626ba01879367971e78cd700e287a0e4c40465872da092cc9')
early = {int(r['clip']):int(r['failed'])==0 for r in guard}
det = {int(r['clip']):sorted(set(map(int,r['positions'].split()))) for r in inventory
       if r['reason']=='used' and r['day']=='2015-03-02'}
manifest = dict(reversed(s.split()) for s in (here/'stereo-caller-label.sha256').read_text().splitlines())
pcm,marks,info = {},{},{}
for i,j in mapping.items():
    r = info[i] = src[j]
    assert r['Tag']=='sw061b'
    t = [D(r['TsTo'])]
    for k in range(1,int(r['nClicks'])):
        v = D(r[f'ICI{k}'])
        if v<=0:
            break
        t.append(t[-1]+v)
    if len(t)==int(r["nClicks"]):
        marks[i] = t
    path = root/f'S07/{i}.wav'
    assert sha256(path.read_bytes()).hexdigest()==manifest[f'S07/{i}.wav']
    with wave.open(str(path)) as f:
        assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(120000,2,2)
        assert abs(f.getnframes()-round(120000*(D(r['Duration'])+1)))<=2
        pcm[i] = f.readframes(f.getnframes())
    if i in det:
        assert links[i]['codaNUM2018']==r['codaNUM2018']


def check(x,y):
    # Times in units of one 44.1 kHz sample.
    gap = min(abs(u-v) for u in x for v in y)
    wins = 0
    if min(len(x),len(y))>=4:
        for main,rival in [(x,y),(y,x)]:
            for p in (0,1):
                q = mean(main[p::2])
                diff = abs(abs(q-mean(main[1-p::2]))-abs(q-mean(rival[1-p::2])))
                wins += int(diff<=441)
    return int(gap<110),int(gap>=486),wins


print("complete",len(marks))
rows = []
for a,b in combinations(sorted(marks,key=lambda i:marks[i][0]),2):
    if marks[b][0]>=min(marks[a][-1],marks[b][-1]):
        continue
    shift = round((marks[b][0]-marks[a][0])*120000)
    lags = []
    for z in range(shift-600,shift+601):
        x,y = 4*max(0,z),4*max(0,-z)
        n = min(len(pcm[a])-x,len(pcm[b])-y)
        if pcm[a][x:x+128]==pcm[b][y:y+128] and pcm[a][x:x+n]==pcm[b][y:y+n]:
            lags.append(z)
    ann = [[t*44100 for t in marks[i]] for i in (a,b)]
    touch,sep,matched = check(*ann)
    n,m = map(len,ann)
    row = dict(a=a,b=b,same_rec=int(info[a]['REC']==info[b]['REC']),pcm_lags=len(lags),
               four=int(min(n,m)>=4),equal_count=int(n==m),annot_touch=touch,
               annot_clear=sep,annot_time=matched,detected=int(a in det and b in det),
               det_touch='',det_clear='',det_time='',within_clear='',type_match='',
               detected_match='',duration_match='',early='')
    if row['detected'] and len(lags)==1:
        x = list(map(D,det[a]))
        y = [D(i)+D(lags[0])*147/400 for i in det[b]]
        touch,sep,matched = check(x,y)
        d = [D(info[i]['Duration']) for i in (a,b)]
        kind = [links[i]['CodaType'].strip() for i in (a,b)]
        row.update(det_touch=touch,det_clear=sep,det_time=matched,
                   within_clear=int(all(v-u>=486 for t in [x,y] for u,v in zip(t,t[1:]))),
                   type_match=int(kind[0]==kind[1] and kind[0].lower() not in ('','0','na','unknown')),
                   detected_match=int(len(x)==len(y)),duration_match=int(max(d)<=min(d)*D('1.10')),
                   early=int(early[a] and early[b]) if a in early and b in early else '')
    rows.append(row)

with (here/'id-bandnull-overlap.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
for k in list(rows[0])[2:]:
    print(k,Counter(r[k] for r in rows))
