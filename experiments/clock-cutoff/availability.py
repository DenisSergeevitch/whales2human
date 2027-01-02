"""Clock disagreement integrated over A's track-time. No B or outcome used."""
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
import argparse
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from model import fitted, prefix, reader
from run import cached


def state(clock, t):
    if not len(clock.trigger):
        return np.zeros(len(t),bool),np.zeros(len(t)),np.ones(len(t))
    j = clock.trigger.searchsorted(t,side='right')-1
    anchor, length = clock.anchor[j], clock.period[j]
    ok = (j>=0) & (t-anchor<length)
    return ok,np.where(ok,anchor,0.),np.where(ok,length,1.)


def pieces(full, past):
    start, stop = past.trigger[0], past.trigger[-1]
    points = np.unique(np.r_[full.trigger,past.trigger,
                             full.anchor+full.period,past.anchor+past.period])
    points = points[(points>=start)&(points<=stop)]
    dt = np.diff(points)
    t = points[:-1]+dt*.5
    one, a, r = state(full,t)
    two, b, s = state(past,t)
    same = (abs(a-b)<=1e-6) & (abs(r-s)<=1e-6)
    both = one & two
    categories = (~(one|two),one & ~two,~one & two,both & same,both & ~same)
    area = np.array([dt[q].sum() for q in categories])
    np.testing.assert_allclose(area.sum(),stop-start,rtol=1e-12,atol=1e-10)
    x = 2*np.pi*((t-a)/r-(t-b)/s)
    different = 1-np.cos(x)*np.sinc(dt*(1/r-1/s))
    loss = np.where(both,different,np.where(one|two,.5,0.))
    return np.r_[area,np.dot(dt,loss)]


def check_integrals():
    h = SimpleNamespace(**run_path(str(reader().checked_parent())))
    for t in ([0.,.5,1.,1.5,2.,2.5,3.,3.5,4.,4.4,4.5,5.,5.5,6.],
              [0.,.5,1.,1.5,2.,2.5,3.,3.5,4.,5.1,5.6,6.,6.5],
              [0.,1.,2.,3.,3.25,3.5,3.75,5.], [0.,.2,1.4,1.5]):
        a = h.Whale(np.array(t),np.zeros(len(t)),[])
        p = prefix(h,a.raw)
        grid = np.arange(.00005,t[-1],.0001)
        def phasor(c):
            ok,anchor,length = state(c,grid)
            return ok*np.exp(2j*np.pi*(grid-anchor)/length)
        for name in ('completed','beats','kept','marks'):
            f = fitted(a,name)
            test = pieces(f,p)
            direct = .5*np.mean(abs(phasor(f)-phasor(p))**2)*t[-1]
            assert abs(test[-1]-direct)<.0005
    print('16 direct grid comparisons agree')


def report(title, group):
    print(title, 'seconds', round(group[:5].sum(),3))
    part = group/group[:5].sum()
    print('neither, full only, prefix only, both same, both different, any difference (%), rms',
          *(f'{x*100:.4f}' for x in (*part[:5],part[1]+part[2]+part[4])),
          f'{np.sqrt(part[-1]):.6f}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,nargs='?')
    p.add_argument('--cache',type=Path)
    args = p.parse_args()
    check_integrals()
    if args.folder is None:
        return
    if args.cache:
        args.cache.mkdir(exist_ok=True,parents=True)
    h,sample = reader().inputs(args.folder)
    data = defaultdict(lambda: np.zeros(6))
    for deployment,recording,tracks in sample:
        for a in tracks.values():
            past = cached(h,a.raw,args.cache)
            for name in ('kept','beats','marks','completed'):
                data[name,deployment,recording[:8]] += pieces(fitted(a,name),past)
    for name in ('kept','beats','marks','completed'):
        sites, dates = defaultdict(lambda: np.zeros(6)), defaultdict(lambda: np.zeros(6))
        for (model,station,day),v in data.items():
            if model == name:
                sites[station] += v
                dates[day] += v
        tot = sum(sites.values())
        report(name,tot)
        for site,v in sites.items():
            report(name+' '+site,v)
            report(name+' without '+site,tot-v)
        equal = np.mean([v/v[:5].sum() for v in dates.values()],axis=0)
        print(name,'equal weight over',len(dates),'days, difference % and rms',
              f'{100*(equal[1]+equal[2]+equal[4]):.4f} {np.sqrt(equal[5]):.6f}')


if __name__ == '__main__':
    main()
