"""T-1129. Replay offline round trips. No positions are printed or saved."""
import io
import sys
import tarfile
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation


PIN = '9b2ee41377c41c379b5bf19c626b31a687a4076f8571ad5d8739239df5d7369a'
ROOT = 'GNSS-A_Hokkaido_2019-2024/'


def read(source):
    if sha256(source.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected Tomita et al., Zenodo 18277176 v1")
    with tarfile.open(source, 'r:gz') as f:
        # Read text members into memory. Never extract files to disk.
        return {m.name[len(ROOT):]:np.loadtxt(io.BytesIO(f.extractfile(m).read()),ndmin=2)
                for m in f if m.isfile() and m.name.startswith(ROOT)
                and m.name.endswith(('/pxp-ini.inp','/tr-ant.inp','/ss_prof.inp','/obsdata.inp'))}


def ends(rows, offset):
    result = []
    for start in (3,10):
        angles = rows[:,[start+5,start+4,start+3]] * [1,1,-1]
        arm = Rotation.from_euler('yxz',angles,degrees=True).apply(offset)
        result.append(rows[:,start:start+3]+arm)
    return np.array(result)


def lengths(ends, bottom):
    return np.linalg.norm(ends-bottom,axis=2).sum(axis=0)


def direct(points, bottom, profile, step):
    # Within each leg use equal-thickness layers sampled at the middle.
    # For horizontal slowness p the local sine from vertical is p*c.
    xp,fp = profile.T
    assert (np.diff(xp)>0).all() and min(fp)>0 and xp[-1] >= -bottom[2]
    z0 = -points[:,2]
    dz = -bottom[2]-z0
    assert (dz>0).all()
    n = np.ceil(dz/step).astype(int)
    h = dz/n
    j = np.arange(max(n))
    z = z0[:,None]+(j+.5)*h[:,None]
    w = h[:,None]*(j<n[:,None])
    speed = np.interp(z,xp,fp)
    distance = np.linalg.norm(points[:,:2]-bottom[:2],axis=1)

    def horizontal(p):
        s = speed*p[:,None]
        return (w*s/np.sqrt(1-s*s)).sum(axis=1)

    lo = np.zeros_like(distance)
    hi = (1-1e-10)/speed.max(axis=1)
    bracket = horizontal(hi)>=distance
    for _ in range(36):
        p = (lo+hi)/2
        short = horizontal(p)<distance
        lo = np.where(short,p,lo)
        hi = np.where(short,hi,p)
    p = (lo+hi)/2
    if not np.all(np.abs(horizontal(p)[bracket]-distance[bracket]) < 1e-4):
        raise ValueError("Did not solve the horizontal range")
    duration = (w/(speed*np.sqrt(1-(speed*p[:,None])**2))).sum(axis=1)
    return np.where(bracket,duration,np.nan)


def trip(endpoints,bottom,profile,step):
    return sum(np.concatenate([direct(side[i:i+48],bottom,profile,step)
                               for i in range(0,len(side),48)]) for side in endpoints)


def cases(data):
    for site in ('G21','G22','G23'):
        bottom = data[site+'/pxp-ini.inp']
        paths = sorted([s[:-11] for s in data if s.startswith(site+'/') and s.endswith('/obsdata.inp')],
                       key=lambda prefix: data[prefix+'obsdata.inp'][:,2].min())
        assert len(paths) in (5,6,7) and 'KS-19-12' in paths[0]
        for ix,folder in enumerate(paths):
            rows = data[folder+'obsdata.inp']
            assert rows.shape[1]==18
            obs = rows[rows[:,17]==1]
            arm = data[folder+'tr-ant.inp'][0]
            if ix==0:
                ref = obs[np.isin(obs[:,0],[1,2,3])]
                length = lengths(ends(ref,arm),bottom[ref[:,0].astype(int)-1])
                calibration = np.median(length/ref[:,1])
                print('reference',site,len(rows),len(ref),round(calibration,6))
                continue
            campaign = folder.split('/')[1].split('_')[0]
            current = data[folder+'ss_prof.inp']
            earlier = data[paths[ix-1]+'ss_prof.inp']
            for device in (4,3):
                target = np.flatnonzero((rows[:,17]==1) & (rows[:,0]==device))
                order = target[np.argsort(rows[target,2],kind='stable')]
                ticks = rows[order,2]//300
                ids = order[np.r_[True,np.diff(ticks)>0]]
                sub = rows[ids]
                assert np.isfinite(sub).all() and (sub[:,1]>0).all() and len(sub)>0
                eg = ends(sub,arm)
                fixed = bottom[device-1]
                length = lengths(eg,fixed)
                for step in ([5,2.5] if device==4 else [5]):
                    modeled = np.array([length/1500,length/calibration,
                                        trip(eg,fixed,earlier,step),trip(eg,fixed,current,step)]).T
                    error = (modeled-sub[:,1,None])*1000
                    ok = np.isfinite(error).all(axis=1)
                    yield device,step,campaign,site,len(rows),len(target),ids,ok,error


def describe(storage):
    return np.mean([np.mean(list(s.values()),axis=0) for s in storage.values() if s],axis=0)


def fmt(mean):
    return ' '.join(f'{x:.6f}' for x in mean)


def run(path):
    sets = defaultdict(lambda:defaultdict(dict))
    counts = defaultdict(list)
    for device,step,cruise,site,size,total,ids,ok,err in cases(read(path)):
        label = f'{device}/{step}'
        loss = np.abs(err[ok])
        assert len(loss)>0
        counts[label].append(len(loss))
        score = loss.mean(axis=0)
        sets[label][cruise][site] = score
        print('visit',label,cruise,site,size,total,len(ids),sum(~ok),fmt(score),
              'over1ms',*(loss>1).sum(axis=0))
        diff = loss[:,3]-loss[:,2]
        for i in (diff.argmax(),diff.argmin()):
            print('example',label,cruise,site,ids[ok][i]+1,fmt(err[ok][i]))
    for label,tests in sets.items():
        print('support',label,len(tests),len(counts[label]),min(counts[label]),sum(counts[label]))
        print('mean',label,fmt(describe(tests)))
        for cruise,sites in tests.items():
            print('cruise',label,cruise,fmt(describe({cruise:sites})))
            remaining = {c:s for c,s in tests.items() if c!=cruise}
            v = describe(remaining)
            print('gain after dropping',label,cruise,fmt(v[:-1]-v[-1]))
        for site in ('G21','G22','G23'):
            remaining = {c:{k:v for k,v in s.items() if k!=site} for c,s in tests.items()}
            v = describe(remaining)
            print('gain after dropping',label,site,fmt(v[:-1]-v[-1]))


if __name__=='__main__':
    run(Path(sys.argv[1]))
