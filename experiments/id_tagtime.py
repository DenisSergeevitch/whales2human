"""Fixed shortlist, paired boundary comparison, exact multiset randomization."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from math import comb, prod
from pathlib import Path
import sys

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_tagprefix import annotations
from id_tagprefix_freeze import tag as load_grid,read


def write(key,rows):
    with (here/f'id-tagtime-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def scores(tag,worksheet,prefix):
    grid = load_grid(tag)
    marks,flags = annotations(worksheet,grid)
    audio = {(r['channel'],r['second']):r for r in grid}
    offers = {(r['channel'],r['second'],r['method']):r for r in read(prefix,
        'bc18fc0cea6a049bf685f50ecedd097fe023d3368d4093c164f15e5a99e6d1d1') if r['omit']=='none'}
    for key,r in audio.items():
        k = int(r['gap'])
        if not 2<=k<=11:
            continue
        second = int(key[1])
        t = marks[second]
        roles = flags.get(second,['?']*len(t))
        pattern = ''
        for p in map(int,r['picks'].split()):
            d = [abs(v-p) for v in t]
            pattern += roles[d.index(min(d))] if min(d)<=240 and d.count(min(d))==1 else '?'
        hit = {f'b{b}':int(pattern[:2]+pattern[b:b+2] in ('0011','1100')) for b in range(2,12)}
        for name,b in [('boundary',k),('leading',2),('extremes',11)]:
            old = offers[key+(name,)]
            assert old['pattern']==pattern[:2]+pattern[b:b+2]
            assert hit['b'+str(b)]==(old['label']=='exact')
        yield dict(channel=key[0],second=key[1],cluster=r['cluster'],k=k,
                   chosen=int(offers[key+('boundary',)]['keep']),
                   leading_chosen=int(offers[key+('leading',)]['keep']),
                   observed=hit[f'b{k}'],pattern=pattern,**hit)


def distribution(rows):
    # All distinct assignments of a multiset are equiprobable.
    keys = sorted({r['k'] for r in rows})
    counts = tuple(sum(r['k']==k for r in rows) for k in keys)

    @lru_cache(None)
    def visit(left):
        i = len(rows)-sum(left)
        if i==len(rows):
            return Counter({0:1})
        out = Counter()
        for j,k in enumerate(keys):
            if left[j]:
                child = left[:j]+(left[j]-1,)+left[j+1:]
                bonus = rows[i][f'b{k}']
                for s,n in visit(child).items():
                    out[s+bonus]+=n
        return out

    result = visit(counts)
    assert sum(result.values())==prod(comb(sum(counts[i:]),v) for i,v in enumerate(counts))
    return result


def conditional(c,group,rows):
    pools = defaultdict(list)
    for r in rows:
        pools[r['cluster']].append(r)
    hist = Counter({0:1})
    check = 0
    flexible = 0
    for sub in pools.values():
        add = distribution(sub)
        check += sum(r[f"b{a['k']}"] for r in sub for a in sub)/len(sub)
        if len({r['k'] for r in sub})>1:
            flexible += len(sub)
        new = Counter()
        for i,n in hist.items():
            for j,m in add.items():
                new[i+j]+=n*m
        hist = new
    n = sum(hist.values())
    observed = sum(r['observed'] for r in rows)
    mean = sum(i*v for i,v in hist.items())/n
    assert abs(mean-check)<1e-10
    tail = sum(v for i,v in hist.items() if i>=observed)
    print(c,group,'n',len(rows),'flexible',flexible,'observed',observed,'mean',mean,'tail',tail,n,tail/n)
    return [dict(channel=c,group=group,hits=i,assignments=v,total=n) for i,v in sorted(hist.items())]


def compare(c,label,rows):
    a = sum(r['observed'] for r in rows)
    b = sum(r['b2'] for r in rows)
    grid = sum(r[f'b{i}'] for r in rows for i in range(2,12))
    both = sum(r['observed']*r['b2'] for r in rows)
    return dict(channel=c,group=label,n=len(rows),observed=a,leading=b,mean10=grid/10,
                mean9=(grid-a)/9,wins=a-both,losses=b-both,both=both,neither=len(rows)-a-b+both)


def run(rows):
    summaries,hist = [],[]
    for c in ('1','2'):
        all_rows = [r for r in rows if r['channel']==c]
        chosen = [r for r in all_rows if r['chosen']]
        leading = [r for r in all_rows if r['leading_chosen']]
        assert len(all_rows)==133 and len(chosen)==len(leading)==20
        print(c,'uniform expected boundary, leading, all b',
              *(20*compare(c,'all',all_rows)[k]/133 for k in ('observed','leading','mean10')))
        groups = dict(selected=chosen,leading_list=leading,k2=[r for r in chosen if r['k']==2],
                      later=[r for r in chosen if r['k']>2])
        for cluster in sorted({r['cluster'] for r in all_rows}):
            groups['cluster'+cluster] = [r for r in chosen if r['cluster']==cluster]
            groups['omit'+cluster] = [r for r in chosen if r['cluster']!=cluster]
        for label,sub in groups.items():
            summaries.append(compare(c,label,sub))
            if label in ('selected','later'):
                hist.extend(conditional(c,label,sub))
    write('summary',summaries)
    write('permutations',hist)


if __name__=='__main__':
    rows = list(scores(*map(Path,sys.argv[1:])))
    write('scores',rows)
    run(rows)
