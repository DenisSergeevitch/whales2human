"""T-1107. Reconstruct draws and count completions by row-degree multiplicities."""
import csv
import datetime
import hashlib
import itertools
import math
import random
import sys
from collections import Counter,defaultdict
from functools import lru_cache

memo = lru_cache(maxsize=None)


def records():
    with open(sys.argv[1],'rb') as f:
        if hashlib.sha256(f.read()).hexdigest()!='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
            raise ValueError('Wrong source')
    with open(sys.argv[1],encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        next(reader)
        for i,row in enumerate(reader,2):
            if int(row[0])>4930:
                break
            d = datetime.date(*reversed(list(map(int,row[1].replace('-','/').split('/')))))
            if d.year not in range(2005,2013) or not all(row[13:16]) or 'NOISE' in row[13]:
                continue
            iv = tuple(math.floor(float(v or 0)*10**6+.5) for v in row[4:3+int(row[2])])
            if min(iv)>0:
                yield row[14],d.year,d.isoformat(),row[15],i,row[13],iv


def subsets(source,screen):
    days = defaultdict(list)
    cells = defaultdict(list)
    for clan,y,d,u,i,k,g in source:
        previous = days[d,len(g)]
        if screen and any(all(-2000<a-b<2000 for a,b in zip(g,z)) for z in previous):
            continue
        previous.append(g)
        cells[clan,y].append((u,d,i,k))
    for (c,y),items in sorted(cells.items()):
        visited = defaultdict(set)
        for u,d,i,k in items:
            visited[u].add(d)
        inside = {u for u,dates in visited.items() if len(dates)>=2}
        if len(inside)<2:
            continue
        for name in ('calls','dates'):
            yield c,y,name,[a for a in items if a[0] in inside]
        pool = sorted({d for u,d,i,k in items if len(visited[u])>=4})
        sets = set(pool[::2]),set(pool[1::2])
        use = {u for u in inside if all(len(visited[u]&ds)>=2 for ds in sets)}
        for name,ds in zip(('odd','even'),sets):
            yield c,y,name,[a for a in items if a[0] in use and a[1] in ds]


def signatures(items,draw,byday):
    def key(unit,kind,x):
        text = '|'.join(map(str,[40,draw,kind,unit,x]))
        return hashlib.sha256(text.encode('utf-8')).hexdigest(),x
    days = defaultdict(set)
    for unit,d,i,k in items:
        days[unit].add(d)
    two = {u:sorted(days[u],key=lambda d:key(u,'date',d))[:2] for u in days}
    lots = defaultdict(list)
    for u,d,i,k in items:
        if not byday or d in two[u]:
            lots[u,d if byday else ''].append((key(u,'row',i),k))
    size = min(map(len,lots.values()))
    support = defaultdict(set)
    for (u,d),rows in lots.items():
        for _,name in sorted(rows)[:size]:
            support[name].add(u)
    signatures = [sum((u in col)<<j for j,col in enumerate(support.values())) for u in days]
    counts = tuple(sorted([v.bit_count() for v in signatures],reverse=True))
    columns = tuple(sorted(map(len,support.values()),reverse=True))
    unequal = [(a,b) for a in signatures for b in signatures if a.bit_count()<b.bit_count()]
    inside = sum(a&~b==0 for a,b in unequal)
    return size,counts,columns,len(unequal),inside


@memo
def null(r,c):
    # A degree class with b entries and h selected has comb(b,h)
    # distinct assignments. Recurse on the multiset of updated degrees.
    @memo
    def number(j,v):
        if j==len(c):
            return int(sum(v)==0)
        if v[0]>len(c)-j:
            return 0
        classes = list(Counter(v).items())
        result = 0
        for q in itertools.product(*(range(m+1) if x else (0,) for x,m in classes)):
            if sum(q)!=c[j]:
                continue
            w = 1
            residual = []
            for h,(x,m) in zip(q,classes):
                w *= math.comb(m,h)
                residual += [x]*(m-h)+[x-1]*h
            result += w*number(j+1,tuple(residual))
        return result

    @memo
    def options(j,v):
        out = []
        for take in itertools.combinations(range(len(v)),c[j]):
            remain = [val-int(i in take) for i,val in enumerate(v)]
            if min(remain)<0 or max(remain)>len(c)-j-1:
                continue
            nxt = tuple(sorted(remain,reverse=True))
            weight = number(j+1,nxt)
            if weight:
                order = sorted(range(len(v)),key=lambda i:(-remain[i],i))
                out.append((weight,take,order,nxt))
        assert sum(row[0] for row in out)==number(j,v)
        return out

    def outcome(rank):
        indices = list(range(len(r)))
        matrix = [set() for _ in r]
        v = r
        for j in range(len(c)):
            for w,take,order,nxt in options(j,v):
                if rank<w:
                    break
                rank -= w
            else:
                raise ArithmeticError('Rank exceeds completion count')
            for i in take:
                matrix[indices[i]].add(j)
            indices = [indices[i] for i in order]
            v = nxt
        assert tuple(map(len,matrix))==r and rank==0
        return sum(a<b for a in matrix for b in matrix)

    count = number(0,r)
    gen = random.Random(1107)
    ranks = range(count) if count<=2000 else (gen.randrange(count) for _ in range(999))
    obs = sorted(map(outcome,ranks))
    number.cache_clear()
    options.cache_clear()
    return count,obs[0],(obs[(len(obs)-1)//2]+obs[len(obs)//2])/2,obs[-1]


@memo
def exact_check(r,c):
    # Count matrices with any strict containment. When the remaining
    # columns are private, their permutations keep all overlaps fixed.
    if r[-1]>len(c)-c.count(1):
        return 0
    assert len(r)==3
    shared = [size for size in c if size>1]
    masks = [tuple(itertools.combinations(range(3),size)) for size in shared]
    ways = 0
    for columns in itertools.product(*masks):
        left = [r[i]-sum(i in col for col in columns) for i in range(3)]
        if min(left)<0:
            continue
        if any(r[i]<r[j] and not left[i] and all(j in col for col in columns if i in col)
               for i,j in itertools.permutations(range(3),2)):
            ways += math.factorial(sum(left))//math.prod(math.factorial(x) for x in left)
    return ways


def report(key,name,items):
    if len({a[0] for a in items})<2:
        print('summary',key,'missing')
        return
    sizes,counts,pairs,gains = [],[],[],[]
    states = Counter()
    for i in range(1,64):
        size,r,c,n,hits = signatures(items,i,name!='calls')
        total,lo,mid,hi = null(r,c)
        if n==0:
            state = 'empty'
        elif total==1:
            state = 'unique'
        elif lo!=hi:
            state = 'variable'
        elif total<=2000:
            state = 'constant'
        else:
            state = 'sample-flat'
        if state=='sample-flat':
            print('flat audit',key,i,'matrices with a nested pair',exact_check(r,c),'of',total)
        gain = (hits-mid)/n if state=='variable' else 0.
        if '--draws' in sys.argv:
            print('draw',key,i,size,','.join(map(str,r)),','.join(map(str,c)),total,state,
                  hits,n,f'{lo:g}',f'{mid:g}',f'{hi:g}',f'{gain:.9f}')
        sizes.append(size)
        counts.append(total)
        pairs.append(n)
        gains.append(gain)
        states[state]+=1
    sizes.sort()
    gains.sort()
    print('gain signs',key,'positive zero negative',sum(g>0 for g in gains),
          gains.count(0),sum(g<0 for g in gains))
    decision = 'unresolved' if states['variable']<32 else 'positive' if gains[31]>0 else 'nonpositive'
    print('summary',key,'depth',sizes[0],sizes[31],sizes[-1],'pairs',min(pairs),max(pairs),
          'null size',min(counts),max(counts),'states',sorted(states.items()),
          'gains',*(f'{gains[j]:.8f}' for j in (0,31,-1)),decision,flush=True)


if __name__=='__main__':
    data = list(records())
    for run in ('screen','all'):
        for clan,y,part,rows in subsets(data,run=='screen'):
            report(f'{run}-{clan}-{y}-{part}',part,rows)
