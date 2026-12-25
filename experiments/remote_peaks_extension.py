"""T-986. Within-call measurement audit of the additional T-993 CETI23 calls."""
from collections import Counter
from hashlib import sha256
from itertools import pairwise, permutations
from pathlib import Path
import sys

import xlrd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from remote_peaks import clips, train, compare
from remote_peaks_short import gaps, flags

HERE = Path(__file__).resolve().parent
KEYS = ('unique', 'both', 'tolerance', 'maxima')


def select(roots):
    def manifest(name, pin):
        p = HERE / (name+'.sha256')
        assert sha256(p.read_bytes()).hexdigest() == pin
        return {Path(f).name: h for h,f in map(str.split,p.read_text().splitlines())}
    pins = manifest('paired-opening',
                    'db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a')
    earlier = manifest('coda-sonar',
                       'b8602b645191ec6ba4e144e53002d84f91c0eab565dc659f308a61a7a120b3ce')
    rows, seen = [], []
    for f in sorted((s for s in pins if s.endswith('.xls')), key=lambda x:(x not in earlier,x)):
        p = next(d/f for d in roots if (d/f).is_file())
        assert sha256(p.read_bytes()).hexdigest()==pins[f]
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for i in range(sheet.nrows):
            times = [x for x in sheet.row_values(i) if x!='']
            if len(times)<7 or min(gaps(times[:7]))<=0:
                continue
            t = [round(1000*x) for x in times]
            assert all(abs(1000*y-x)<1e-5 for x,y in zip(t,times))
            z = gaps(t)
            if f not in earlier:
                assert not any(f!=prev and len(a)==len(z) and
                               max(abs(x-y) for x,y in zip(a,z))<2 for prev,a in seen)
                if f.startswith('CETI23'):
                    rows.append((None,p.stem,i+1,[96*x for x in t[:7]]))
            seen.append((f,z))
    assert len(rows)==146 and len({r[1] for r in rows})==17
    return rows,pins


def describe(t):
    if not t:
        return None
    g = gaps(t)
    a,b = g[:3],g[3:]
    costs = [sum(abs(x*sum(b)-y*sum(a)) for x,y in zip(u,b)) for u in permutations(a)]
    unique = costs.count(min(costs))==1
    # Independent assignment check via all integer length overlaps.
    mass = [sum(min(x*sum(b),y*sum(a)) for x,y in zip(a,u)) for u in permutations(b)]
    assert unique==(mass.count(max(mass))==1)
    v,w,s = compare(t)
    return (int(unique), *map(int,flags(b)), v[1], int(v[1]!=w[1]), s[1])


def summary(rows, detector, clean):
    panel = [(name,s,None if clean and shifted else v[detector])
             for name,s,v,shifted in rows]
    paired = [(s,v) for _,s,v in panel if v]
    print('panel',detector,clean,len(paired),'of',len(panel))
    for j,key in enumerate(KEYS):
        table = Counter((s[j],v[j]) for s,v in paired)
        changed = sum(a!=b for a,b in ((s[j],v[j]) for s,v in paired))
        print(key,dict(sorted(table.items())),changed,'changes')
    for j,label in [(4,'direct'),(5,'common')]:
        def bounds(skip=None):
            vals = [v for name,_,v in panel if name!=skip]
            scale = 96 if j==5 else 1
            return tuple(sum(v[j] if v else default*scale for v in vals) /
                         (scale*len(vals)) for default in (0,1))
        omits = [bounds(f) for f in sorted({f for f,_,_ in panel})]
        print(label, 'bounds',bounds(),'omit ranges',[(min(x),max(x)) for x in zip(*omits)])


def replay(roots, loader=clips):
    selected,pins = select(roots)
    rows = []
    for name in sorted({r[1] for r in selected}):
        batch = [r for r in selected if r[1]==name]
        root = next((d for d in roots if (d/(name+'.WAV')).is_file()),roots[0])
        windows = dict(loader(root,name,pins[name+'.WAV'],batch))
        for _,_,i,t in batch:
            sheet = describe(t)
            assert sheet[4:]==(0,0)
            v = [describe(train(windows,i,t,e,0)) for e in (0,1)]
            controls = [bool(train(windows,i,t,e,k)) for e in (0,1) for k in (-17,17)]
            rows.append((name,sheet,v,any(controls)))
            print('row',name,i,sheet,*v,controls)
    print('controls',sum(r[3] for r in rows))
    both = [(a,b) for _,_,(a,b),_ in rows if a and b]
    print('paired',len(both),'differences',
          [sum(a[j]!=b[j] for a,b in both) for j in range(6)])
    print('worksheet',Counter((s[0],s[1],s[2]) for _,s,_,_ in rows))
    for e in (0,1):
        for clean in (False,True):
            summary(rows,e,clean)
    return rows


if __name__=='__main__':
    replay(list(map(Path,sys.argv[1:])))
