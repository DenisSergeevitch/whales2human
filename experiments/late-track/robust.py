"""Secondary checks on the artificial assignment. See checks.md for timing."""
from collections import Counter
import argparse
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import test as planned


def unit(angle):
    v=np.radians(angle)
    return np.column_stack((np.cos(v),np.sin(v),np.zeros(len(v))))


def noisy(module, i, period):
    rng=np.random.default_rng(394800+i)
    times=np.r_[np.arange(540)+.25,240.75+(np.arange(540)-240)*period,260.5+np.arange(6)]
    ids=np.repeat([0,1,2],[540,540,6])
    t=times+rng.uniform(-.015,.015,len(times))
    theta=np.array([0.,4.,2.])[ids]+rng.uniform(-.15,.15,len(times))
    idx=np.argsort(t)
    idx=idx[~((ids[idx]==0)&planned.pause(t[idx],5))]
    assert len(idx)==1081 and t[idx[0]]>0 and t[idx[-1]]<540
    vectors=unit(theta[idx])
    raw=np.column_stack((t[idx],np.full(len(idx),16.),vectors,
                         np.tile([-55.,0.,1.,3.,.8],(len(idx),1)))).astype('f4')
    cal={'T':np.eye(3),'up':np.array([0.,0.,1.]),'depth':500.}
    for mask in (ids[idx]!=2,np.ones(len(idx),bool)):
        d=raw[mask]
        tr=module.alone(module.listen.whales(d,cal,540))
        c=module.every_click('artificial',d,cal,tr)
        assert not c['echo'].any()
        yield planned.Scene(c['second'].astype(float),c['bearing'].astype(float),
                            c['whale'],ids[idx[mask]])


def check(s,a):
    v=s.vectors()
    pre=(s.t>=a-15)&(s.t<a)
    past=v[pre]
    near=past@past.T>planned.C3
    k=np.argmax(near.sum(1))
    if near[k].sum()<9:
        return None
    g=np.median(past[near[k]],axis=0)
    g/=np.linalg.norm(g)
    # The 6 degree suppression removes all candidates. Elevation is zero.
    if not np.all(past@g>planned.C6) or g[0]<np.cos(np.radians(1.)):
        return None
    inside=v@g>planned.C3
    def retained(mask):
        t=s.t[mask]
        return t[np.r_[True,np.diff(t)>.12]] if len(t) else t
    q=retained(pre&inside)
    dx=np.diff(q)
    local=np.array([np.median(dx[max(0,i-5):i+6]) for i in range(len(dx))])
    ok=dx[(local>.3)&(local<2)&(abs(dx/local-1)<.25)]
    if len(ok)<8:
        return None
    m=np.median(ok)
    wait=max(4.,3*m)
    if max(q[0]-(a-15),dx.max())>=wait or a-q[-1]>2*m:
        return None
    before=s.labels[pre&inside&(s.labels>=0)]
    def gap(mask):
        q=retained((s.t>=a-15)&(s.t<a+18)&mask)
        q=q[q.searchsorted(a)-1:]
        return int(np.any((q<=a+5)&(np.diff(q,append=a+18)>=wait)))
    after=s.t>=a
    follow=(s.labels==np.bincount(before).argmax()) if len(before) else np.zeros(len(v),bool)
    return planned.bits([gap(inside),gap(inside|(after&follow)),
                         gap(inside|(after&(v@g>planned.C10)))])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,help='optional isolated copy of both original methods')
    args=parser.parse_args()
    module=planned.tracker()
    ref=planned.reference(args.reference) if args.reference else None
    for period in [1.,.9995,1.0005]:
        counts=Counter()
        for i in range(100):
            old,new=noisy(module,i,period)
            left=old.t<258
            right=new.t<258
            assert np.array_equal(old.t[left],new.t[right]) and np.array_equal(old.b[left],new.b[right])
            flags=[[check(s,a) for a in planned.STARTS] for s in [old,new]]
            if ref is not None:
                for x,expected in zip((old,new),flags):
                    original=planned.original(x,ref,noisy=True)
                    if [planned.bits(row) for row in original]!=expected:
                        raise ValueError(('Check original methods',period,i))
            if any(None in f for f in flags):
                counts['not admitted']+=1
            elif any(f[1:]!=['000']*3 for f in flags):
                counts['earlier flag']+=1
            else:
                counts[flags[0][0]+' to '+flags[1][0]]+=1
        print('C period',period,'of 100',sorted(counts.items()),flush=True)

    full=planned.scene(module,q=0)
    quiet=planned.scene(module)
    keep=(full.owner!=0)|~planned.pause(full.t,5)
    track=planned.modal(full,240)
    remove=planned.pause(full.t,5)&((full.labels==track)|(full.vectors()[:,0]>planned.C3))
    for tag,s in [('rerun tracker',quiet),('keep labels',full.subset(keep)),
                  ('delete assigned track',full.subset(~remove))]:
        print(tag,'C lost',540-int((s.owner==1).sum()),'flags',check(s,240))

    # Same float32 measurements, different precision when evaluating the median.
    raw=unit(np.repeat([0.,4.,2.],[56,60,4])).astype('f4')
    u=raw.astype(float)
    single=(u/np.linalg.norm(u,axis=1)[:,None]).astype('f4')
    for v in [single,single.astype(float)]:
        g=np.median(v,axis=0)
        g/=np.linalg.norm(g)
        print(v.dtype,'centre',f'{np.degrees(np.arctan2(g[1],g[0])):.10f}',
              'dot minus threshold',f'{float(g[0])-np.cos(np.radians(3.)):+.10g}')


if __name__=='__main__':
    main()
