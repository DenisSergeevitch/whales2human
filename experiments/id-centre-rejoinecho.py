"""Direct and moving image trajectories adapted from @mussolene #3109 scene.py."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def load(directory):
    path = Path(directory)/'id-centre-rejoinnoise.py'
    if sha256(path.read_bytes()).hexdigest()!='548e84480a1e5d6905bd827fc970cb47beddac94d64e1eb4abeac40529a7d427':
        raise ValueError('Expected integrated #3398 id-centre-rejoinnoise.py')
    noise = runpy.run_path(str(path))
    turn,g,mid = noise['load'](path.parent)
    return noise,turn,g,mid


def trajectory(run,index,side):
    fs = 288000
    pad = fs//4
    depth = np.array([90.,30.,110.,70.])
    bottom = 260. if run%2==0 else 310.
    rng = np.random.default_rng([3201,run,index,side])
    tick = rng.uniform(.02,.45)
    heading = rng.uniform(0,2*np.pi)
    velocity = rng.uniform(.7,2.4)*np.array([np.cos(heading),np.sin(heading),rng.uniform(-.24,.24)])
    rng.random(2)
    rng.choice(np.arange(5))
    start = np.array([rng.uniform(90,300),0.,rng.uniform(110,235)])
    period = rng.uniform(.39,.64)
    turns = rng.uniform(-.03,.03)
    ticks,positions,centers = [],[],[]
    while tick<10:
        ticks.append(tick)
        positions.append(start+velocity*tick+np.array([-velocity[1],velocity[0],0])*turns*tick**2/2)
        centers.append(pad+(tick-np.sqrt(start[0]**2+(start[2]-depth[0])**2)/1500.)*fs)
        rng.lognormal(0,.35)
        tick += period*rng.lognormal(0,.055)
    p = np.array(positions)
    tr = dict(ticks=np.array(ticks),positions=p,bottom=bottom,ranges={},
              emissions=(np.array(centers)-pad)/fs)
    for name,z in [('direct',p[:,2]),('bottom_image',2*bottom-p[:,2]),('surface',-p[:,2])]:
        r = np.array([np.sqrt(v[0]**2+v[1]**2+(h-depth)**2) for v,h in zip(p,z)])
        tr['ranges'][name] = r
        tr[name] = ((np.array(centers)[:,None]+r*fs/1500.-pad)/288)/1000
        assert np.all(r>=tr['ranges']['direct'])
        assert np.max(abs(tr[name]-tr['emissions'][:,None]-r/1500))<1e-12
    return tr


def jitter(tr,run,index,side,kind='direct'):
    seed = [3398,run,index,side]+([] if kind=='direct' else [1])
    x = tr[kind]
    return x+np.random.default_rng(seed).uniform(-.0005,.0005,size=x.shape)


def scenes(g,kind='bottom_image'):
    for run in (7,8,9):
        for index in range(31):
            pre,post,echoes = {},{},{}
            for side in range(6):
                tr = trajectory(run,index,side)
                assert np.array_equal(tr['direct'],g['source'](run,index,side))
                direct = jitter(tr,run,index,side)
                t = tr['direct'][:,0]
                post[side] = direct[t>=6]
                if side<5:
                    pre[side] = direct[t<4]
                    echoes[side] = jitter(tr,run,index,side,kind)[t>=6]
            assert min(map(len,[*pre.values(),*post.values(),*echoes.values()]))>=4
            yield run,index,pre,post,echoes


def results(directory):
    noise,turn,g,mid = load(directory)
    cuts = noise['cutoffs'](turn,g,mid)
    stats = defaultdict(Counter)
    changes = defaultdict(Counter)
    arms = ('empty','entrant','bottom')
    for run,index,pre,post,echoes in scenes(g):
        original = mid['costs'](turn,pre,post)
        local = defaultdict(Counter)
        for d in range(5):
            survivor = (d+1)%5
            replacement = dict(post)
            replacement[5] = echoes[survivor]
            reflected = mid['costs'](turn,pre,replacement)
            for method in ('late','mid'):
                assert np.array_equal(reflected[method][:,:5],original[method][:,:5])
                outcomes = {}
                for arm in arms:
                    ids = np.array([i for i in range(5) if i!=d]+([] if arm=='empty' else [5]))
                    c = (reflected if arm=='bottom' else original)[method][:,ids]
                    chosen = turn['choose'](c,cuts[method])['both']
                    rev = turn['choose'](c[::-1,::-1],cuts[method])['both'][::-1]
                    assert np.array_equal(chosen,np.where(rev<0,-1,len(ids)-1-rev))
                    v = np.where(chosen<0,-1,ids[chosen])
                    assert sum(v==5)<=1
                    status = ['held' if b<0 else 'correct' if i==b else 'wrong' for i,b in enumerate(v)]
                    outcomes[arm] = status
                    s = local[method,arm]
                    s.update(variants=1,departed_issued=int(v[d]>=0),departed_held=int(v[d]<0),
                             departed_to_decoy=int(v[d]==5),survivor_to_decoy=int(sum(v==5)-(v[d]==5)),
                             donor_to_decoy=int(v[survivor]==5),errors=status.count('wrong'),
                             held=status.count('held'),survivor_correct=status.count('correct'),
                             survivor_wrong=status.count('wrong')-int(v[d]>=0),
                             survivor_held=status.count('held')-int(v[d]<0))
                for base in ('empty','entrant'):
                    for i,(before,after) in enumerate(zip(outcomes[base],outcomes['bottom'])):
                        for panel in (run,'all'):
                            changes[panel,method,base,'departed' if i==d else 'survivor'][before,after]+=1
        for (method,arm),s in local.items():
            assert s['errors']+s['held']+s['survivor_correct']==25
            assert s['survivor_correct']+s['survivor_wrong']+s['survivor_held']==20
            base = local[method,'entrant']
            s.update(scenes=1,inherit_scenes=int(s['departed_to_decoy']>0),
                     fewer_errors_vs_entrant=int(s['errors']<base['errors']),
                     equal_errors_vs_entrant=int(s['errors']==base['errors']),
                     more_errors_vs_entrant=int(s['errors']>base['errors']))
            for panel in (run,'all'):
                stats[panel,method,arm].update(s)
    for (panel,method,arm),s in stats.items():
        yield dict(run=panel,method=method,arm=arm,**s)
    for (panel,method,base,role),counts in changes.items():
        n = stats[panel,method,base]['variants']
        assert sum(counts.values())==n*(4 if role=='survivor' else 1)
        for before in ('correct','wrong','held'):
            yield dict(run=panel,method=method,arm=base+'_to_bottom',role=role,before=before,
                       **{'after_'+k:counts[before,k] for k in ('correct','wrong','held')})


def excess():
    """Post hoc physical image-minus-direct times, before timing noise."""
    samples = defaultdict(list)
    for run in (7,8,9):
        for index in range(31):
            for side in range(5):
                tr = trajectory(run,index,side)
                late = tr['direct'][:,0]>=6
                ms = (tr['ranges']['bottom_image'][late]-tr['ranges']['direct'][late])/1.5
                assert np.max(abs(ms-1000*(tr['bottom_image'][late]-tr['direct'][late])))<1e-8
                for panel in (run,'all'):
                    samples[panel].append(ms)
    for panel,values in samples.items():
        delays = np.vstack(values)
        inside = (delays>=15)&(delays<=16)
        yield dict(run=panel,method='physical',arm='bottom_excess',events=len(delays),
                   event_receivers=delays.size,min_ms=format(delays.min(),'.9g'),
                   max_ms=format(delays.max(),'.9g'),inside_15_16=int(inside.sum()),
                   events_inside=int(inside.any(axis=1).sum()))


if __name__=='__main__':
    out = list(results(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent))
    out.extend(excess())
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for row in out for k in row)),lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
