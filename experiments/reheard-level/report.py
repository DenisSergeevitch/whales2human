"""Replay the level comparison from the derived window results, without audio."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import csv
import numpy as np

HERE=Path(__file__).resolve().parent
ID = ('pair','recorder','recording')


def load(path):
    with (HERE/'clips.csv').open() as f:
        panel=list(csv.DictReader(f))
    expected={(*(r[k] for k in ID),a,g):int(r['marks']) for r in panel
              for a in [15,45,75,105] for g in [.5,1.]}
    with path.open() as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=528 or len(expected)!=528:
        raise ValueError('Incomplete design')
    for x in rows:
        key=(*(x[k] for k in ID),int(x['a']),float(x['r']))
        if expected.pop(key,None)!=int(x['marks']):
            raise ValueError(('Repeat or changed input',key))
        for k,v in list(x.items()):
            if k not in ('status',*ID):
                x[k]=float(v) if v else None
                if x[k] is not None and not np.isfinite(x[k]):
                    raise ValueError(key)
        if x['status']!='admit':
            if x['status'] not in ('catalogue','centre','train','baseline') or x['pre'] is not None:
                raise ValueError(key)
            continue
        if x['pre_n']<4 or x['pre'] is None or x['up_post_n']!=x['up_list_n']:
            raise ValueError(key)
        if x['up_post'] is not None and abs(x['up_listed']-x['up_post']-10)>1e-6:
            raise ValueError(key)
        for p in ('up_','down_'):
            for field,count in [('post','post_n'),('listed','list_n'),('changed','new_n'),
                                ('new_shared','shared'),('base_shared','shared')]:
                if (x[p+field] is not None)!=(x[p+count]>=4):
                    raise ValueError(key)
            if not (0<=x[p+'assigned']<=x[p+'entered']==x[p+'new_n']-x[p+'shared']):
                raise ValueError(key)
    return rows


def h(x, field):
    return abs(x[field]-x['pre'])


def by_pair(rows):
    pairs=defaultdict(list)
    for x in rows:
        pairs[int(x['pair'])].append(x)
    return dict(sorted(pairs.items()))


def avg(v):
    return np.mean(v) if len(v) else np.nan


def few(group, value):
    return avg([avg([value(x) for x in g]) for g in by_pair(group).values()])


def compare(admit, name, primary, complete, each=False):
    p=name+'_'
    both=[x for x in admit if x[p+'listed'] is not None and x[p+'changed'] is not None]
    same=[x for x in admit if x[p+'shared']>=4]
    def gap(x):
        return h(x,p+'listed')-h(x,p+'changed')
    def signed(x):
        return x[p+'changed']-x[p+'post']
    pairs=by_pair(both)
    means=np.array([avg([gap(x) for x in group]) for group in pairs.values()])
    sites=np.array([group[0]['recorder'][:3] for group in pairs.values()])
    d=avg(means)
    print(name,'availability neither / list only / sound only / both',
          *(sum((x[p+'listed'] is not None,x[p+'changed'] is not None)==state for x in admit)
            for state in [(0,0),(1,0),(0,1),(1,1)]))
    print('joint windows',len(both),'pairs',len(pairs),'sites',len(set(sites)),
          'mean absolute list / sound / D',
          *(f'{v:.6f}' for v in (few(both,lambda x:h(x,p+'listed')),
                                 few(both,lambda x:h(x,p+'changed')),d)))
    full=[x for x in admit if x[p+'post'] is not None and x[p+'changed'] is not None]
    print('sound minus unchanged post median',len(full),f'{few(full,signed):.6f}',
          'opposite sign',sum(signed(x)*(1 if name=='up' else -1)<0 for x in full))
    delta=few(same,lambda x:x[p+'new_shared']-x[p+'base_shared'])
    print('on four or more shared peaks',len(same),f'{delta:.6f}',
          'all peaks of these windows',f'{few(same,signed):.6f}')
    print('later detections unchanged / changed / shared / newly visible / matching source',
          *(int(sum(x[p+k] for x in admit)) for k in ['post_n','new_n','shared','entered','assigned']))
    if primary:
        print('contributing pairs with positive D',int((means>0).sum()))
        lo,hi=np.nan,np.nan
        if len(means):
            draws=np.random.default_rng(271226).integers(len(means),size=(19999,len(means)))
            lo,hi=np.percentile(means[draws].mean(axis=1),[2.5,97.5])
            print('pair interval',f'{lo:.6f} {hi:.6f}')
        drops=[avg(means[sites!=k]) for k in sorted(set(sites))]
        print('without one site',*(f'{k} {v:.6f}' for k,v in zip(sorted(set(sites)),drops)))
        if not complete or len(both)<30 or len(means)<12 or len(drops)<3:
            decision='insufficient'
        elif d>=1 and lo>0 and min(drops)>0:
            decision='material overstatement supported here'
        else:
            decision='material overstatement not supported'
        print('primary decision', decision)
        if len(both):
            for key,fn in [('smallest',min),('largest',max)]:
                x=fn(both,key=gap)
                print(key,'window',*(x[k] for k in (*ID,'a')),'pre / unchanged / list / sound / D',
                      *(f"{v:.3f}" for v in (x['pre'],x[p+'post'],x[p+'listed'],x[p+'changed'],gap(x))))
    if primary or each:
        print('pair site windows D')
        for (key,g),s,v in zip(pairs.items(),sites,means):
            print(key,s,len(g),f'{v:.6f}')


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('results',nargs='?',type=Path,default=HERE/'windows.csv')
    parser.add_argument('--each',action='store_true',help='show pairs for secondary contrasts too')
    args=parser.parse_args()
    rows=load(args.results)
    one=[x for x in rows if x['a']==15 and x['r']==.5]
    print('solo matched / total',int(sum(x['solo'] for x in one)),int(sum(x['marks'] for x in one)))
    complete=all(x['solo']==x['marks'] for x in rows)
    for r in [.5,1.]:
        group=[x for x in rows if x['r']==r]
        print('\nrelative amplitude',r,'windows',len(group),'screen',sorted(Counter(x['status'] for x in group).items()))
        admit=[x for x in group if x['status']=='admit']
        print('four or more post peaks in host alone',sum(x['host_n']>=4 for x in admit))
        if r==.5:
            print('with displaced gates',sum(x['late_n']>=4 for x in admit),
                  'with aligned gates',sum(x['up_new_n']>=4 for x in admit))
        for name in ['up','down']:
            compare(admit,name,r==.5 and name=='up',complete,args.each)


if __name__=='__main__':
    main()
