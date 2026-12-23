"""Cross-receiver reciprocal matching with a removable candidate."""
import csv
from pathlib import Path
import sys
import numpy as np
import json
table = Path(__file__).with_name('id-mutual-distances.jsonl')
cached = '--cached' in sys.argv
if not cached:
    base,voice,lag,root = map(Path,sys.argv[1:5])
    sys.path[:0] = [str(base),str(voice)]
    import id_twoarrays as cross
    import id_crossvoice as study
    import adeon_listener as al
    import adeon_attribution as model
    study.cross,study.al,study.model = cross,al,model


def best(values,ratio):
    if len(values)<2:
        return None
    a,b = np.argsort(values)[:2]
    if values[a]>=values[b] or values[a]>ratio*values[b]:
        return None
    return a


def results(d,i,j,ratio=.8,reverse=True):
    def pick(pool):
        y = best(d[i,pool],ratio)
        if y is None:
            return None
        k = pool[y]
        if reverse and best(d[:,k],ratio)!=i:
            return None
        return k
    full = list(range(d.shape[1]))
    a = pick(full)
    full.remove(j)
    return [int(a is not None),int(a==j),int(pick(full) is not None)]


def thresholds(d,i,j):
    def ratio(v,k):
        other = np.delete(v,k).min()
        return v[k]/other if v[k]<other else np.inf
    def margins(pool):
        k = pool[d[i,pool].argmin()]
        return ratio(d[i,pool],pool.index(k)),ratio(d[:,k],i),int(k==j)
    pool = list(range(d.shape[1]))
    a,b,right = margins(pool)
    pool.remove(j)
    c,e,_ = margins(pool)
    return a,b,c,e,right


def bound(records):
    x,y,a,b,h = np.array(records).T
    grid = np.unique(np.r_[0.,1.,x,y,a,b])
    grid = grid[grid<=1]
    for common in (True,False):
        best_hits = best_calls = best_mask = 0
        for f in grid:
            for r in ([f] if common else grid):
                issued = (x<=f)&(y<=r)
                good = int(h[issued].sum())
                masked = ((a<=f)&(b<=r)).sum()
                if good*10>=issued.sum()*9 and masked*20<=len(h) and good>best_hits:
                    best_hits,best_calls,best_mask = good,issued.sum(),masked
        print('common' if common else 'separate',len(h),best_hits,best_calls,best_mask)
    issued = (x<=.8)&(y<=.8)
    print('replay',issued.sum(),int(h[issued].sum()),((a<=.8)&(b<=.8)).sum())


def collect(pairs,cache,audio):
    for r,offset in pairs:
        left = cross.windows(cache,r['first'],0)
        right = cross.windows(cache,r['second'],offset)
        windows,x,y = [],{},{}
        for w,(a,b) in enumerate(zip(left,right)):
            l = {k:t[(t>=2)&(t<7)] for k,t in a.items() if ((t>=2)&(t<7)).sum()>=5}
            h = {k:t[t>=10] for k,t in b.items() if (t>=10).sum()>=3}
            links = study.linked(a,b)
            if len(h)<2 or not links:
                continue
            windows.append((w,list(l),list(h),links))
            x.update({(w,k):t+15*w for k,t in l.items()})
            y.update({(w,k):t+15*w+offset for k,t in h.items()})
        if not windows:
            continue
        xx = study.summarize(audio/r['first'],r['first_sha256'],x)
        yy = study.summarize(audio/r['second'],r['second_sha256'],y)
        for w,l,h,links in windows:
            def distance(f):
                a = np.stack([np.atleast_1d(xx[w,k][f]) for k in l])
                b = np.stack([np.atleast_1d(yy[w,k][f]) for k in h])
                d = np.sqrt(np.mean((a[:,None]-b)**2,axis=2))
                assert np.isfinite(d).all()
                return d
            spec,level,bg = map(distance,[0,1,4])
            yield dict(file=r['first'],window=w,left=list(map(int,l)),right=list(map(int,h)),
                       links=[(int(k),int(label),int(g)) for k,label,_,_,g in links],
                       distances=[d.tolist() for d in (spec,level,bg)])


def score(blocks):
    for record in blocks:
        r = {'first':record['file']}
        w,l,h = record['window'],record['left'],record['right']
        spec,level,bg = map(np.array,record['distances'])
        for key,label,guard in record['links']:
            i,j = l.index(key),h.index(label)
            if '--bounds' in sys.argv:
                if len(l)>=2 and len(h)>=3:
                    yield thresholds(spec,i,j)
                continue
            counts = [results(spec,i,j),results(spec,i,j,.8,False),
                      results(spec,i,j,1),results(level,i,j),results(bg,i,j),
                      results(spec,i,j,1,False)]
            yield (r['first'],w,key,label,len(l),len(h),int(guard),np.array(counts))


def report(label,data):
    if data:
        pairs = {(r[0],r[2],r[3]) for r in data}
        windows = {(r[0],r[1]) for r in data}
        print(label,len(data),len(windows),len(pairs),*np.sum([r[-1] for r in data],axis=0).flatten())
    else:
        print(label,0)


if cached:
    panels = [json.loads(l) for l in table.read_text().splitlines()]
else:
    with (lag/'id-lagtag-interior.csv').open() as f:
        extra = [(r,int(r['offset'])-51) for r in csv.DictReader(f)]
    panels = []
    for name,pairs,cache,audio in [('transfer',list(cross.selection(True)),'twoarrays','dual-audio'),
                                  ('interior',extra,'twoarrays-interior','dual-interior')]:
        for block in collect(pairs,root/cache,root/audio):
            panels.append(dict(panel=name,**block))
    if '--export' in sys.argv:
        table.write_text(''.join(json.dumps(block)+'\n' for block in panels))
for name,size in [('transfer',14),('interior',46)]:
    rows = list(score(b for b in panels if b['panel']==name))
    print(name,size,'pairs')
    if '--bounds' in sys.argv:
        bound(rows)
        continue
    print('file window x y early late guarded then calls hits masked per method')
    for r in rows:
        print(*r[:-1],*r[-1].flatten())
    print('queries windows unique-links then calls hits masked for mutual ratio reciprocal level earlier nearest')
    supported = [r for r in rows if r[4]>=2 and r[5]>=3]
    for title,data in [('all',rows),('twoLate',[r for r in rows if r[5]==2]),
                       ('supported',supported),('guarded',[r for r in supported if r[6]])]:
        report(title,data)
        for day in sorted({r[0].split('.')[1][:8] for r in data}):
            report(day,[r for r in data if r[0].split('.')[1][:8]==day])
