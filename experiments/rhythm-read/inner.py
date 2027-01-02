"""Interior vote reference. Reuses stress.py's fixed setup and controls."""
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stress
from stress import t, steer, floor


def setup(pilot):
    stress.setup()
    if not pilot:
        floor.TEST = t.TEST = 29127922
        floor.SHIFTS = t.SHIFTS = 29127923


def task(job):
    mode, i = job
    x = t.build(mode,i,floor.TEST)[:30].astype(float)
    frames = []
    for mult in stress.FACTORS:
        a = x.copy()
        a[1:] += (mult-1)*(x[1]-x[0])
        b = x.astype('f')
        for s in [slice(0,1000), slice(3700,None)]:
            b[1:,:,s] = mult*x[1,:,s]+(1-mult)*x[0,:,s]
        assert np.array_equal(a.astype('f'), b)
        frames.append(b)
    raw = np.stack(frames)
    assert (raw[:,1:,:,:862] == raw[:,1:2,:,:862]).all()
    assert (raw[:,1:,:,3812:] == raw[:,1:2,:,3812:]).all()
    picks = steer.select(raw[:,:2].reshape(-1,4,4096)).reshape(3,2)
    picks = np.repeat(picks,[1,29],axis=1).ravel()
    y = steer.beam(raw.reshape(-1,4,4096),picks)
    v = np.zeros((len(y),4,4096))
    v[:,0,:t.M] = 2*y
    z = t.local(v)
    r = t.corr(y)
    e = r[:,t.T-7]+r[:,t.T+3200-7]
    top = np.sort(np.argsort(-e,kind='stable')[:,:3],axis=1)
    row = np.arange(len(y))[:,None]
    positions = t.T[top,None,None]+t.D-7
    over = t.maximum_filter1d(r,41,axis=1)[row[...,None,None],positions]
    win = over.max(axis=2)
    pick = (e[row,top]+win.sum(axis=2)).argmax(axis=1)
    norm = np.sqrt((y[:,:512]**2).mean(axis=1))*t.P_NORM
    ranked = np.sort(win[row.ravel(),pick],axis=1)/norm[:,None]
    middle = (ranked[:,1]+ranked[:,2])/4

    # Direct shift searches and sum-minus-min on unnormalized scores.
    sub = row[...,None,None,None]
    scan = r[sub, positions[...,None]+np.arange(-20,21)]
    best = scan.max(axis=(2,4))
    selected = (best.sum(2)+e[row,top]).argmax(1)
    peaks = best[row.ravel(),selected]
    check = (peaks.sum(1)-peaks.min(1))/(4*norm)
    assert np.max(abs(check-middle))<1.e-10
    assert np.max(abs(ranked[:,0]-z[:,2]))<1.e-10
    response = np.column_stack((z,e.max(1)/(4*norm),middle))
    assert np.isfinite(response).all()
    return response.reshape(3,30,6)


def summarize(data, cuts):
    g,h,l = cuts[3919,0], cuts[3799,3], cuts[799,3]
    modes = np.repeat(np.arange(4),1000)
    hard = np.isin(modes,[1,2])
    subsets = {'all': modes>=0,'difficult':hard, **{str(i):modes==i for i in range(4)}}
    print('gate H L', *(f"{v:.9f}" for v in (g,h,l)))
    print('factor control bg ends either | High Low Outer Inner bg/ends/either labels')
    print('family subset n switches | High Low Outer Inner each: both-correct',
          'first-only second-only neither wrong-pair mixed omitted')
    results = []
    for factor,z in zip(stress.FACTORS,data.transpose(1,0,2,3)):
        passed = z[...,0]>g
        floors = [h,l,np.clip(z[...,4],l,h),np.clip(z[...,5],l,h)]
        labels = [np.where(passed&(z[...,2]>q),z[...,1],-1) for q in floors]
        for rule in labels[2:]:
            assert np.all((labels[0]<0)|(rule==labels[0]))
            assert np.all((rule<0)|(labels[1]==rule))
        def controls(a):
            return [*a[:,:2].sum(0),a[:,:2].any(1).sum()]
        print(factor,'control',*controls(passed),*(v for a in labels for v in controls(a>=0)))
        for f,name in enumerate(t.FAMILY):
            ix=2+2*f
            switches=passed[:,ix]!=passed[:,ix+1]
            for key, keep in subsets.items():
                values=[]
                for a in labels:
                    pair = a[keep,ix:ix+2]
                    good = pair == [2*f,2*f+1]
                    u,v = (pair>=0).T
                    wrong = ((pair>=0)&~good).any(1)
                    mixed, missing = [(a[keep,j:j+6]>=0).sum() for j in (6+6*f,18+6*f)]
                    values.append([good.all(1).sum(), (u&~v).sum(), (~u&v).sum(),
                                   (~u&~v).sum(), wrong.sum(), mixed, missing])
                print(name,key,keep.sum(),switches[keep].sum(),*np.ravel(values))
                if key=='all':
                    omitted = np.array(values)[:,-1]
                elif key=='difficult':
                    hits = np.array(values)[:,0]
            tests=[]
            for j,tag in [(2,'Outer'),(3,'Inner')]:
                gain = hits[j]-hits[0]
                loss = hits[1]-hits[j]
                removed = omitted[1]-omitted[j]
                tests.append(gain>=20 and loss<=20 and removed>=240)
                print('test',factor,name,tag,'gain lost removed',gain,loss,removed,tests[-1])
            results.append(tests)
    outer, inner = np.all(results,axis=0)
    print("All checks: Outer",outer,"Inner",inner,"advantage",inner and not outer)


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in ([],['--pilot']):
        raise RuntimeError("Enable assertions. Optional --pilot reuses the stress panel")
    pilot = len(sys.argv)>1
    print("Reused development panel" if pilot else "New backgrounds")
    with Pool(2,initializer=setup,initargs=(pilot,)) as pool:
        cal = floor.panel(pool,floor.CAL,1000)
        data = np.array(pool.map(task,[(m,i) for m in range(4) for i in range(1000)],8))
    assert data.shape == (4000,3,30,6)
    summarize(data,np.sort(cal.max(axis=1),axis=0))
