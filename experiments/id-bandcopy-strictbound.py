"""One-cut recovery bounds for #3306. No audio or individual timestamps exported."""
from collections import Counter, defaultdict
from bisect import bisect_left
from itertools import combinations
import csv
from pathlib import Path
from hashlib import sha256
import subprocess
import numpy as np

here = Path(__file__).resolve().parent
name = 'id-centre-strictagree.py'
ref = 'df756b02454c8374e69d5b9a6292fbcef3889285:experiments/'+name
source = ((here/name).read_bytes() if (here/name).exists()
          else subprocess.check_output(['git','show',ref]))
if sha256(source).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Unexpected #3306 evaluator')
d = {}
exec(compile(source.decode().split('def audit(')[0],name,'exec'),d)
GAP = 52800


def components(t,keep):
    ix = np.array(sorted(keep),dtype=int)
    return [frozenset(v) for v in np.split(ix,np.flatnonzero(np.diff(t[ix])>GAP)+1) if len(v)]


def solve(t,truth,keep,prune):
    """Fixed group choices or optional deletion and subsequent regrouping."""
    cnt = Counter()
    seen = set()
    for parent in components(t,keep):
        weights = {k:v for k,v in truth.items() if k<=parent}
        seen.update(weights)
        if not weights:
            continue
        if not prune:
            best = weights.get(parent,0)
            for k,w in weights.items():
                if k==parent:
                    cnt['whole'] += w
                elif len(parent)<8:
                    cnt['small_parent'] += w
                elif len(k)<3:
                    cnt['small_target'] += w
                elif len(parent)-len(k)<3:
                    cnt['small_other'] += w
                else:
                    cnt['child'] += w
                    best = max(best,w+weights.get(parent-k,0))
            cnt['joint'] += best
            continue

        def connected(k):
            return bool(np.all(np.diff(t[sorted(k)])<=GAP))

        def offer(k,w):
            opts.append((int(t[max(k)]),int(t[min(k)]),w))

        opts = []
        assert max(parent)-min(parent)+1==len(parent)
        for k,w in weights.items():
            if connected(k):
                offer(k,w)
                cnt['whole'] += w
            elif len(k)<3:
                cnt['small_target'] += w
            elif len(parent)<8:
                cnt['small_parent'] += w
            elif len(parent)-len(k)<3:
                cnt['small_other'] += w
            else:
                cnt['child'] += w
                lo,hi = min(k),max(k)
                need = max(0,max(8,len(k)+3)-(hi-lo+1))
                for left in range(need+1):
                    a,b = lo-left,hi+need-left
                    if a>=min(parent) and b<=max(parent):
                        offer({a,b},w)
        for a,b in combinations(weights,2):
            if min(len(a),len(b))>=3 and len(a)+len(b)>=8 and a.isdisjoint(b) and connected(a|b):
                offer(a|b,weights[a]+weights[b])
        ends,dp = [],[0]
        for end,start,value in sorted(opts):
            j = bisect_left(ends,start-GAP)
            dp.append(max(dp[-1],value+dp[j]))
            ends.append(end)
        cnt['joint'] += dp[-1]
    cnt['cross'] = sum(v for k,v in truth.items() if k not in seen)
    cnt['individual'] = cnt['whole']+cnt['child']
    cnt['conflict'] = cnt['individual']-cnt['joint']
    assert cnt['conflict']>=0
    assert sum(cnt[k] for k in ('cross','small_parent','small_target','small_other','individual'))==sum(truth.values())
    return cnt


def check_small():
    """Independent enumeration of all retained subsets and arbitrary cuts."""
    rng = np.random.default_rng(3306)
    for _ in range(20):
        t = np.cumsum(rng.choice([13000,26400,40000,52800,52801],10,p=[.25,.25,.25,.2,.05]))
        w = Counter(frozenset(rng.choice(10,rng.integers(2,7),replace=False)) for _ in range(12))
        def brute(p):
            ans = w[p]
            if len(p)>=8:
                for size in range(3,len(p)//2+1):
                    for a in combinations(p,size):
                        ans = max(ans,w[frozenset(a)]+w[p.difference(a)])
            return ans
        best = 0
        for mask in range(1024):
            keep = [i for i in range(10) if mask>>i & 1]
            score = sum(brute(p) for p in components(t,keep))
            best = max(best,score)
        for prune,expected in [(False,score),(True,best)]:
            assert solve(t,w,range(10),prune)['joint']==expected


def process(files,may):
    if may:
        x,fs = d['sf'].read(files['.flac'])
        assert fs==60000 and x.ndim==1
        z = d['resample_poly'](x,8,5)
    else:
        x,fs = d['sf'].read(files['.WAV'],always_2d=True)
        assert fs==96000
        z = np.ascontiguousarray(x[:,0])
    t = d['detect'](d['sosfiltfilt'](d['sos'],z),24,960)
    marks,rows = d['references'](files['.xls'],may)
    match = d['align'](t,marks)
    for unit,counts in [('listed',Counter(rows)),('distinct',Counter(set(rows)))]:
        w = Counter({frozenset(match[j] for j in v):n for v,n in counts.items() if v<=match.keys()})
        total = sum(counts.values())
        bounds = {}
        for mode,keep in [('fixed',range(len(t))),('matched',match.values()),('optimal',range(len(t)))]:
            c = solve(t,w,keep,mode=='optimal')
            c.update(files=1,rows=total,peaks=len(t),matched=len(match),covered=sum(w.values()),
                     missing=total-sum(w.values()),unreachable=total-c['individual'],shortfall=total-c['joint'])
            bounds[mode]=c['joint']
            yield unit,mode,c
        assert bounds['optimal']>=max(bounds.values())


check_small()
results = defaultdict(Counter)
for dataset in ('Remote','S04'):
    for label,files in d['inventory'](dataset):
        for unit,mode,c in process(files,dataset=='S04'):
            views = [label,'all']
            if dataset=='Remote' and not set(label.split('+')) & {'205','221','225'}:
                views.append('omit_March13')
            for panel in views:
                results[dataset,panel,unit,mode].update(c)
    c = results[dataset,'all','listed','fixed']
    assert (c['rows'],c['covered'],c['whole'],c['peaks'])==(
        (925,761,35,16340) if dataset=='Remote' else (758,619,6,24629))
    assert results[dataset,'all','distinct','fixed']['whole']==(33 if dataset=='Remote' else 6)
    print(dataset,c,flush=True)
cols = 'files rows peaks matched missing covered cross small_parent small_target small_other whole child individual conflict joint unreachable shortfall'.split()
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['dataset','panel','unit','mode',*cols])
    for key,c in sorted(results.items()):
        writer.writerow([*key,*[c[k] for k in cols]])
