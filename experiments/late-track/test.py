"""A fully observed synthetic pause. Run the released tracker, no field data."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from typing import NamedTuple
import argparse
import csv
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
PINS={
    'experiments/adeon/far.py': '070fa0947aaea5deb3154bc426b4f7346e2402165b9ba9391884f2e68a7fbbbb',
    'experiments/adeon/lander.py': '0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643',
    'experiments/adeon/length.py': 'd07b28f638a0c620efc1300295e5c4f4060d056ad817b9bc19ce9fc5e9de2d3b',
    'experiments/adeon/pace.py': '0b985606cad7616b0875d2e9de42cc119d77b4f282969ff5e141c8945456e6fe',
    'experiments/adeon/neighbours.py': '966bba5b63922f28ebd411849e98bf831c70a456ca3e50e5d7078361d5bf4ea7',
    'experiments/whale-minutes/tables.py': '4cce52f2060615cc0f6b44bad254d3c102197155a387a150d67e6a97754ad2d2',
    'experiments/whale-minutes/listen.py': '7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153',
    'experiments/whale-minutes/place.py': '26512051a060b82e62a21d95d17a6043b81c65d2749059526a69545821f52507',
    'experiments/slow-listeners/slow.py': '884795cb61d1e70e53d9e325521dae14f9b5ed32e075393367b5b9d740e96bbe',
}
REFERENCE={
    'answer.py':'b8b68e446d4afed438b606af8eac06d5c7a563c3fbd44ad981c533100636eaec',
    'aside.py':'1c1428865de1dd8c87346918af579fdb83aad93725457f64c0ab05826c956d4b',
}
STARTS=(240,223,207,191)
C3,C6,C10=np.cos(np.radians([3.,6.,10.]))+1e-9


def verify(root, files):
    for name,h in files.items():
        if sha256((root/name).read_bytes()).hexdigest()!=h:
            raise ValueError('Check '+name)


def tracker():
    verify(HERE.parents[1],PINS)
    sys.path.insert(0,str(HERE.parent/'whale-minutes'))
    import tables
    return tables


def reference(path):
    verify(path,REFERENCE)
    return run_path(str(path/'aside.py'))


class Scene(NamedTuple):
    t: np.ndarray
    b: np.ndarray
    labels: np.ndarray
    owner: np.ndarray

    def subset(self, keep):
        return Scene(*(x[keep] for x in self))

    def vectors(self):
        angle=np.radians(self.b.astype(float))
        return np.column_stack((np.cos(angle),np.sin(angle),np.zeros(len(angle))))


def pause(t,q):
    on=STARTS[0]+2.125
    return (t>=on)&(t<=on+q)


def scene(module,d=4.,p=.75,q=5,n=6,verbose=False):
    """Owner 0 is B, 1 is C, 2 is the later source. Only 0 ever pauses."""
    t=np.r_[np.arange(540)+.25,np.arange(540)+p,STARTS[0]+20.5+np.arange(n)]
    owner=np.repeat([0,1,2],[540,540,n])
    take=np.argsort(t)
    if q:
        take=take[~((owner[take]==0)&pause(t[take],q))]
    t,owner=t[take],owner[take]
    u=np.radians(np.array([0,d,d/2])[owner])
    detections=np.column_stack((t,np.full(len(t),16.),np.cos(u),np.sin(u),
                                np.tile([0.,-55.,0.,1.,3.,.8],(len(t),1)))).astype('f4')
    cal={'T':np.eye(3),'up':np.array([0.,0.,1.]),'depth':500.}
    tracks=module.alone(module.listen.whales(detections,cal,540))
    clicks=module.every_click('synthetic',detections,cal,tracks)
    assert not clicks['echo'].any() and len(clicks['second'])==len(owner)
    assert np.all(clicks['loud']==16.) and np.all(clicks['height']==0.)
    if verbose:
        print('later marks',n,'B missed',q,'tracks',len(tracks))
        for j,(s,g,times) in enumerate(tracks):
            centres=np.degrees(np.arctan2(g[:,1],g[:,0]))
            print('  track',j,'seconds',f'{s[0]:.0f} to {s[-1]:.0f}',
                  'centres at 210, 240, 270, 300',
                  *(f'{centres[s==k][0]:.3f}' if k in s else '-' for k in (210,240,270,300)))
    return Scene(clicks['second'].astype(float),clicks['bearing'].astype(float),clicks['whale'],owner)


def modal(s,a):
    known=s.labels[(s.t>=a-15)&(s.t<a)&(s.labels>=0)&(s.vectors()[:,0]>C3)]
    return int(np.bincount(known).argmax()) if len(known) else None


def direct(s,a):
    """In this design the two equal pre trains tie, B is first, and C is within 6 degrees."""
    v=s.vectors()[:,0]
    before=(s.t>=a-15)&(s.t<a)
    counts=np.bincount(s.owner[before],minlength=3)
    assert counts.tolist()==[15,15,0] and s.owner[before][0]==0
    assert np.all(v[s.owner==1]>C6) and not np.any(v[s.owner==1]>C3)
    narrow=v>C3
    assert np.all(np.diff(s.t[before&narrow])==1.) and s.t[before&narrow][0]==a-14.75
    # Both trains have unit pace, B has 14 regular gaps. The reference is at 90 degrees.
    code=modal(s,a)
    track=narrow if code is None else narrow|((s.t>=a)&(s.labels==code))
    wide=narrow|((s.t>=a)&(v>C10))
    def gap(mask):
        q=s.t[(s.t>=a-15)&(s.t<a+18)&mask]
        q=q[np.r_[True,np.diff(q)>.12]]
        q=q[np.searchsorted(q,a)-1:]
        return int(np.any((q<=a+5)&(np.diff(q,append=a+18)>=4.)))
    return tuple(map(gap,[narrow,track,wide]))


def original(s,ref,*,noisy=False):
    """Optional comparison with the pinned #3198 methods under the time guard."""
    key='toy'
    z={'t/toy':s.t,'b/toy':s.b,'h/toy':np.zeros(len(s.t)),
       'l/toy':np.full(len(s.t),16.),'w/toy':s.labels}
    row=dict(out='',seconds=540,first=390,last=391,bearing=90.,height=0.)
    r=ref['A'].Recording('artificial',key,z,[row])
    r.whale=s.labels
    assert r.sealed
    out=[]
    for early,a in enumerate(STARTS):
        item,=r.look(390.,early)
        _,start,g,m,silence,*_=item
        assert start==a
        if noisy:
            assert g[0]>np.cos(np.radians(1.))
        else:
            assert g[0]>1-1e-12 and m==1.
        flags=tuple(int(ref['silence'](r,k,r.clicks,g,m,a,a+1)>0) for k in ('plan','track','wide'))
        assert flags[0]==int(silence>0)
        out.append(flags)
    return out


def observe(s,ref,label=None):
    flags=[direct(s,a) for a in STARTS]
    if ref is not None and original(s,ref)!=flags:
        raise ValueError('Published methods disagree')
    delta=flags[0]-np.mean(flags[1:],axis=0)
    kept=tuple(bool(delta[0]*v>0 and abs(v)>=abs(delta[0])*cut)
               for v,cut in zip(delta[1:],[.5,.25]))
    if ref is not None:
        x=dict(zip(('plan','track','wide'),delta))
        assert kept==tuple(bool(ref['stays'](x,k)) for k in ('track','wide'))
    if label:
        print(label, 'central and earlier',*(bits(row) for row in flags),
              'retained',bits(kept))
    return flags


def bits(values):
    return ''.join(str(int(x)) for x in values)


def example(module,ref):
    without=scene(module,n=0,verbose=True)
    late=scene(module,verbose=True)
    for s in (without,late):
        prior=s.t<STARTS[0]+18
        c=(s.owner==1)&pause(s.t,5)
        print('  pre label',modal(s,240),'C marks in B pause',c.sum(),
              'assigned to pre label',(s.labels[c]==modal(s,240)).sum())
        np.testing.assert_array_equal(s.t[prior],late.t[late.t<258])
        np.testing.assert_array_equal(s.b[prior],late.b[late.t<258])
    full=scene(module,q=0)
    known=late._replace(labels=late.owner)
    chosen=modal(full,240)
    in_sector=full.vectors()[:,0]>C3
    affect=in_sector if chosen is None else in_sector|(full.labels==chosen)
    lost=pause(full.t,5)&affect
    print('B, C, later marks deleted by assigned-track planting',
          *np.bincount(full.owner[lost],minlength=3))
    tests=[('B pause, no late marks',without,'110'),('B pause, late marks',late,'100'),
           ('continuous',full,'000'),('B pause, true IDs',known,'110'),
           ('assigned-track pause',full.subset(~lost),'111')]
    passed=True
    for name,s,expected in tests:
        f=observe(s,ref,name)
        passed &= list(map(bits,f))==[expected,'000','000','000']
    print('example', 'passed' if passed else 'failed')
    return passed


def grid(module,ref,save=None):
    counts=defaultdict(Counter)
    comparisons=Counter()
    for d in [3.2,3.6,4.,4.4,4.8,5.2,5.6]:
        for p in [.65,.75,.85]:
            for q in range(4,8):
                for n in range(q+3):
                    s=scene(module,d,p,q,n)
                    central,*early=map(bits,observe(s,ref))
                    counts[n-q][central]+=1
                    counts[n-q]['earlier']+=int(any(k!='000' for k in early))
                    if n==0:
                        zero=central
                    if n==q+1:
                        comparisons[zero,central]+=1
                    if save:
                        save.writerow([d,p,q,n,central,*early])
    print('n minus q / central flag triples / any earlier gap')
    for k,c in sorted(counts.items()):
        print(k,*(f'{key}={v}' for key,v in sorted(c.items())))
    print('zero to q+1',sorted(comparisons.items()))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,help='optional isolated reviewed copy of answer.py and aside.py')
    p.add_argument('--rows',type=Path,help='optional new CSV of artificial results')
    p.add_argument('--example',action='store_true',help='only the primary example')
    args=p.parse_args()
    module=tracker()
    ref=reference(args.reference) if args.reference else None
    passed=example(module,ref)
    if not args.example:
        if args.rows:
            with args.rows.open('x',newline='') as f:
                writer=csv.writer(f,lineterminator='\n')
                writer.writerow('d p q n central early1 early2 early3'.split())
                grid(module,ref,writer)
        else:
            grid(module,ref)
    if not passed:
        raise SystemExit('Check the reported failure')


if __name__=='__main__':
    main()
