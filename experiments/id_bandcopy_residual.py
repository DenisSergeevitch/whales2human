"""Specificity of the residual gate on the fixed single-donor controls."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

import numpy as np

here = Path(__file__).resolve().parent
root, src = map(Path,sys.argv[1:])


def table(name,digest):
    p = src/f'id-bandnull-residual-{name}.csv'
    assert sha256(p.read_bytes()).hexdigest()==digest
    with p.open() as f:
        return list(csv.DictReader(f))


def write(name,rows):
    with (here/f'id-bandcopy-residual-{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def fold(r):
    return int(r['w_rank']),int(r['o_rank'])


solos = table('solos','264223e61f75a38d53ed28867348813b9361ab4987dddc36cd172eadcbae4c88')
sums = table('sums','d12c708c06e683e5bc2c8db9380ac1c3ec41f68ec616d2b2727d2bdc7f022b4a')
isolated = {(*fold(r),r['expected']):r for r in solos}
mixtures = {(*fold(r),int(r['db']),int(r['shift'])):r for r in sums}
assert len(isolated)==90 and len(mixtures)==1125

# Rebuild the parent controls in isolated storage to avoid overwriting them.
with TemporaryDirectory() as temp:
    tmp = Path(temp)
    code = (here/'id_bandcopy.py').read_bytes()
    assert sha256(code).hexdigest()=='55c513cb7cdc0bb2d42db6f37807c1ddec87fcbce12adfab5f58cce1993f4ce2'
    (tmp/'id_bandcopy.py').write_bytes(code)
    replay = runpy.run_path(str(tmp/'id_bandcopy.py'))
    assert sha256((tmp/'id-bandcopy-grid.csv').read_bytes()).hexdigest()=='f16c78456dcfa790f08fc2561e956c9bebd49e0e1d4b4a7a4b28cceae1eba43c'

donors = replay['donors']
parent = replay['original']
fs = parent['fs']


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


def verified(y,p,d):
    result = residual(y,p,d)
    u = np.arange(-16,17)
    weights = (.5+.5*np.cos(np.pi*u/16))*np.sinc(round(d*fs*32/1e6)/32-u)
    t = p+np.arange(-160,160)
    target = y[t,0]
    predicted = (y[t[:,None]+u,1]@weights)/weights.sum()
    gain = np.linalg.lstsq(predicted[100:220,None],target[100:220],rcond=None)[0][0]
    check = np.sum((target-predicted*gain)**2)/np.sum(target**2)
    assert abs(check-result)<1e-10
    return result


scores = {(s,k):verified(v['band'],540,v['delay']) for s in donors for k,v in donors[s].items()}
for r in solos+sums:
    w,o = fold(r)
    limit = float(r['limit'])
    assert abs(limit-max(v for k,v in scores.items() if k not in [('W',w),('O',o)]))<1e-12
    if 'expected' in r:
        score = scores[r['expected'],int(r['rank'])]
        assert replay['solo'][w,o][r['expected'].lower()+'_solo']==r['old']
    else:
        a,b = donors['W'][w],donors['O'][o]
        gain = a['amp']/b['amp']*10**(int(r['db'])/20)
        ix = np.arange(120,961)
        y = a['band'][ix]+gain*b['band'][ix-int(r['shift'])]
        p = parent['strongest'](y,420)
        score = verified(y,p,parent['m']['delay_m1'](y[p-60:p+60])[0])
    assert abs(score-float(r['score']))<1e-10
    assert (r['old'] if score<=limit else '-')==r['new']


def copy_score(r):
    v = donors[r['role']][r['rank']]
    t = np.arange(121,962)[:,None]
    channel = np.arange(2)
    gain = 10**(r['db']/20)
    def mix(x):
        return x[t,channel]+gain*x[t-r['shift']-channel*r['extra'],channel]
    x,y = mix(v['raw_ext']),mix(v['band_ext'])
    factor = min(1.,.99/abs(x).max())
    p = parent['strongest'](y,420)
    assert p==parent['strongest'](y,420+r['shift'])
    d = parent['measure'](factor*x,factor*y,p,factor*np.hypot(v['floor'],gain*v['floor']))
    assert parent['classify'](d,*r['templates'])[0]==r['after']
    return verified(y,p,d)


groups = defaultdict(list)
for r in replay['trials']:
    solo = isolated[r['w'],r['o'],r['role']]
    double = mixtures[r['w'],r['o'],r['db'],r['shift']]
    assert r['two']==double['old'] and r['before']==solo['old']
    assert int(solo['both'])==r['both']==int(double['both'])
    score = copy_score(r)
    veto = score>float(solo['limit'])
    if r['extra']==0 and r['shift']==0:
        assert abs(score-float(solo['score']))<1e-10
    r.update(veto=veto,solo_pass=solo['new']!='-',two_veto=double['new']=='-')
    for panel in (['all','both'] if r['both'] else ['all']):
        for scope in (['all','later_weaker'] if r['db']<0 and r['shift']>0 else ['all']):
            pref = (panel,scope,r['role'],r['extra'])
            groups[pref+('all','all','-')].append(r)
            if scope=='all':
                groups[pref+(r['db'],r['shift'],'-')].append(r)
            for s in 'WO':
                for k in donors[s]:
                    if k!=r[s.lower()]:
                        groups[pref+('all','all',s+str(k))].append(r)

summary = []
for (panel,scope,role,extra,db,shift,omit),g in groups.items():
    issued = [r for r in g if r['after']!='-']
    lost = [r for r in issued if r['veto']]
    fresh = [r for r in lost if r['solo_pass']]
    common = [r for r in issued if r['two']!='-']
    summary.append(dict(panel=panel,scope=scope,role=role,right_extra=extra,db=db,shift=shift,
        omit=omit,n=len(g),prior_hold=len(g)-len(issued),issued=len(issued),lost=len(lost),
        retained=len(issued)-len(lost),lost_donors=len({r['rank'] for r in lost}),
        fresh=len(fresh),fresh_donors=len({r['rank'] for r in fresh}),
        solo_veto_repeat=sum(r['before']!='-' and not r['solo_pass'] for r in lost),
        solo_m1_hold=sum(r['before']=='-' for r in lost),
        two_issued=sum(r['two']!='-' for r in g),
        two_lost=sum(r['two']!='-' and r['two_veto'] for r in g),
        common=len(common),common_copy_lost=sum(r['veto'] for r in common),
        common_two_lost=sum(r['two_veto'] for r in common)))
write('grid',[r for r in summary if r['omit']=='-'])
write('omissions',[r for r in summary if r['omit']!='-'])
for side in 'WO':
    rows = [r for r in solos if r['expected']==side]
    print(side,len(rows),sum(r['old']!='-' for r in rows),sum(r['new']!='-' for r in rows))
