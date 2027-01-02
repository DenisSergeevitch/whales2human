"""Transfer the frozen residual veto across disjoint recording components."""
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


from itertools import product
from collections import defaultdict


def write(key,records):
    with (here/f'id-bandnull-transfer-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
        out.writeheader()
        out.writerows(records)


def strongest(y,k):
    return k-240+int(np.argmax(abs(y[k-240:k+241]).sum(axis=1)))


def measure(x,y,p,floor):
    d,ncc,edge = m['delay_m1'](y[p-60:p+60])
    if edge or ncc<m['NCC_MIN'] or abs(x[p-60:p+61]).max()>=.999:
        return None
    if not (abs(y[p-3:p+4]).max(axis=0)>10*floor).all():
        return None
    return d


def extract(i):
    c = clips[i]
    x,rate = sf.read(root/f'S07/{i}.wav',always_2d=True)
    assert rate==fs
    y = sosfiltfilt(sos,x,axis=0)
    floor = np.median(abs(y),axis=0)
    pulses = []
    for rank,t in enumerate(c['t'],1):
        if any(abs(u-t)<.003 for (line,_),u in times.items() if line!=c['line']):
            continue
        p = strongest(y,round((t-c['start']+.5)*fs))
        d = measure(x,y,p,floor)
        if d is None:
            continue
        amp = np.linalg.norm(y[p-60:p+60])
        pulses.append(dict(rank=rank,pos=p,delay=d,amp=amp,raw=x[p-540:p+541],
                           band=y[p-540:p+541],floor=floor))
    assert [r['delay'] for r in pulses]==isolated[c['line']]
    return pulses


def decide(w,o,a,b,db,shift):
    # Floating sum on a common axis from -420 through +420.
    scale = w['amp']/o['amp']*10**(db/20)
    keep = slice(120-shift,961-shift)
    x = w['raw'][120:961]+scale*o['raw'][keep]
    y = w['band'][120:961]+scale*o['band'][keep]
    floor = np.hypot(w['floor'],scale*o['floor'])
    factor = min(1.,.99/abs(x).max())
    p = strongest(y,420)
    if p!=strongest(y,420+shift):
        return '-', 'peak'
    d = measure(factor*x,factor*y,p,factor*floor)
    if d is None:
        return '-', 'quality'
    return classify(d,a,b)[0],residual(y,p,d)


def classify(d,a,b):
    if abs(d-a)<=2 and abs(d-b)>4:
        return 'W','issued'
    if abs(d-b)<=2 and abs(d-a)>4:
        return 'O','issued'
    return '-','distance'


def residual(signal,p,delay):
    offsets = np.arange(-16,17)
    kernel = np.hanning(33)*np.sinc(offsets-delay*fs/1e6)
    kernel /= kernel.sum()
    a = signal[p-160:p+160,0]
    b = np.correlate(signal[p-176:p+176,1],kernel,mode='valid')
    assert len(b)==len(a)==320
    gain = (a[100:220]@b[100:220])/(b[100:220]@b[100:220])
    error = a-gain*b
    return float((error@error)/(a@a))


from itertools import combinations
from statistics import mean
from scipy.optimize import milp,Bounds,LinearConstraint
import wave

# Check all raw clip boundaries, including the file without a row assignment.
def components():
    parent = {i:i for i in range(1204,1423)}

    def find(i):
        while parent[i]!=i:
            i = parent[i]
        return i

    def join(i,j):
        a,b = sorted((find(i),find(j)))
        parent[b] = a

    pcm = {}
    for i in parent:
        with wave.open(str(root/f'S07/{i}.wav')) as f:
            assert f.getframerate()==fs and f.getsampwidth()==2 and f.getnchannels()==2
            pcm[i] = f.readframes(f.getnframes())
    for i,j in combinations(sorted(clips,key=lambda i:clips[i]['start']),2):
        if (clips[j]['start']-clips[i]['start'])*fs<=len(pcm[i])//4+1200:
            join(i,j)
    # First 16 stereo frames accelerate search. Verify the entire overlap.
    starts = defaultdict(list)
    for j,y in pcm.items():
        starts[y[:64]].append(j)
    for i,x in pcm.items():
        # A non-overlapping regex search could skip nearby valid origins.
        # Search only aligned frames with possible initial stereo values.
        frames = np.frombuffer(x,dtype='<u4')
        initial = np.array([int.from_bytes(h[:4],'little') for h in starts],dtype='<u4')
        for index in np.flatnonzero(np.isin(frames,initial,kind='sort')):
            k = 4*int(index)
            if len(x)-k<4800 or x[k:k+64] not in starts:
                continue
            for j in starts[x[k:k+64]]:
                if find(i)==find(j):
                    continue
                size = min(len(x)-k,len(pcm[j]))
                if x[k:k+size]==pcm[j][:size]:
                    join(i,j)
    return {i:find(i) for i in parent}


comp = components()
old = {clips[i]['rec'] for i in [1360,1381]}
omit = {comp[i] for i,r in clips.items() if r['rec'] in old}
episode = {}
for i in sorted(clips,key=lambda i:clips[i]['start']):
    reach = clips[i]['start']+clips[i]['duration']
    if not episode or clips[i]['start']>end+10:
        first,end = i,reach
    episode[i] = first
    end = max(end,reach)

counts = [dict(step='all',n=len(clips)),dict(step='excluded_REC',n=sum(r['rec'] in old for r in clips.values()))]
pool = [i for i in clips if comp[i] not in omit]
counts.append(dict(step='remaining',n=len(pool)))
pool = [i for i in pool if clips[i]['complete'] and clips[i]['nacc']>=4 and clips[i]['role'] in ['W','O']]
counts.append(dict(step='four_each_candidates',n=len(pool)))
donors = {i:extract(i) for i in pool}
pool = [i for i in pool if min(np.diff([r['pos'] for r in donors[i]]))>1080]
counts.append(dict(step='separated_clips',n=len(pool)))
pairs = [(i,j) for i,j in product(pool,repeat=2) if clips[i]['role']=='W' and clips[j]['role']=='O'
         and clips[i]['rec']==clips[j]['rec'] and episode[i]==episode[j]]
counts.append(dict(step='same_episode_pairs',n=len(pairs)))
pairs = [(i,j) for i,j in pairs if m['pair_class'](clips[i],clips[j])=='two']
counts.append(dict(step='resolved_pairs',n=len(pairs)))
pairs = [(i,j) for i,j in pairs if comp[i]!=comp[j]]
pairs.sort(key=lambda t:(abs(clips[t[0]]['start']-clips[t[1]]['start']),*t))
counts.append(dict(step='separate_pairs',n=len(pairs)))
print(counts,flush=True)
write('coverage',counts)
if not pairs:
    sys.exit()

# Obtain cardinality first, then include each earliest feasible edge.
def maximum(edges):
    if not edges:
        return 0
    units = sorted({comp[i] for e in edges for i in e})
    A = np.array([[int(u in (comp[i],comp[j])) for i,j in edges] for u in units])
    res = milp(-np.ones(len(edges)),integrality=1,bounds=Bounds(0,1),
               constraints=LinearConstraint(A,0,1),options={'mip_rel_gap':0})
    assert res.success and res.mip_gap==0
    return round(-res.fun)


target = maximum(pairs)
picked = []
while len(picked)<target:
    edge = pairs.pop(0)
    active = {comp[i] for i in edge}
    rest = [t for t in pairs if active.isdisjoint(comp[i] for i in t)]
    if len(picked)+1+maximum(rest)==target:
        picked.append(edge)
        pairs = rest
assert len({comp[i] for t in picked for i in t})==2*target
print('picked',picked,flush=True)

stats = defaultdict(Counter)
pair_rows = []
for i,j in picked:
    ws,os = donors[i],donors[j]
    for r in ws+os:
        r['score'] = residual(r['band'],540,r['delay'])
    supported = 0
    for w,o in product(ws,os):
        train = [r for r in ws+os if r is not w and r is not o]
        a = median(r['delay'] for r in ws if r is not w)
        b = median(r['delay'] for r in os if r is not o)
        if abs(a-b)<=4:
            continue
        supported += 1
        limit = max(r['score'] for r in train)
        solos = Counter()
        for expected,r in [('W',w),('O',o)]:
            p = strongest(r['band'],540)
            d = measure(r['raw'],r['band'],p,r['floor'])
            before = classify(d,a,b)[0] if d is not None else '-'
            after = before if before!='-' and residual(r['band'],p,d)<=limit else '-'
            for key,answer in [('old',before),('new',after)]:
                solos[key+'_solo_'+('hit' if answer==expected else 'hold' if answer=='-' else 'wrong')]+=1
        panels = ['all','both'] if solos['old_solo_hit']==2 else ['all']
        for panel in panels:
            stats[panel,i,j,'all','all'].update(solos)
        for db,shift in product((-12,-6,0,6,12),(-120,-60,0,60,120)):
            before,score = decide(w,o,a,b,db,shift)
            after = before if before!='-' and score<=limit else '-'
            for panel in panels:
                for lev,dt in [('all','all'),(db,'all'),('all',shift),(db,shift)]:
                    entry = stats[panel,i,j,lev,dt]
                    entry['n']+=1
                    for key,answer in [('old',before),('new',after)]:
                        entry[key+'_'+('hold' if answer=='-' else answer)]+=1
    pair_rows.append(dict(w=i,o=j,episode=episode[i],wc=comp[i],oc=comp[j],
                          nw=len(ws),no=len(os),pairs=len(ws)*len(os),supported=supported))
write('selected',pair_rows)
fields = ['n']+[p+'_'+q for p in ['old','new'] for q in
                ['W','O','hold','solo_hit','solo_wrong','solo_hold']]


def collect(counters,full=True):
    c = sum(counters,Counter())
    return {f:c[f] for f in fields if full or 'solo' not in f}


def record(c):
    sole = c['old_solo_hit']
    mix = c['old_W']+c['old_O']
    if not sole or not mix:
        return None
    return (1-c['new_solo_hit']/sole,1-(c['new_W']+c['new_O'])/mix)


details,grid,summaries = [],[],[]
for panel in ('all','both'):
    groups = defaultdict(list)
    for i,j in picked:
        c = stats[panel,i,j,'all','all']
        rates = record(c)
        details.append(dict(panel=panel,w=i,o=j,episode=episode[i],**collect([c]),
                            solo_loss=rates[0] if rates else '',mix_loss=rates[1] if rates else ''))
        groups[episode[i]].append(c)
    for lev,dt in product(['all',-12,-6,0,6,12],['all',-120,-60,0,60,120]):
        grid.append(dict(panel=panel,db=lev,shift=dt,
                         **collect([stats[panel,i,j,lev,dt] for i,j in picked],False)))
    for mode,key in [('all','')]+list(product(('episode','omit'),sorted(groups))):
        g = [v for k,v in groups.items() if mode=='all' or (mode=='episode')==(key==k)]
        if not g:
            continue
        cells = [c for group in g for c in group]
        rates = [[record(c) for c in group if record(c)] for group in g]
        active = [r for r in rates if r]
        loss = [mean(mean(t[col] for t in r) for r in active) for col in (0,1)] if active else ['','']
        summaries.append(dict(panel=panel,mode=mode,key=key,episodes=len(active),
                              pairs=sum(map(len,active)),**collect(cells),
                              solo_loss=loss[0],mix_loss=loss[1]))
write('pairs',details)
write('grid',grid)
write('summary',summaries)
