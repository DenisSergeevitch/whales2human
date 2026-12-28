"""Pre-mixture stereo comparisons for unchanged #3236 external donors."""
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np

inputs,scorer,parent = (Path(v).resolve() for v in sys.argv[1:])
allowed = {'c42bc69e544141e7937625a42f754e265524ac531e0cba73fc53e5b47c16c8e5',
           '8a31712f38dc2b988604c11e8a5d773814d6ed394ed41348dcb90b6a1d129de0'}
if sha256(parent.read_bytes()).hexdigest() not in allowed:
    raise ValueError('Check #3236 driver')
if sha256(scorer.read_bytes()).hexdigest()!='8478170d4e4f33bf50722b5e58803c13f94b6bce37e6743be3f8717dc672de8a':
    raise ValueError('Check #3235 scorer')
with TemporaryDirectory() as tmp:
    driver = Path(tmp)/parent.name
    driver.write_bytes(parent.read_bytes())
    manifest = 'stereo-caller-label.sha256'
    (driver.parent/manifest).write_bytes((parent.parent/manifest).read_bytes())
    with patch.object(sys,'argv',[str(driver),str(inputs),str(scorer)]):
        base = runpy.run_path(str(driver))
    for f in ('support','reuse','scores'):
        name = f'id-bandcopy-impostor-{f}.csv'
        assert (driver.parent/name).read_bytes()==(parent.parent/name).read_bytes()

with (inputs/'S19A/retagged.csv').open(encoding='utf-8-sig') as file:
    rows = dict(enumerate(csv.DictReader(file),2))


def flag(i):
    crop = base['lookup'][i]
    r = rows[crop.line]
    assert crop.slot==Decimal(r['Whale']) and crop.rec==r['REC']
    return int(Decimal(r['Focal']))


def normalize(x):
    norm = np.linalg.norm(x)
    assert norm>0
    return x/norm


bins = np.arange(6,46)
bands = np.floor((bins-6)*6/39).astype(int).clip(0,5)
kernel = np.exp(2j*np.pi*np.outer(bins,np.arange(-12,13))/180)


def features(x):
    assert x.shape==(180,2)
    F = np.fft.rfft(x,axis=0)[bins]
    M = np.abs(F)
    assert M.min()>0
    root = np.stack([np.linalg.norm(M[bands==k],axis=0) for k in range(6)])
    return normalize(root),normalize(M),normalize(F),normalize(F/M)


def compare(template,pulse,rotations):
    a,b,u,v = features(template)
    c,d,x,y = features(pulse)
    weighted = (u.conj()*x).sum(axis=1)
    phase = (v.conj()*y).sum(axis=1)
    # Direct circular comparison on the band-limited normalized waves.
    for left,right,cross in ((u,x,weighted),(v,y,phase)):
        waves = []
        for f in (left,right):
            z = np.zeros((91,2),dtype=complex)
            z[bins] = f
            waves.append(normalize(np.fft.irfft(z,n=180,axis=0)))
        explicit = [np.sum(waves[0]*np.roll(waves[1],-k,axis=0)) for k in range(-12,13)]
        assert np.allclose(explicit,(cross@kernel).real,atol=1e-12,rtol=0)
    return dict(envelope=np.sum(a*c),magnitude=np.sum(b*d),
                weighted=(weighted@kernel).real.max(),phase=(phase@kernel).real.max(),
                rotated=((weighted*rotations)@kernel).real.max(axis=1))


paired = base['paired']
assert (len(paired),len(base['greedy']))==(72,14)
greedy = {r['clip'] for r in base['greedy']}
rng = np.random.default_rng(3236)
rotations = {i:np.exp(2j*np.pi*rng.random((199,len(bins))))
             for i in sorted({i for r in paired for i in r['ids'][2:]})}
data = []
for r in paired:
    bg,t,s,o = r['ids']
    assert flag(t)==flag(s)
    role = 'balanced' if flag(t)==flag(o) else 'asym'+str(flag(t))
    template = base['donors'][t][0]
    scores = [compare(template,base['donors'][i][1],rotations[i]) for i in (s,o)]
    delta = {k:scores[0][k]-scores[1][k] for k in scores[0]}
    hits = [sum(a and b for a,b in r['outcomes']['masked',slot,1]) for slot in ('same','other')]
    data.append((bg in greedy,r['block'],role,delta,hits))
assert [sum(r[2]==k for r in data) for k in ('balanced','asym0','asym1')]==[8,48,16]
assert np.sum([r[4] for r in data],axis=0).tolist()==[72,25]


def wins(x):
    return (x>0)+.5*(x==0)


def summary(panel,role,scope,rows):
    blocks = sorted({r[1] for r in rows})
    groups = [np.array([r[1]==b for r in rows]) for b in blocks]
    info = dict(panel=panel,role=role,scope=scope,n=len(rows),blocks=len(groups))
    if not rows:
        return info
    def equal(x):
        return np.mean([x[g].mean(axis=0) for g in groups],axis=0)
    delta = {k:np.array([r[3][k] for r in rows]) for k in rows[0][3]}
    pref = {k:wins(x) for k,x in delta.items()}
    for k in ('envelope','magnitude','weighted','phase'):
        z = pref[k]
        env = pref['envelope']
        info.update({k+'_wins':z.sum(),k+'_ties':int((z==.5).sum()),
                     k+'_mean_gap':delta[k].mean(),k+'_equal':equal(z),
                     k+'_equal_gap':equal(delta[k]),k+'_over_env':int((z>env).sum()),
                     k+'_under_env':int((z<env).sum())})
    null = equal(pref['rotated'])
    info.update(rotated_mean=null.mean(),rotated_p05=np.quantile(null,.05),
                rotated_p95=np.quantile(null,.95),rotated_mean_gap=equal(delta['rotated']).mean())
    hits = np.array([r[4] for r in rows])
    for key,mask in [('weighted_only',pref['weighted']>pref['envelope']),
                     ('envelope_only',pref['weighted']<pref['envelope'])]:
        info[key+'_same'],info[key+'_other'] = hits[mask].sum(axis=0)
    return info


output = []
for panel in ('all','greedy'):
    for role in ('any','balanced','asym0','asym1'):
        rows = [r for r in data if (panel=='all' or r[0]) and (role=='any' or role==r[2])]
        output.append(summary(panel,role,'all',rows))
        for b in sorted({r[1] for r in data}):
            output.append(summary(panel,role,'only_'+b,[r for r in rows if r[1]==b]))
            output.append(summary(panel,role,'omit_'+b,[r for r in rows if r[1]!=b]))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=output[0],lineterminator='\n')
    writer.writeheader()
    for r in output:
        writer.writerow({k:round(float(v),10) if isinstance(v,np.floating) else v for k,v in r.items()})
