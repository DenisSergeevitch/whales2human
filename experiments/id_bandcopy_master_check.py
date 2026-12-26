"""Alternate enumeration using shifted delay lists and a reverse search."""
from itertools import product, combinations
from bisect import bisect_left, bisect_right
from hashlib import sha256
from pathlib import Path
import csv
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

base = Path(__file__).parent


def read(tape,k):
    name = tape+('ch' if tape=='90009' else 'CH')+str(k)
    raw = (Path(__file__).parent/'w04-master-recount-peaks'/(name+'.txt')).read_bytes()
    assert sha256(raw).hexdigest() == pins[name]
    src = raw.decode()
    data = [int(x) for line in src.splitlines() if not line.startswith('#') for x in line.split()]
    if tape=='90009':
        return [x*1000 for x in data]
    if k<=2:
        return [x*200081000 for x in data]
    return [(x*1000-121200)*200000 for x in data]


def delays(t,seq):
    return [p-t for p in seq[bisect_left(seq,t-75*m):bisect_right(seq,t+75*m)]]


def supported(lists):
    return [x for x in product(*lists) if max(x)-min(x)<=2*m]


def select(abc,block):
    a,b,c = abc
    start = block*10000*m
    a = a[bisect_left(a,start+100*m):bisect_right(a,start+9900*m)]
    d = {t:[delays(t,s) for s in (b,c)] for t in a}
    def aligned(t,lags):
        return [sum(abs(x-lag)<=2*m for x in seq) for seq,lag in zip(d[t],lags)]
    short = [t for t in a if all(d[t])]
    options = []
    for z in short:
        prefixes = []
        for x,y in combinations([i for i in short if z-900*m<=i<z],2):
            if not (60*m<=y-x<=450*m and 60*m<=z-y<=450*m):
                continue
            fits = [supported([d[t][k] for t in (x,y,z)]) for k in (0,1)]
            if any(len(f)!=1 for f in fits):
                continue
            path = [sorted(f[0])[1] for f in fits]
            if any(x<t<z and t!=y and all(aligned(t,path)) for t in short):
                continue
            prefixes.append(((x,y,z),path))
        if len(prefixes)!=1:
            continue
        q,path = prefixes[0]
        for t in short:
            if 60*m<=t-q[-1]<=450*m and all(aligned(t,path)):
                if max(aligned(t,path))>1:
                    break
                q += (t,)
                if len(q)==5:
                    options.append(tuple(k-start for k in q))
                    break
    if options:
        return min(options,key=lambda q:(q[-1],q))


def test(q,s):
    offsets = [delays(t,s) for t in q]
    prefixes = supported(offsets[:3])
    final = sum(max(p+(x,y))-min(p+(x,y))<=2*m for p in prefixes for x,y in product(*offsets[3:]))
    flag = False
    if len(prefixes)==1:
        lag = sorted(prefixes[0])[1]
        flag = all(sum(abs(x-lag)<=2*m for x in seq)==1 for seq in offsets[3:])
    return (final==1,len(prefixes)==1,flag,final>1,len(prefixes)>1)


for row in csv.DictReader((base/'id-bandcopy-master-support.csv').read_text().splitlines()):
    tape = row['tape']
    m = 192000 if tape=='90009' else 60600*200081
    abc = [read(tape,i) for i in [1,2,3]]
    selected = [(i,q) for i in range(int(row['blocks'])) if (q:=select(abc,i))]
    assert sha256(repr(selected).encode()).hexdigest()==row['digest']
    d = read(tape,4)
    groups = [(q,[p-i*10000*m for p in d if i*10000*m<=p<(i+1)*10000*m]) for i,q in selected]
    for r in csv.DictReader((base/'id-bandcopy-master-shifts.csv').read_text().splitlines()):
        if r['tape']!=tape:
            continue
        shift = int(r['shift_ms'])*m
        checks = [test(q,sorted((p+shift)%(10000*m) for p in seq)) for q,seq in groups]
        assert list(map(sum,zip(*checks)))==[int(r[k]) for k in ('full','prefix','continuation','multiple_full','multiple_prefix')]
    print(tape,len(selected),'selections and all displacements verified')
