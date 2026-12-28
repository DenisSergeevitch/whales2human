"""Line padding, stereo proposal agreement and nominal within-crop comparisons."""
import csv
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys
import soundfile as sf

root,edge,stereo,driver = sys.argv[1:]
raw = Path(edge).read_bytes()
assert sha256(raw).hexdigest()=='17fe737edae9dab4f2bccb197d710bfe3f12417370215324b21de36646e077f5'
env = {}
original = sys.argv
try:
    sys.argv = [edge,root,stereo,driver]
    exec(compile(raw.split(b'\nresults = defaultdict')[0],edge,'exec'),env)
finally:
    sys.argv = original
s,m = env['s'],env['m']
exact = s['exact']
valid = s['valid']
assert sum(c['first'] for c in valid)==147


def compare(c):
    x,fs = sf.read(s['files'][c['k']])
    assert fs==120000
    views = []
    for channel in (0,1):
        y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x[:,channel],4,5,padtype='line'))
        t = m['detect'](y,24,960)
        groups,_ = m['proposals'](y,t,None)
        views.append([t[ix] for ix in groups['inclusive','level'] if s['screen'](t[ix])])
    a,b = views
    pairs = [(i,j) for i,v in enumerate(a) for j,w in enumerate(b) if exact(v,w)]
    stats = {}
    jointly = Counter(n=1,pairs=len(pairs),pair_issued=int(bool(pairs)),
                      either_issued=int(bool(a or b)),both_issued=int(bool(a and b)),
                      both_single_agree=int(len(a)==len(b)==len(pairs)==1))
    for ch,v in enumerate(views):
        keep = [p[ch] for p in pairs]
        assert len(keep)==len(set(keep))
        agreed = [v[i] for i in keep]
        for rule,sets in [('all',v),('single',v if len(v)==1 else []),('agree',agreed),
                          ('single_agreed_pair',agreed if len(agreed)==1 else []),
                          ('both_single_agree',agreed if len(a)==len(b)==1 else [])]:
            z = Counter(n=1,issued=int(bool(sets)),proposals=len(sets))
            for key in ('target','decoy'):
                z[key] = sum(exact(u,c[key]) for u in sets)
                assert z[key]<=1
            stats[ch,rule] = z
    for key in ('target','decoy'):
        for i in range(3):
            jointly[f'{key}_pair_{i}'] = 0
        hits = [stats[ch,'all'][key] for ch in range(2)]
        jointly[key+'_either'] = max(hits)
        jointly[key+'_both'] = min(hits)
        for i,j in pairs:
            count = int(exact(a[i],c[key]))+int(exact(b[j],c[key]))
            jointly[f'{key}_pair_{count}'] += 1
        assert jointly[key+'_pair_2']<=min(hits)
    return stats,jointly


records = [(c,*compare(c)) for c in valid]
rules = list(records[0][1])
for ch in (0,1):
    assert [sum(z[ch,r][k] for _,z,_ in records) for r,k in
            [('all','proposals'),('all','target'),('single','target'),('all','decoy')]]==[
                (85,82)[ch],49,(38,41)[ch],0]
    assert sum(z[ch,'all']['target'] for c,z,_ in records if c['first'])==(42,39)[ch]
rows,paired = [],[]
for subset in ('all','first'):
    base = [v for v in records if subset=='all' or v[0]['first']]
    panels = {'all':base}
    for rec in s['order']:
        panels['only_'+rec] = [v for v in base if v[0]['rec']==rec]
        panels['omit_'+rec] = [v for v in base if v[0]['rec']!=rec]
    for label,items in panels.items():
        joint = Counter()
        sums = {k:Counter() for k in rules}
        for c,stats,j in items:
            joint.update(j)
            for k,v in stats.items():
                sums[k].update(v)
        paired.append(dict(subset=subset,panel=label,**joint))
        assert sum(joint['target_pair_'+str(i)] for i in range(3))==joint['pairs']
        assert sum(sums[ch,'agree']['target'] for ch in range(2))==2*joint['target_pair_2']+joint['target_pair_1']
        for (ch,rule),z in sums.items():
            fraction = round(z['target']/z['proposals'],6) if z['proposals'] else ''
            rows.append(dict(subset=subset,panel=label,channel=ch+1,rule=rule,n=len(items),
                             issued=z['issued'],withheld=len(items)-z['issued'],proposals=z['proposals'],
                             target=z['target'],lost=sums[ch,'all']['target']-z['target'],
                             reversed=z['decoy'],fraction=fraction))
for suffix,data in [('',rows),('-pairs',paired)]:
    columns = list(dict.fromkeys(k for r in data for k in r))
    with Path(__file__).with_name('id-bandcopy-lineagree'+suffix+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=columns,restval=0,lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
