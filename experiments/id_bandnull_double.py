"""Local W/O double-mark support and T-914 delay compatibility only."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import runpy
from statistics import median
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
code = here/'stereo_caller_label.py'
assert sha256(code.read_bytes()).hexdigest()=='6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e'
m = runpy.run_path(str(code))
m['verify'](root)
fs = m['FS']
rows = m['load_rows'](root/m['S19A_NAME'])
clips = dict(m['join_clips'](rows))
times = {(c['line'],k+1):t for c in rows for k,t in enumerate(c['t'])}
isolated = {}
m['measure'](rows,root/'S07',Counter(),isolated)
sos = butter(4,[2000,45000],fs=fs,btype='bandpass',output='sos')


def scan(row,t):
    pcm,rate = sf.read(root/f"S07/{row['clip']}.wav",always_2d=True)
    assert rate==fs and pcm.shape[1]==2
    filtered = sosfiltfilt(sos,pcm,axis=0)
    k = round((t-row['start']+.5)*fs)
    assert k-240>=1200 and k+241<=len(pcm)-1200
    p = k-240+int(np.argmax(abs(filtered[k-240:k+241]).sum(axis=1)))
    d,ncc,edge = m['delay_m1'](filtered[p-60:p+60])
    if abs(pcm[p-60:p+61]).max()>=.999:
        flag = 'clipped'
    elif not (abs(filtered[p-3:p+4]).max(axis=0)>10*np.median(abs(filtered),axis=0)).all():
        flag = 'weak'
    elif edge or ncc<m['NCC_MIN']:
        flag = 'corr'
    else:
        flag = 'ok'
    return pcm,p,d,flag


def decide(d,a,b):
    if min(len(a),len(b))<3 or abs(median(a)-median(b))<=4:
        return '-'
    x,y = abs(d-median(a)),abs(d-median(b))
    return 'W' if x<=2 and y>4 else 'O' if y<=2 and x>4 else '-'


events,controls = [],[]
seen = set()
for i,a in clips.items():
    if a['role']!='W':
        continue
    for j,b in clips.items():
        if b['role']!='O':
            continue
        x,y = [isolated[c['line']] for c in (a,b)]
        for k,t in enumerate(a['t'],1):
            for l,u in enumerate(b['t'],1):
                if abs(t-u)>.001+1e-10:
                    continue
                third = any(min(abs(v-t),abs(v-u))<=.003 for h,v in times.items()
                            if h not in [(a['line'],k),(b['line'],l)])
                gate = m['pair_class'](a,b)
                result = dict(w=i,o=j,rank_w=k,rank_o=l,complete=int(a['complete'] and b['complete']),
                              third=int(third),n_w=len(x),n_o=len(y),templates=gate,
                              same_peak='',quality='',choice='-',gap_us='',to_w_us='',to_o_us='')
                events.append(result)
                if gate!='two' or third or not result['complete']:
                    continue
                if (i,j) not in seen:
                    seen.add((i,j))
                    for side,values in [('W',x),('O',y)]:
                        votes = Counter()
                        for h,d in enumerate(values):
                            other = values[:h]+values[h+1:]
                            votes[decide(d,other,y) if side=='W' else decide(d,x,other)]+=1
                        controls.append(dict(w=i,o=j,expected=side,n=len(values),hits=votes[side],
                                             errors=len(values)-votes[side]-votes['-'],held=votes['-']))
                p,r,d1,f1 = scan(a,t)
                q,s,d2,f2 = scan(b,u)
                # Compare the selected peak and all overlapping stereo frames.
                left,right = min(r,s),min(len(p)-r,len(q)-s)
                same = (abs((r-s)-(b['start']-a['start'])*fs)<=600 and
                        np.array_equal(p[r-left:r+right],q[s-left:s+right]))
                result.update(same_peak=int(same),quality=f1+' '+f2,
                              gap_us=abs(median(x)-median(y)),
                              to_w_us=max(abs(d-median(x)) for d in (d1,d2)),
                              to_o_us=max(abs(d-median(y)) for d in (d1,d2)))
                if same and f1==f2=='ok' and decide(d1,x,y)==decide(d2,x,y):
                    result['choice'] = decide(d1,x,y)

# Post-score scope check against PR 3044. Confirm the same links using exact
# S19A decimals and require common REC on the two annotated sides.
with (root/m['S19A_NAME']).open(encoding='utf-8-sig') as f:
    source = list(csv.DictReader(f))
ticks = {}
for i,c in clips.items():
    raw = source[c['line']-2]
    t = D(raw['TsTo'])
    for k in range(1,len(c['t'])+1):
        if k>1:
            t += D(raw[f'ICI{k-1}'])
        ticks[i,k] = t
exact = {(i,j,k,l) for (i,k),t in ticks.items() if clips[i]['role']=='W'
         for (j,l),u in ticks.items() if clips[j]['role']=='O' and abs(t-u)<=D('.001')}
assert exact=={(r['w'],r['o'],r['rank_w'],r['rank_o']) for r in events}
assert all(clips[i]['rec']==clips[j]['rec']!='' for i,j,k,l in exact)
for key,records in [('events',events),('controls',controls)]:
    if records:
        with (here/f'id-bandnull-double-{key}.csv').open('w',newline='') as f:
            out = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
            out.writeheader()
            out.writerows(records)
    print(key,len(records))
