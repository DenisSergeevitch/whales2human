"""Build every linked block and its prospective inputs for an offline audit."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, getcontext
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import sys

getcontext().prec = 55
pins = {'s19a.csv':'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'pairs.csv':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'}


def blocks(folder, report=False, alternative=0):
    def read(file):
        path = folder/file
        if sha256(path.read_bytes()).hexdigest()!=pins[file]:
            raise ValueError('Check version of '+file)
        with path.open(newline='') as f:
            return list(csv.DictReader(f))

    rows = dict(enumerate(read('s19a.csv'),2))
    pairs = defaultdict(list)
    for r in read('pairs.csv'):
        if r['table']=='S19A':
            left,right = int(r['line']),int(r['other_line'])
            names = r['tag'],r['other_tag']
            assert (rows[left]['Tag'],rows[right]['Tag'])==names
            assert names[0][:5]==names[1][:5]
            pairs[names].append((left,right))
    assert sum(map(len,pairs.values()))==461
    unique = {}
    for tags,links in pairs.items():
        degree = Counter(x for pair in links for x in pair)
        unique[tags] = [p for p in links if all(degree[x]==1 for x in p)]
    selected = []
    for date,options in groupby(sorted(pairs),key=lambda k:k[0][:5]):
        order = sorted(options,key=lambda k:(-len(unique[k]),k))
        use = order[alternative if date=='sw078' else 0]
        selected.extend(unique[use])
        if report:
            for opt in order:
                print(*opt,'all',len(pairs[opt]),'unique',len(unique[opt]),'used',opt==use)

    t = {k:Decimal(r['TsTo']) for k,r in rows.items()}
    local = defaultdict(list)
    def key(k):
        return tuple(rows[k][s] for s in ('Tag','REC','Bout'))
    for k in rows:
        local[key(k)].append(k)
    pos = {}
    for ks in local.values():
        hist = Counter(t[k] for k in ks)
        for i,k in enumerate(sorted(ks,key=lambda k:(t[k],k))):
            if hist[t[k]]==1:
                pos[k]=i
    grouped = defaultdict(list)
    for i,j in selected:
        a,x,y = key(i)
        b,u,v = key(j)
        grouped[a,b,x,y,u,v].append((i,j))

    def window(U,V,W):
        triples = list(zip(U,V,W))
        if not all(i in pos and j in pos and k in pos and
                   pos[i]+1==pos[j]==pos[k]-1 for i,j,k in triples):
            return 'order_or_tie'
        if not all(0<t[j]-t[i]<=7 and 0<t[k]-t[j]<=4 for i,j,k in triples):
            return 'horizon'
        gap = {}
        for i in U+V:
            try:
                x = Decimal(rows[i]['ICI1'])
                if int(rows[i]['nClicks'])<2 or not x.is_finite() or x<=0:
                    return 'gap'
                gap[i]=x
            except (KeyError,ValueError,ArithmeticError):
                return 'gap'
        if not all(t[i]+gap[i]<t[j] for i,j in zip(U,V)):
            return 'U_late'
        remaining = min(t[k]-t[j]-gap[j] for j,k in zip(V,W))
        if remaining<=0:
            return 'V_late'
        signs = tuple(int(gap[j]>gap[i])-int(gap[j]<gap[i]) for i,j in zip(U,V))
        return signs,remaining

    hist = defaultdict(Counter)
    for key,links in sorted(grouped.items()):
        links.sort(key=lambda p:(t[p[0]],p[0]))
        log = hist[key[0][:5]]
        log['blocks']+=1
        log['links']+=len(links)
        a,b = [tuple(rows[k]['Whale'] for k in ids) for ids in zip(*links)]
        assert all(x.isdigit() for x in a+b)
        windows = {}
        for j in range(2,len(links)):
            r = window(*links[j-2:j+1])
            log['triples']+=1
            if isinstance(r,str):
                log[r]+=1
            else:
                (s,u),delay = r
                windows[j]=r
                log['keep' if s==u and s else 'sign']+=1
        yield key,links,a,b,windows
    if report:
        for date,c in sorted(hist.items()):
            print(date,*[f'{k}={c[k]}' for k in ('blocks','links','triples','order_or_tie',
                                                'horizon','gap','U_late','V_late','sign','keep')])


def issues(windows,side=None,delay='0',disjoint=False,reverse=False,shift=0):
    history = {}
    for j,((a,b),slack) in sorted(windows.items()):
        sign = (a if a==b else 0) if side is None else (a,b)[side]
        if slack<=Decimal(delay) or not sign:
            continue
        if disjoint and history and j-max(history)<3:
            continue
        history[j]=-sign if reverse else sign
    if shift:
        vals=list(history.values())
        return {j:vals[(i-shift)%len(vals)] for i,j in enumerate(history)}
    return history


if __name__=='__main__':
    list(blocks(Path(sys.argv[1]),True))
