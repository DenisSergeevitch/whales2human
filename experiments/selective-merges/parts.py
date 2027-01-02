"""Two voices at any relative offset. Dictionary donors are finite and reused."""
from bisect import bisect_left,bisect_right
from itertools import accumulate,combinations
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
import sys


spec = spec_from_file_location('catalog',Path(__file__).with_name('catalog.py'))
c = module_from_spec(spec)
spec.loader.exec_module(c)
FACTORS = [100,102,105,110,115,120]


def differences(times):
    return tuple(b-a for a,b in zip(times,times[1:]))


class Library:
    """For each requested rhythm retain only its best two distinct sources.

    At most one resource can be excluded by a fit on the other side.
    A second feasible resource then suffices for distinct donors.
    """
    def __init__(self,rows):
        self.rows = sorted(rows,key=lambda x:x.gaps[0])
        self.starts = [r.gaps[0] for r in self.rows]

    def match(self,seq,whole=False):
        n = len(seq)
        if not seq:
            return []
        best = {}
        lo = bisect_left(self.starts,(5*seq[0]+5)//6)
        hi = bisect_right(self.starts,6*seq[0]//5)
        for row in self.rows[lo:hi]:
            if len(row.gaps)<n or (whole and len(row.gaps)!=n):
                continue
            err = 100
            for x,y in zip(row.gaps,seq):
                larger,smaller = (x,y) if x>=y else (y,x)
                err = max(err,(100*larger+smaller-1)//smaller)
                if err>120:
                    break
            if err<=120:
                k = row.keys[0]
                best[k] = min(err,best.get(k,121))
        return sorted((e,k) for k,e in best.items())[:2]


def two_parts(target,donors,whole=False):
    if whole and len(target.gaps)!=6:
        return None
    marks = list(accumulate(target.gaps[:6],initial=0))
    best = 121
    for extra in range(1,5):
        for chosen in combinations(range(1,7),extra):
            a = differences([0]+[marks[i] for i in chosen])
            b = differences([marks[j] for j in range(1,7) if j not in chosen])
            # Start with the side having more gaps.
            if len(a)<len(b):
                a,b = b,a
            first = donors.match(a,whole)
            if not first or first[0][0]>=best:
                continue
            second = donors.match(b,whole)
            for x,i in first:
                for y,j in second:
                    if i!=j:
                        best=min(best,max(x,y))
            if best==100:
                return best
    return best


def minimum(items):
    return items[0][0] if items else 121


def fit(rows,targets):
    out=[]
    for d in sorted({r.day for r in targets}):
        other = [r for r in rows if r.day!=d]
        donors = Library([r for r in other if r.material()])
        reference = Library(other)
        for r in targets:
            if r.day!=d:
                continue
            times = list(accumulate(r.gaps[:6],initial=0))
            one = minimum(reference.match(r.gaps[:6]))
            miss = min(minimum(donors.match(differences(times[:i]+times[i+1:]))) for i in range(7))
            out.append((d,two_parts(r,donors),two_parts(r,donors,True),miss,one))
    return out


def counts(values):
    z = [v for v in values if v is not None]
    return '/'.join(map(str,[len(z)]+[sum(v<=u for v in z) for u in FACTORS]))


def report(name,data,dates=False):
    print(name,'2 parts',counts(r[1] for r in data),
          'strict',counts(r[2] for r in data),'one unmodelled',counts(r[3] for r in data),
          'one rhythm',counts(r[4] for r in data))
    if dates:
        days = sorted({r[0] for r in data})
        rates = []
        by_day = []
        for d in days:
            z = [r[1] for r in data if r[0]==d]
            other = [r[1] for r in data if r[0]!=d]
            by_day.append(f'{sum(v<=105 for v in z)}/{len(z)}')
            if other:
                rates.append(sum(v<=105 for v in other)/len(other))
        print('2 parts at 1.05 by day in calendar order',
              ' '.join(v for d,v in sorted(zip(days,by_day),key=lambda p:c.DATES[p[0]])),
              'leave-one range %.6f %.6f'%(min(rates),max(rates)))


def main():
    print('Each column: total / 1 / 1.02 / 1.05 / 1.10 / 1.15 / 1.20')
    for key,rows,base,p,q in c.inputs(sys.argv[1:]):
        print(key)
        for omit in (None,c.AFFECTED):
            sample = [r for r in rows if r.day!=omit]
            print('omit affected date',bool(omit))
            seen = [r for r in base if r.day!=omit and not r.material()]
            report('sharp',fit(sample,[r for r in seen if r.sharp()]),True)
            report('mild',fit(sample,[r for r in seen if not r.sharp()]),True)
            if key=='dialogues':
                print('same merger controls as original')
                continue
            known = [r for r in p if r.day!=omit]
            report('controls',fit(sample,known))
            expected = [r for r in known if 2<=r.split<=5 and len(set(r.keys))==2]
            lib = Library([r for r in sample if r.material()])
            recovered = sum(two_parts(r,lib)==100 for r in expected)
            assert recovered==len(expected)
            print('within-library exact controls',recovered,'of',len(expected))


if __name__=='__main__':
    main()
