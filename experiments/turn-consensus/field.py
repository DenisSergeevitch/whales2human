"""Coherent reconciliation versus settling overlapping windows separately."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import runpy
import sys

lib=runpy.run_path(str(Path(__file__).with_name('consensus.py')))
blocks,issues,repair,joint,raw,combine,plus,counts,as_text = [lib[k] for k in (
    'blocks','issues','repair','joint','raw','combine','plus','counts','as_text')]


def update(table,date,scores,n):
    prev,pts=table.get(date,(0,{(0,0)}))
    table[date]=prev+n,plus(pts,scores)


def show_ambiguity(links,options,signs):
    for j in signs:
        types=set()
        for paths in options:
            for u,v,w in product(*paths[j-2:j+1]):
                types.add('A'+('A' if v==u else 'B')+
                          ('A' if u==w else 'B' if w==v or u==v else 'C'))
        if len(types)>1:
            print('case',links[j-2:j+1],'sign',signs[j],'possible',*sorted(types))
            return


def calculate(pop,label='primary',restrict=False,omit=None,verbose=False,**eligibility):
    dates,rawA,rawB={},{},{}
    all_counts=Counter()
    expense=Counter()
    for key,links,a,b,windows in pop:
        left=[x for x,y in links]
        if omit in left:
            continue
        date=key[0][:5]
        cost,options=repair(a,b,restrict)
        signs=issues(windows,**eligibility)
        scores=joint(options,signs)
        n=len(signs)
        update(dates,date,scores,n)
        update(rawA,date,{raw(a,signs)[:2]},n)
        update(rawB,date,{raw(b,signs)[:2]},n)
        expense[date]+=cost
        if verbose:
            limits=counts(options,signs)
            for i,x in enumerate(limits):
                all_counts[date,i]+=x
            print('block',links[0][0],links[0][1],'size',len(a),'edits',cost,
                  'maps',len(options),'windows',n,'bounds',*limits,'points',len(scores))
            if 2092 in left or 2173 in left:
                print('target',links[0],'gain',as_text(combine({date:(n,scores)})),
                      'raw',raw(a,signs),raw(b,signs))
                print('joint',*sorted(scores))
                show_ambiguity(links,options,signs)

    if verbose:
        for d,(n,pts) in sorted(dates.items()):
            print(d,'windows',n,'edits',expense[d],'bounds',
                  *(all_counts[d,i] for i in range(6)),'gain',as_text(combine({d:(n,pts)})),
                  'raw',*rawA[d][1],*rawB[d][1])
            print(d,'attainable',len(pts),*sorted(pts))
            print('drop',d,as_text(combine({k:v for k,v in dates.items() if k!=d})))
        print('all bounds',*(sum(all_counts[d,i] for d in dates) for i in range(6)))
        for view,table in [('left',rawA),('right',rawB)]:
            print(view,'equal',as_text(combine(table)),'pooled',as_text(combine(table,False)))
    values=combine(dates)
    print(label,'dates',sum(n>0 for n,_ in dates.values()),'windows',
          sum(n for n,_ in dates.values()),'edits',sum(expense.values()),
          'equal',as_text(values),'pooled',as_text(combine(dates,False)))
    return values


def run(folder):
    data=list(blocks(folder))
    baseline=calculate(data,verbose=True)
    calculate(data,'delay200',delay='0.2')
    calculate(data,'delay500',delay='0.5')
    calculate(data,'left',side=0)
    calculate(data,'right',side=1)
    calculate(data,'distinct_wearer_labels',restrict=True)
    for h in (1,2):
        calculate(list(blocks(folder,alternative=h)),f'pair{h}')
    calculate(data,'disjoint',disjoint=True)
    calculate(data,'reverse',reverse=True)
    for line in [2092,2173]:
        calculate(data,'without'+str(line),omit=line)
    shifts=[calculate(data,'rotation'+str(i),shift=i) for i in range(1,21)]
    print('primary strictly above',sum(baseline[0]>s[0] for s in shifts),'of 20')


if __name__=='__main__':
    run(Path(sys.argv[1]))
