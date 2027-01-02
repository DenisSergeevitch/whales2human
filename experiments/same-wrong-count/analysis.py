"""Exact distribution of equal, incorrect numbers in two picture readings."""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations
import json
from math import comb, factorial, perm
from pathlib import Path
import re


HASH = {
    'eye_short.txt':'3a41e8a3f0c14768a8c00d53169844de37789c9d213216c240a00e54065f833c',
    'eye_short_2.txt':'334493ab02e32d952331f133b70645fcd864bac3fc3d3f42ac69f158bad384be',
    'eye_long.txt':'f4f9f4efd3396c3c490f3458b01d31df6974435cebb87d2e7dcbd18cb2f34413',
    'eye_long_2.txt':'a73f511d0f6ce44a02ec3a8618f1a0dce68e808f456094cb325da9b85ca26df8',
    'key_short.json':'3c63b4d2f402dd22c0007b0994b79812dc9c5ca09d348a4b721960e7d79c3806',
    'key_long.json':'44bcc2b0eb50a7f2353cff6acda155776e7caea853ab364bae3970d01d328496',
}


def text(file):
    raw = Path('experiments/watkins-table',file).read_bytes()
    if sha256(raw).hexdigest()!=HASH[file]:
        raise ValueError(file)
    return raw.decode()


def marks(name):
    labels = {}
    for line in text(name).splitlines():
        m = re.match(r'(\d+):\s*(.*)',line)
        if m:
            labels[int(m[1])] = [(int(x),float(t),tag)
                for x,t,tag in re.findall(r'(\d+)@([\d.]+)([yu])e?',m[2])]
    return labels


@dataclass
class Panel:
    tape: str
    scene: tuple
    true: int
    a: int | None
    b: int | None


def one(available, t, nearest, sure):
    near = [q for q in available if t[0]-.10 <= q[1] <= t[-1]+.10]
    if not near:
        return
    chosen = min(near,key=lambda q:abs(q[1]-(t[0]+t[-1])/2)) if nearest else near[0]
    if not sure or chosen[2]=='y':
        return chosen[0]


def roster(nearest=False,sure=False):
    rows = []
    for mode in ('short','long'):
        first,second = [marks(f'eye_{mode}{suffix}.txt') for suffix in ('','_2')]
        key = json.loads(text('key_'+mode+'.json'))
        for p in sorted(key,key=lambda p:p['n']):
            if p['kind']=='plant':
                t = p['t']
                a,b = [one(labels.get(p['n'],[]),t,nearest,sure) for labels in (first,second)]
                rows.append(Panel(p['id'][:5],(mode,p['db']),len(t),a,b))
    return rows


def mul(a,b):
    out = [0]*(len(a)+len(b)-1)
    for i,u in enumerate(a):
        for j,v in enumerate(b):
            out[i+j] += u*v
    return out


def cell(rows):
    n = len(rows)
    left = [r.a if r.a!=r.true else None for r in rows]
    right = [r.b if r.b!=r.true else None for r in rows]
    a,b = Counter(left),Counter(right)
    forces, expectation = [1],F(0)
    for v in sorted(set(a).intersection(b)-{None}):
        expectation += F(a[v]*b[v],n)
        forces = mul(forces,[comb(a[v],k)*perm(b[v],k) for k in range(min(a[v],b[v])+1)])
    dist = Counter()
    for k,ways in enumerate(forces):
        moment = F(ways,perm(n,k))
        for j in range(k+1):
            dist[j] += (-1)**(k-j)*comb(k,j)*moment
    assert sum(dist.values())==1 and min(dist.values())>=0
    assert sum(x*p for x,p in dist.items())==expectation
    if n<=7:
        counts = Counter(sum(u==v and u is not None for u,v in zip(left,q))
                         for q in permutations(right))
        assert all(counts[x]==factorial(n)*p for x,p in dist.items())
    return [dist[i] for i in range(len(forces))]


def evaluate(rows,detail=False):
    cells = defaultdict(list)
    for r in rows:
        cells[r.scene,r.true].append(r)
    dist = [F(1)]
    flexible = 0
    for key,group in sorted(cells.items()):
        d = cell(group)
        dist = mul(dist,d)
        if sum(p>0 for p in d)>1:
            flexible += 1
            if detail:
                print('Flexible cell',(key[0][:2],key[1]),'n',len(group),'probabilities from 0',*map(str,d))
    observed = sum(r.a==r.b and r.a not in (r.true,None) for r in rows)
    support = [i for i,p in enumerate(dist) if p>0]
    assert observed in support
    mean = sum(i*p for i,p in enumerate(dist))
    tail = sum(dist[observed:])
    if detail:
        print('Cells, flexible',len(cells),flexible)
        print('Exact distribution from zero',*map(str,dist))
        print('Observed, attainable range, expectation and tail',observed,
              (min(support),max(support)),str(mean),round(float(mean),6),str(tail),round(float(tail),8))
    return observed-mean,tail


def report(rows,name):
    print(name,len(rows),'plants',len({r.tape for r in rows}),'tapes')
    print('Each row gives total, exactly right, always five on that subset')
    for suffix,sub in [('all',rows)]+[(mode,[r for r in rows if r.scene[0]==mode])
                                    for mode in ('short','long')]:
        both = [r for r in sub if r.a is not None and r.b is not None]
        agreed = [r for r in both if r.a==r.b]
        for group,q,side in [
            ('first',[r for r in sub if r.a is not None],'a'),
            ('second',[r for r in sub if r.b is not None],'b'),
            ('first if both',both,'a'),('second if both',both,'b'),('agreed',agreed,'a')]:
            print(suffix,group,len(q),sum(getattr(r,side)==r.true for r in q),sum(r.true==5 for r in q))
        print(suffix,'agreed errors, signed counts',sorted(Counter(r.a-r.true for r in agreed
                                                               if r.a!=r.true).items()))
    return evaluate(rows,True)


def synthetic():
    rows = [Panel('0',(),5,x,y) for x,y in [(4,4),(4,3),(5,6),(6,6),(3,None),(None,3)]]
    assert evaluate(rows)[0]==2-F(6,6)
    assert cell([Panel('0',(),5,4,4)]*3)==[0,0,0,1]


if __name__=='__main__':
    synthetic()
    data = roster()
    assert len(data)==100 and sum(r.a==r.true for r in data)==61
    for k,a,b in [('short',54,55),('long',30,32)]:
        subset = [r for r in data if r.scene[0]==k]
        assert (sum(r.a is not None for r in subset),sum(r.b is not None for r in subset))==(a,b)
    delta,tail = report(data,'Original')
    first = {}
    for r in data:
        first.setdefault(r.tape,r)
    out = [evaluate([r for r in data if r.tape!=t])[0] for t in sorted(first)]
    print('Omit one tape, excess range',float(min(out)),float(max(out)))
    print('Clear excess?',delta>0 and tail<=F(1,20) and min(out)>0)
    report(list(first.values()),'One per tape')
    for tag,alternative in [('Sure only',roster(sure=True)),('Nearest',roster(nearest=True))]:
        print('Changed panels',sum(x!=y for x,y in zip(data,alternative)))
        report(alternative,tag)

    # Added after seeing the main results, especially the first-per-tape check.
    print('Exposed checks')
    print('Keep each tape within the original strata')
    evaluate([replace(r,scene=(*r.scene,r.tape)) for r in data],True)
    print('Only panels both marked')
    both = [r for r in data if r.a is not None and r.b is not None]
    evaluate(both,True)
    wrong = [r for r in both if r.a!=r.true and r.b!=r.true]
    print('Only panels where both were wrong',len(wrong))
    evaluate(wrong,True)
