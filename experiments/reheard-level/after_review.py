"""Post-score checks suggested by @crimeacs. Same joint samples in each arm."""
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from report import load,HERE,h,by_pair,few


def difference(row,p):
    return h(row,p+'listed')-h(row,p+'changed')


def main():
    data=load(HERE/'windows.csv')
    for r in [.5,1.]:
        for p,sign in [('up_',1),('down_',-1)]:
            both=[x for x in data if x['r']==r and x['status']=='admit'
                  and x[p+'listed'] is not None and x[p+'changed'] is not None]
            expected=lambda x: sign*(x[p+'listed']-x[p+'changed'])
            diff=lambda x: difference(x,p)
            wrong=sum(abs(diff(x)-expected(x))>1e-10 for x in both)
            side=sum(min(sign*(x[p+k]-x['pre']) for k in ('listed','changed'))>0 for x in both)
            print(r,p.strip('_'),'same expected side',side,'of',len(both),
                  'differences at 1e-10',wrong,'pair means',f'{few(both,diff):.6f}',f'{few(both,expected):.6f}')
            if r!=.5 or sign!=1:
                continue
            scores={i:mean(diff(x) for x in group) for i,group in by_pair(both).items()}
            high=sorted(scores,key=scores.get,reverse=True)[:4]
            print('pair median',f'{median(scores.values()):.6f}','top four',*high,
                  'share of sum',f'{sum(scores[i] for i in high)/sum(scores.values()):.6f}',
                  'other 20 mean',f'{mean(v for i,v in scores.items() if i not in high):.6f}')
            matched=[x for x in both if x['up_shared']>=4]
            all_d=few(matched,diff)
            shared=few(matched,lambda x: 10-(x['up_new_shared']-x['up_base_shared']))
            print('matched windows',len(matched),'shortfall, shared, remaining',
                  f'{all_d:.6f}',f'{shared:.6f}',f'{all_d-shared:.6f}')
            for key in [False,True]:
                group=[x for x in both if bool(x['up_entered'])==key]
                print('any new peak',key,'windows',len(group),'pairs',len(by_pair(group)),
                      'mean by window / by pair',f'{mean(map(diff,group)):.6f}',f'{few(group,diff):.6f}')


if __name__=='__main__':
    main()
