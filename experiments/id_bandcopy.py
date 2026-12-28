"""One-donor controls on the frozen two-donor M1 grid."""
import csv
from collections import Counter, defaultdict
from itertools import product
from hashlib import sha256
from pathlib import Path
import runpy
from statistics import median
import sys
from tempfile import TemporaryDirectory

import numpy as np
from scipy.signal import sosfiltfilt
import soundfile as sf

here = Path(__file__).resolve().parent
root, src = map(Path,sys.argv[1:])
pins = {
    'id_bandnull_mix.py':'9137a3ebaba8fea796a69e2097fea6a64afe559252663a36daafd54c40140e61',
    'id-bandnull-double-events.csv':'5a58676e4b1b969c7fb78a62cc304d2aaa5e2d46c8cac40d68a3923a7f8809c1',
    'stereo_caller_label.py':'6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e',
    'stereo-caller-label.sha256':'1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383',
}
with TemporaryDirectory() as tmp:
    for key,digest in pins.items():
        data = (src/key).read_bytes()
        assert sha256(data).hexdigest()==digest
        (Path(tmp)/key).write_bytes(data)
    original = runpy.run_path(str(Path(tmp)/'id_bandnull_mix.py'))
    for key,digest in [('trials','12a2bb45f8b3185498ae6c3d3f833552ac4a9c28edb88906fd83dcf2eaa31981'),
                       ('solo','4a1b341f2e630ce728cf1bf1cb1a6cef67d0aaceaf5d3269ddf54a1a15f8a9be')]:
        assert sha256((Path(tmp)/f'id-bandnull-mix-{key}.csv').read_bytes()).hexdigest()==digest

donors = {}
centers = []
for role,clip in [('W',1360),('O',1381)]:
    raw,rate = sf.read(root/f'S07/{clip}.wav',always_2d=True)
    band = sosfiltfilt(original['sos'],raw,axis=0)
    pulses = original['extract'](clip)
    donors[role] = {p['rank']:p for p in pulses}
    for p in pulses:
        t = p['pos']
        centers.append(t+(original['lags'][0] if role=='O' else 0))
        for key,x in [('raw',raw),('band',band)]:
            p[key+'_ext'] = x[t-541:t+542]
            assert len(p[key+'_ext'])==1083 and np.array_equal(p[key+'_ext'][1:-1],p[key])
assert min(np.diff(sorted(centers)))>1082
assert len(donors['W'])==5 and len(donors['O'])==9


def decision(p,a,b,db,shift,extra):
    gain = 10**(db/20)
    def mix(x):
        left = x[121-shift:962-shift,0]
        right = x[121-shift-extra:962-shift-extra,1]
        return x[121:962]+gain*np.column_stack((left,right))
    x,y = mix(p['raw_ext']),mix(p['band_ext'])
    factor = min(1.,.99/abs(x).max())
    floor = np.hypot(p['floor'],gain*p['floor'])
    # Independent grid implementation, checked against the parent for exact copies.
    peak = np.abs(y).sum(axis=1)
    t = 180+int(np.argmax(peak[180:661]))
    if t!=180+shift+int(np.argmax(peak[180+shift:661+shift])):
        return '-','peak'
    d,ncc,edge = original['m']['delay_m1'](factor*y[t-60:t+60])
    if (edge or ncc<.70 or factor*np.abs(x[t-60:t+61]).max()>=.999
            or np.any(np.abs(y[t-3:t+4]).max(axis=0)<=10*floor)):
        return '-','quality'
    if abs(d-a)<=2 and abs(d-b)>4:
        return 'W','issued'
    if abs(d-b)<=2 and abs(d-a)>4:
        return 'O','issued'
    return '-','distance'


def write(key,rows):
    with (here/f'id-bandcopy-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


solo = {(r['w_rank'],r['o_rank']):r for r in original['solo']}
assert len(solo)==45
trials = []
for r in original['results']:
    ranks = (r['w_rank'],r['o_rank'])
    a,b = [median(p['delay'] for k,p in donors[role].items() if k!=rank)
           for role,rank in zip('WO',ranks)]
    assert abs(a-b)>4
    for role,rank in zip('WO',ranks):
        pulse = donors[role][rank]
        before = solo[ranks][role.lower()+'_solo']
        for extra in (0,-1,1):
            db,shift = r['db'],r['shift']
            after,why = decision(pulse,a,b,db,shift,extra)
            if extra==0:
                assert (after,why)==original['decide'](pulse,pulse,a,b,db,shift)
            trials.append(dict(role=role,rank=rank,w=ranks[0],o=ranks[1],both=r['both'],
                               extra=extra,db=db,shift=shift,before=before,after=after,why=why,
                               two=r['answer'],templates=(a,b)))
assert len(trials)==6750

groups = defaultdict(list)
for r in trials:
    for panel in (['all','both'] if r['both'] else ['all']):
        prefix = panel,r['role'],r['extra']
        for db,shift in [(r['db'],r['shift']),(r['db'],'all'),('all',r['shift']),('all','all')]:
            groups[prefix+(db,shift,'-')].append(r)
        for side in 'WO':
            for rank in donors[side]:
                if r[side.lower()]!=rank:
                    groups[prefix+('all','all',side+str(rank))].append(r)

summary = []
for (panel,role,extra,db,shift,omit),g in groups.items():
    c = Counter(r['why'] for r in g)
    lost = sum(r['before']!='-' and r['after']=='-' for r in g)
    new = sum(r['before']=='-' and r['after']!='-' for r in g)
    switch = sum(r['before']!=r['after'] and '-' not in (r['before'],r['after']) for r in g)
    row = dict(panel=panel,role=role,right_extra=extra,db=db,shift=shift,omit=omit,n=len(g),
               donors=len({r['rank'] for r in g}),templates=len({r['templates'] for r in g}),
               folds=len({(r['w'],r['o']) for r in g}),
               solo_hold=sum(r['before']=='-' for r in g),
               W=sum(r['after']=='W' for r in g),O=sum(r['after']=='O' for r in g),
               hold=len(g)-c['issued'],lost=lost,new=new,switch=switch,changes=lost+new+switch,
               peak=c['peak'],quality=c['quality'],distance=c['distance'],
               two_hold=sum(r['two']=='-' for r in g),
               both_hold=sum(r['two']==r['after']=='-' for r in g))
    assert row['changes']==sum(r['before']!=r['after'] for r in g)
    summary.append(row)
write('grid',[r for r in summary if r['omit']=='-'])
write('omissions',[r for r in summary if r['omit']!='-'])

# Post-score checks of reuse and order symmetry, without changing decisions.
unique = []
for role,extra in product('WO',(0,-1,1)):
    cells = defaultdict(set)
    for r in trials:
        if r['role']==role and r['extra']==extra:
            cells[r['rank'],r['db'],r['shift']].add((r['before'],r['after']))
    for rank in sorted(donors[role]):
        local = {(db,t):v for (k,db,t),v in cells.items() if k==rank}
        assert len(local)==25
        if not extra:
            assert all(local[-db,-t]==v for (db,t),v in local.items())
        unique.append(dict(role=role,rank=rank,right_extra=extra,
                           cells=len(local),ambiguous=sum(len(v)>1 for v in local.values()),
                           any_change=sum(any(a!=b for a,b in v) for v in local.values()),
                           always_change=sum(all(a!=b for a,b in v) for v in local.values())))
write('reuse',unique)
