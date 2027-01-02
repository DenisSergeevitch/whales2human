"""Numerical sensitivity of the pre-specified primary panel. See precision.md."""
from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
import csv
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from published import parent_positions
from run import reader, fitted, cached, caps, paired_rows, score, thin, omit
from summary import COLUMNS, QUESTIONS, COUNTS, load

SEEDS=range(381200,381328,16)
PAIR=('kept','prefix')


def repeat(folder, cache):
    tool=reader()
    h,raw=tool.inputs(folder)
    parent_positions(h,raw,tool)
    r=[(site,name,{np.int64(k):b for k,b in w.items()}) for site,name,w in raw]
    rho,caps_by_mode=h.hang(r),caps()
    if cache:
        cache.mkdir(exist_ok=True,parents=True)
    whales=[b for _,_,w in r for b in w.values()]
    clocks=dict(kept={a:fitted(a,'kept') for a in whales},
                prefix={a:cached(h,a.raw,cache) for a in whales})
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(COLUMNS)
    for seed in SEEDS:
        rng=np.random.default_rng(seed)
        donors=h.strangers(r,rng)
        for who,quota in caps_by_mode.items():
            full,indices={},{}
            for mode in PAIR:
                rows=paired_rows(h,r,rho,donors,deepcopy(rng),who,clocks[mode],2.2)
                full[mode]=score(h,rows,seed)[:2]
                small=thin(r,rows,seed,quota)
                indices[mode]={q[:4]:q for q in small}
                if len(indices[mode])!=len(small):
                    raise ValueError('Repeated key')
            common=[k for k in indices['kept'] if k in indices['prefix']]
            for mode in PAIR:
                index=indices[mode]
                small=list(index.values())
                same=score(h,[index[k] for k in common],seed)[:2]
                rest=score(h,omit(r,small,h),seed)[:2]
                row=[seed,who,mode,2.2,*full[mode],*score(h,small,seed),*same,*rest]
                out.writerow([f'{x:.9f}' if isinstance(x,float) else x for x in row])
                sys.stdout.flush()


def summarize(current, canonical):
    with current.open() as f:
        main=load(f)
    with canonical.open() as f:
        rows=csv.DictReader(f)
        if rows.fieldnames!=COLUMNS:
            raise ValueError('Check numerical sensitivity header')
        observed={}
        for row in rows:
            k=(int(row['seed']),row['who'],float(row['ms']),row['clock'])
            if k in observed:
                raise ValueError(k)
            observed[k]={c:(int(row[c]) if c in COUNTS else float(row[c])) for c in COLUMNS[4:]}
            if not np.isfinite(list(observed[k].values())).all():
                raise ValueError(k)
    keys={(s,w,2.2,m) for s in SEEDS for w in QUESTIONS for m in PAIR}
    if keys!=set(observed):
        raise ValueError('Check the 32 rows')
    print('Original reader versus parent positions, 2.2 ms, 8 matched seeds')
    for who,(_,limit,_) in QUESTIONS.items():
        def changes(mode,col):
            return np.array([observed[s,who,2.2,mode][col]-main[s,who,2.2,mode][col] for s in SEEDS])
        for mode in PAIR:
            print(who,mode,'different counts (raw / capped / common / omission)',
                  *(np.count_nonzero(changes(mode,k)) for k in ('raw_n','n','common_n','drop_n')))
            different=0
            for s in SEEDS:
                key=(s,who,2.2,mode)
                different+=main[key]['low']!=(float(f"{observed[key]['E']:.6f}")<=limit)
            print('changed low decisions',different,'max absolute score changes',
                  *(f'{abs(changes(mode,k)).max():.9f}' for k in ('raw_E','E','common_E','drop_E')))
        shift=changes('prefix','E')-changes('kept','E')
        print(who,'P minus K change in seed order',*(f'{v:.9f}' for v in shift))
        print('mean change',f'{shift.mean():.9f}')


if __name__=='__main__':
    root=Path(__file__).resolve().parent
    p=ArgumentParser(description=__doc__)
    p.add_argument('--tables',type=Path,help='switch to the input-level check')
    p.add_argument('--cache',type=Path)
    p.add_argument('--original',type=Path,default=root/'survey.csv')
    p.add_argument('--input',type=Path,default=root/'roundoff.csv')
    a=p.parse_args()
    if a.tables:
        repeat(a.tables,a.cache)
    else:
        summarize(a.original,a.input)
