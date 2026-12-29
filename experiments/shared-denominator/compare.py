"""T-4554. Pool three views of the same trains. Report aggregate counts only."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, accumulate, product
from csv import DictReader
from io import StringIO
from pathlib import Path
from functools import lru_cache
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from recover import scores, summaries, show

PINS = ('17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')


def load(raw, register):
    def rows(path, i):
        b = Path(path).read_bytes()
        if i:
            b = b.replace(b'\r\n', b'\n')
        if sha256(b).hexdigest() != PINS[i]:
            raise ValueError('Unexpected input version')
        return list(DictReader(StringIO(b.decode('utf-8-sig'))))
    R = dict(enumerate(rows(raw, 0), 2))
    E = [r for r in rows(register, 1) if r['table']=='S19A']
    assert len(E)==461
    adj = defaultdict(set)
    edges = defaultdict(list)
    for r in E:
        i, j = int(r['line']), int(r['other_line'])
        assert (R[i]['Tag'], R[j]['Tag']) == (r['tag'], r['other_tag'])
        edges[tuple(sorted((i,j)))].append(int(r['part']))
        adj[i].add(j)
        adj[j].add(i)
    counts = Counter((r['Tag'], F(r['TsTo'])) for r in R.values())
    def tail(tag):
        a = [r for r in R.values() if r['Tag']==tag]
        def bit(r):
            return F(r['Focal']) if r['Focal'] else None
        return (sum(bit(r)==1 for r in a)==50 and
                Counter(bit(r) for r in a if F(r['TsTo'])>=30625)=={1:25,0:34})
    cut, = [tag for tag in set(r['Tag'] for r in R.values()) if tail(tag)]
    def train(r):
        t, start = r['Tag'], F(r['TsTo'])
        if (t==cut and start>=30625) or counts[t,start] != 1:
            return None
        n = F(r['nClicks'] or '0')
        if n.denominator!=1 or not 3<=n<=41:
            return None
        try:
            g = [F(r['ICI'+str(i)]) for i in range(1,int(n))]
        except (ValueError, ZeroDivisionError):
            return None
        if min(g) >= F(15,1000):
            return tuple(accumulate(g, initial=F(0)))
    out = defaultdict(list)
    seen = set()
    sizes = Counter()
    before_skip = 0
    for v in adj:
        if v in seen:
            continue
        todo = [v]
        C = set()
        while todo:
            u = todo.pop()
            C.add(u)
            todo.extend(adj[u]-C)
        seen.update(C)
        sizes[len(C)] += 1
        if len(C)!=3 or not all(edges[e]==[0] for e in combinations(sorted(C), 2)):
            continue
        by_tag = {R[i]['Tag']:R[i] for i in C}
        if len(by_tag)!=3:
            continue
        tags = tuple(sorted(by_tag))
        T = tuple(train(by_tag[t]) for t in tags)
        if all(T):
            out[tags].append(T)
            if 'sw078c' in by_tag:
                end = F(by_tag['sw078c']['TsTo']) + T[tags.index('sw078c')][-1]
                before_skip += int(end < 16346)
    print('source rows', len(R), 'linked rows', len(adj), 'links', len(E))
    print('component sizes', sorted(sizes.items()), 'eligible groups', len(out),
          'triples', sum(map(len,out.values())), 'ending before 078c skip', before_skip)
    assert list(out) == [('sw078a', 'sw078b', 'sw078c')]
    assert before_skip == 3 and all(len(x) == 5 for t in out.values() for row in t for x in row)
    return list(out.values())


def align(seq, sigma, prune=True):
    """Return every feasible table near best pair score or at minimum union."""
    slope = F(2*1500*450, 1500**2*100+2025)
    assert slope == 2*1500*F('4.5')/(1500**2+F('4.5')**2)
    pairs = ((0,1),(0,2),(1,2))
    @lru_cache(None)
    def ok(p, old, new):
        x,y = (seq[h][j]-seq[h][i] for h,i,j in zip(p,old,new))
        return abs(x-y) <= slope*(x+y)+4*sigma
    def singles(p):
        a,b = p
        def walk(i,j,w):
            yield len(w)
            for u in range(i,len(seq[a])):
                for v in range(j,len(seq[b])):
                    if all(ok(p,z,(u,v)) for z in w):
                        yield from walk(u+1,v+1,w+[(u,v)])
        return max(walk(0,0,[]))
    sep = tuple(map(singles,pairs))
    n = tuple(map(len,seq))
    support = set()
    seen=set()
    best, least = -1, sum(n)
    def visit(pos,hist,t):
        nonlocal best, least
        key=(pos,tuple(hist))
        if key in seen:
            return
        seen.add(key)
        left = tuple(i-j for i,j in zip(n,pos))
        used = sum(t)
        if max(left)==0:
            val = sum(map(len,hist))
            support.add(t)
            best, least = max(best,val), min(least,used)
            return
        upper = sum(min(s,len(h)+min(left[i],left[j]))
                    for (i,j),s,h in zip(pairs,sep,hist))
        if prune and upper < best-1 and used+max(left)>least:
            return
        for mask in (7,3,5,6,1,2,4):
            inc = tuple(mask>>i & 1 for i in range(3))
            if any(x>y for x,y in zip(inc,left)):
                continue
            H = list(hist)
            for r,p in enumerate(pairs):
                i,j = p
                if inc[i] and inc[j]:
                    m = (pos[i],pos[j])
                    if not all(ok(p,z,m) for z in H[r]):
                        break
                    H[r] = H[r]+(m,)
            else:
                u = list(t)
                u[mask-1] += 1
                visit(tuple(i+j for i,j in zip(pos,inc)),H,tuple(u))
    visit((0,0,0),[(),(),()],(0,)*7)
    return sum(sep), best, least, support


def value(t):
    return t[2]+t[4]+t[5]+3*t[6]


def combine(fits, mode, slack=0):
    pool = {(0,)*7}
    goal = 0
    for _,best,least,tables in fits:
        goal += best
        nxt = set()
        for w,t in product(pool,tables):
            z = tuple(i+j for i,j in zip(w,t))
            if (sum(t)==least if mode=='union' else value(z)>=goal-slack):
                nxt.add(z)
        pool = nxt
    return pool


def describe(ts,detail=True):
    order = sorted(ts,key=lambda t:(scores(t)[0],t))
    def all_exposed(t):
        return sum(t)>=summaries(t)[0]
    print('tables',len(ts),'observed miss on each',sum(map(all_exposed,ts)),
          'range',scores(order[0])[0],scores(order[-1])[0])
    if detail:
        show('least discrepancy',order[0])
        if len(order)>1:
            show('greatest discrepancy',order[-1])


def run(rows, sigma):
    f = [align(t,sigma) for t in rows]
    print('sigma ms',sigma*1000,'pair maxima sum',sum(a for a,b,c,d in f),
          'joint',sum(b for a,b,c,d in f),'least union',sum(c for a,b,c,d in f))
    for mode, budget in [('pairs',0),('union',0),('pairs',1)]:
        print(mode,'slack',budget)
        pooled = combine(f,mode,budget)
        describe(pooled)
        if mode=='pairs' and budget==0:
            if len(rows)<3 or any(sum(t)<summaries(t)[0] for t in pooled):
                print('Decision: withhold')
            elif all(scores(t)[0]>F(1,10) for t in pooled):
                print('Decision: all optimal tables exceed 10 pp')
            else:
                print('Decision: counterexample at or below 10 pp')
    if len(f)>1:
        print('omit each, primary objective')
        for i in range(len(f)):
            describe(combine(f[:i]+f[i+1:],'pairs'),False)
        print('Each omission leaves', len(f)-1, 'triples. Withhold.')
    print('Drop the sole date or group: zero triples. Withhold.')


if __name__ == '__main__':
    for rows in load(*sys.argv[1:]):
        for error in (F(1,2000),F(1,400)):
            run(rows,error)
