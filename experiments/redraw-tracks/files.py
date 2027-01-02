"""Post-review census within sampled files. No extra sound. See file-plan.md."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from csv import DictWriter
from fractions import Fraction
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from result import upper,changed
from screen import HERE,key,read,sample


def capacity_bound(remaining,cost):
    """Maximum original losses in whole unsampled files fitting this many positions."""
    if cost<0:
        raise ValueError('Bad capacity')
    best=[0]*(cost+1)
    for (m,l),number in remaining.items():
        if not 0<=l<=m:
            raise ValueError('Bad file count')
        if l:
            for _ in range(number):
                for k in range(cost,m-1,-1):
                    best[k]=max(best[k],l+best[k-m])
    return best[-1]


def produce(args):
    import duckdb
    import numpy as np
    from refit import tracker,trial,reread
    from screen import pinned
    pinned(args.tables)
    tables=tracker()
    cases=read(args.cases)
    draw=read(HERE/'draw.csv')
    if (len(cases)!=5370 or len({key(x) for x in cases})!=len(cases)
            or sum(int(r['h']) for r in cases)!=4347 or sample(cases)!=draw):
        raise ValueError('Rebuild original screening and sample first')
    by_file=defaultdict(list)
    for r in cases:
        if int(r['candidate']):
            by_file[key(r)[:2]].append(r)
    sizes={k:(len(v),sum(int(t['lost']) for t in v)) for k,v in by_file.items()}
    original={key(r):r for r in read(HERE/'refits.csv')}
    selected=Counter(key(r)[:2] for r in draw)
    if set(original)!={key(r) for r in draw}:
        raise ValueError('Missing primary row')
    rows=[]
    with duckdb.connect(config={'threads':1,'memory_limit':'128MB'}) as db:
        for (station,name),draws in selected.items():
            group=by_file[station,name]
            with np.load(args.work/(station+'-'+name+'.npz'),allow_pickle=False) as f:
                d,seconds=f['d'],int(f['seconds'])
            status,info=reread(tables,db,args.tables,group[0],d,seconds)
            if status!='ok':
                raise ValueError((name,status))
            add=reverse=0
            for r in group:
                res=trial(tables,d,seconds,info,r)
                k=key(r)
                if res['status']!='ok':
                    raise ValueError((k,res['status']))
                if k in original and any(str(value)!=original[k][q] for q,value in res.items()):
                    raise ValueError(('Different result for drawn case',k))
                old=changed(res['before'],res['fixed'])
                new=changed(res['before'],res['new'])
                add+=int(new>old)
                reverse+=int(new<old)
            m,loss=sizes[station,name]
            rows.append(dict(station=station,recording=name,draws=draws,
                             candidates=m,frozen_losses=loss,added=add,reversed=reverse))
    with (args.output/'file-results.csv').open('x',newline='') as f:
        w=DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    with (args.output/'file-counts.csv').open('x',newline='') as f:
        w=DictWriter(f,fieldnames=['candidates','frozen_losses','files'],lineterminator='\n')
        w.writeheader()
        for (m,l),v in sorted(Counter(sizes.values()).items()):
            w.writerow(dict(candidates=m,frozen_losses=l,files=v))


def show(folder):
    sizes=Counter({(int(x['candidates']),int(x['frozen_losses'])):int(x['files'])
                   for x in read(folder/'file-counts.csv')})
    total=sum(m*v for (m,l),v in sizes.items())
    base=sum(l*v for (m,l),v in sizes.items())
    original=read(HERE/'refits.csv')
    sample_counts=Counter(key(r)[:2] for r in original)
    if (total,base,len(original),len(sample_counts))!=(1890,389,48,46):
        raise ValueError('Check sample counts')
    rows=read(folder/'file-results.csv')
    if len(rows)!=46 or {(r['station'],r['recording']):int(r['draws']) for r in rows}!=sample_counts:
        raise ValueError('Check file keys')
    n=len(original)
    counts=Counter()
    exp=Counter()
    largest=Counter()
    for x in rows:
        m,l,a,b,j=[int(x[k]) for k in ('candidates','frozen_losses','added','reversed','draws')]
        if min(a,b)<0 or b>l or a>m-l or m<j or sizes[m,l]<=0:
            raise ValueError(x)
        sizes[m,l]-=1
        counts.update(candidates=m,loss=l,added=a,reversed=b,positive=int(b>0),
                      observed_cost=m*int(b>0),hits=j*int(b>0))
        prob=1-Fraction(comb(total-m,n),comb(total,n))
        for name,value in [('added',a),('reversed',b)]:
            contribution=value/prob
            exp[name]+=contribution
            largest[name]=max(largest[name],contribution)
    extra=counts.copy()
    for x in original:
        a,b=changed(x['before'],x['fixed']),changed(x['before'],x['new'])
        extra.subtract(dict(candidates=1,loss=a,added=int(b>a),reversed=int(b<a)))
    for label,c in [('all within sampled files',counts),('additional only',extra)]:
        print(label,'candidates',c['candidates'],'old losses',c['loss'])
        print('retain to retain / to loss / loss to retained / to loss',
              c['candidates']-c['loss']-c['added'],c['added'],c['reversed'],c['loss']-c['reversed'])
    for name in ('added','reversed'):
        print(name,'expanded count and largest contribution',
              f"{float(exp[name]):.4f}",f"{float(largest[name]):.4f}")
    print('expanded loss count',f"{float(base+exp['added']-exp['reversed']):.4f}")
    k=upper(total,n,counts['hits'])
    budget=k-counts['observed_cost']
    more=capacity_bound(sizes,budget)
    print('positive files, original draws there, upper K, remaining capacity',
          counts['positive'],counts['hits'],k,budget)
    sampled_losses=counts['loss']-extra['loss']
    sampled_reversals=counts['reversed']-extra['reversed']
    print('upper reversal count using file exposure',more+counts['reversed'],
          'conditional case bound',upper(base,sampled_losses,sampled_reversals))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=HERE,help='directory containing the two file summaries')
    p.add_argument('--cases',type=Path,help='full local CSV saved by screen.py')
    p.add_argument('--tables',type=Path)
    p.add_argument('--work',type=Path)
    args=p.parse_args()
    if any([args.cases,args.tables,args.work]):
        if not all([args.cases,args.tables,args.work]):
            p.error('Supply --cases --tables and --work together')
        produce(args)
    show(args.output)
