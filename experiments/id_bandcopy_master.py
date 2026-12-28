"""Use W04 independent peaks for a fourth-column timing check."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
pins = {
    '90009ch1': 'cc897731deaba3463190507418fd085744797dcb44925ec096cc68cbedab6c1c',
    '90009ch2': '3cedac0bb33e74be93c4b890aac0e8a6b9748e1a100fb89161b4cfd93310787f',
    '90009ch3': '21b0b72fb0eb2c6ba6b7d4fa50d81eb6cd2d22dc1b285753da998edfc5056408',
    '90009ch4': '228fafa3bbbd8562b8ea5884b5583dac3afd90e86d32e5ab8c3f0bf513313752',
    '90040CH1': '9d62685fe3fab1e4fac0712f78a6c74b6a64795d16a3e1890dcf1426f6e8729d',
    '90040CH2': '3ec9b6ba32d7b3a1dddd199a44cb6046004546538a8a768bea10d6f23911a170',
    '90040CH3': '29d6aa1831c41458df5402bab21031eb1da3bc4d6dfbb5708cef10858bbaf179',
    '90040CH4': 'a8de36f6c760196336c5cd1a8d933075f6cda688d1b74d9ed87e1d097d99f04c',
}


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-master-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def read(tape,k):
    name = tape+('ch' if tape=='90009' else 'CH')+str(k)
    raw = (Path(__file__).parent/'w04-master-recount-peaks'/(name+'.txt')).read_bytes()
    assert sha256(raw).hexdigest() == pins[name]
    data = raw.decode().splitlines()
    _,rate,n,count = data[0].split('|')
    fs,n,count = [int(x.split()[0]) for x in (rate,n,count)]
    samples = [int(i) for line in data[2:] for i in line.split()]
    assert len(samples)==count and all(x<y for x,y in zip(samples,samples[1:]))
    assert 0<=samples[0] and samples[-1]<n
    # Inverse drift t = (recorded - 2 ms) / (1 + 81/200000).
    factor = 200081 if tape=='90040' else 1
    ms = fs*factor
    def ticks(pos):
        if k>=3 and tape=='90040':
            return (1000*pos-2*fs)*200000
        return 1000*pos*factor
    return ms,ticks(n),[ticks(p) for p in samples]


def span(seq,start,end):
    return seq[bisect_left(seq,start):bisect_right(seq,end)]


def matches(seq,t,lag,m):
    return span(seq,t+max(-75*m,lag-2*m),t+min(75*m,lag+2*m))


def links(seq,ref,m):
    for p in span(seq,ref[0]-75*m,ref[0]+75*m):
        d = p-ref[0]
        for rest in product(*(matches(seq,t,d,m) for t in ref[1:])):
            offsets = [d]+[a-b for a,b in zip(rest,ref[1:])]
            if max(offsets)-min(offsets)<=2*m:
                yield (p,*rest)


def prefix(a,b,c,k,m):
    for j in span(a,k-450*m,k-60*m):
        for i in span(a,j-450*m,j-60*m):
            ref = (i,j,k)
            tracks = [list(links(s,ref,m)) for s in (b,c)]
            if any(len(x)!=1 for x in tracks):
                continue
            lags = [median(p-t for p,t in zip(x[0],ref)) for x in tracks]
            if any(t!=j and all(matches(s,t,d,m) for s,d in zip((b,c),lags))
                   for t in span(a,i+1,k-1)):
                continue
            yield ref,lags


def complete(a,b,c,m,ref,lags):
    for _ in range(2):
        for t in span(a,ref[-1]+60*m,ref[-1]+450*m):
            found = [matches(s,t,d,m) for s,d in zip((b,c),lags)]
            if all(found):
                if any(len(x)!=1 for x in found):
                    return None
                ref = (*ref,t)
                break
        else:
            return None
    return ref


def candidates(tape):
    first = [read(tape,i) for i in (1,2,3)]
    m = first[0][0]
    assert all(r[0]==m for r in first)
    limit = min(r[1] for r in first)//(10000*m)
    result = []
    stats = Counter()
    for block in range(limit):
        base = block*10000*m
        a,b,c = [[x-base for x in span(s,base,base+10000*m-1)] for _,_,s in first]
        a = span(a,100*m,9900*m)
        options = []
        for k in a:
            picks = list(prefix(a,b,c,k,m))
            if len(picks)!=1:
                continue
            stats['prefix'] += 1
            q = complete(a,b,c,m,*picks[0])
            if q:
                stats['five'] += 1
                options.append(q)
        if options:
            result.append((block,min(options,key=lambda q:(q[-1],q))))
    return m,result,dict(tape=tape,blocks=limit,prefixes=stats['prefix'],quintuples=stats['five'],
                         selected=len(result),digest=sha256(repr(result).encode()).hexdigest())


tapes = ['90009','90040']
support = {t:candidates(t) for t in tapes}
inventory = [v[2] for v in support.values()]
write('support',inventory)
print(inventory,flush=True)
if sum(r['selected'] for r in inventory)<20 or min(r['selected'] for r in inventory)<5:
    print('insufficient candidate blocks')
    raise SystemExit


def outcome(seq,q,m):
    # Times in an admissible sequence increase by at least 60 - 4 ms.
    triples = list(links(seq,q[:3],m))
    five = list(links(seq,q,m))
    full = len(five)==1
    continued = False
    if len(triples)==1:
        lag = median(p-t for p,t in zip(triples[0],q))
        final = [matches(seq,t,lag,m) for t in q[3:]]
        continued = all(len(x)==1 for x in final)
    return int(full),int(len(triples)==1),int(continued),int(len(five)>1),int(len(triples)>1)


grid = list(range(200,9801,10))
signed = [s*i for i in (1007,2021,3043) for s in (-1,1)]
totals = []
for tape in tapes:
    m,sample,_ = support[tape]
    scale,end,d = read(tape,4)
    assert m==scale
    blocks = {}
    for block,q in sample:
        base = block*10000*m
        assert base+10000*m<=end
        blocks[block] = (q,[x-base for x in span(d,base,base+10000*m-1)])
    assert len(sample)==len(blocks)
    # D peaks reside in disjoint ten-second blocks even under rotation.
    for shift in [0]+grid+signed:
        panel = 'observed' if shift==0 else 'rotation' if shift in grid else 'signed'
        checks = []
        for q,seq in blocks.values():
            shifted = sorted((x+shift*m)%(10000*m) for x in seq)
            checks.append(outcome(shifted,q,m))
        counts = list(map(sum,zip(*checks)))
        totals.append(dict(tape=tape,panel=panel,shift_ms=shift,n=len(blocks),
                           **dict(zip(('full','prefix','continuation','multiple_full','multiple_prefix'),counts))))
write('shifts',totals)
for r in totals:
    if r['panel']!='rotation':
        print(r)
