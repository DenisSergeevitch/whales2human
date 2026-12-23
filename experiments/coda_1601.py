"""T-1601. Can a single time move inside its binary32 cell and flip a run end?"""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
from struct import pack, unpack
import sys

NS = 10**9
# Exact common units for nanoseconds and these dyadic perturbations.
F = 2**56
S = F*NS
LOW,HIGH = S//5,3*S//2
NAMES = ('239a','239b','254a','254b','254c')


def read(path):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
            raise ValueError('Unexpected S429C')
    wanted = {f'"sw02_{d}"'.encode():d for d in NAMES}
    records = defaultdict(list)
    with path.open('rb') as f:
        next(f)
        for line in f:
            _,text,tag,_ = line.split()
            if tag in wanted:
                t = Decimal(text.decode())
                assert t.is_finite() and t>0
                records[wanted[tag]].append(t)
    return records


def options(t):
    word, = unpack('>I',pack('>f',float(t)))
    a,b,c = [unpack('>f',pack('>I',word+j))[0] for j in (-1,0,1)]
    def units(x):
        i,d = x.as_integer_ratio()
        assert S%(4*d)==0
        return i*(S//d)
    tol = Decimal(5).scaleb(t.adjusted()-15)
    ok = abs(t-Decimal.from_float(b))<=tol
    center = units(b)
    points = (center-(center-units(a))//4,center,center+(units(c)-center)//4)
    assert all(pack('>f',v/S)==pack('>f',b) for v in points)
    return points if ok else (), units(c)-center


def valid(times,i):
    return times[i+1]-times[i]>2*S and all(
        LOW<=times[k]-times[k-1]<=HIGH for k in range(i-3,i+1))


def enclosure(tag,cells):
    possible = guaranteed = 0
    sensitive = [0,0,0]
    for (a,b),(c,d) in zip(cells,cells[1:]):
        for j,edge in enumerate((LOW,HIGH,2*S)):
            sensitive[j] += c-b<=edge<=d-a
    for i in range(4,len(cells)-1):
        lo,hi = cells[i-4]
        sure = True
        for k in range(i-3,i+1):
            a,b = cells[k-1]
            c,d = cells[k]
            sure &= c-b>=LOW and d-a<=HIGH
            lo,hi = max(lo+LOW,c),min(hi+HIGH,d)
            if lo>hi:
                break
        else:
            possible += cells[i+1][1]-lo>2*S
            guaranteed += sure and cells[i+1][0]-cells[i][1]>2*S
    print('envelope',tag,guaranteed,possible,*sensitive)
    return guaranteed,possible


def interval(triple):
    # Each tested move went halfway to the rounding boundary.
    a,b,c = triple
    return 2*a-b,2*c-b


def analyse(tag,raw):
    vals = {}
    for t in raw:
        u = round(t*NS)
        if u in vals:
            assert vals[u]==t
        vals[u] = t
    keys = sorted(vals)
    times = [k*F for k in keys]
    bands,spacing = zip(*(options(vals[k]) for k in keys))
    total = model = control = 0
    witness = None
    for i in range(4,len(keys)-1):
        total += valid(times,i)
        # If every gap is farther from its own threshold than the largest
        # possible one-mark movement, this position cannot change.
        limit = max(F,max((max(abs(p-times[k]) for p in bands[k])
                           for k in range(i-4,i+2) if bands[k]),default=0))
        if (abs(times[i+1]-times[i]-2*S)>limit and
            all(min(abs(times[k]-times[k-1]-b) for b in (LOW,HIGH))>limit
                for k in range(i-3,i+1))):
            continue
        masks = [0,0]
        for j in range(i-4,i+2):
            original = times[j]
            for h,choices in enumerate((bands[j],(original-F,original,original+F))):
                states = {}
                for trial in choices:
                    if (j and trial<=times[j-1]) or (j+1<len(times) and trial>=times[j+1]):
                        continue
                    times[j] = trial
                    states[valid(times,i)] = trial
                times[j] = original
                if len(states)>1:
                    masks[h] |= 1<<(j-i+4)
                    if h==0 and witness is None:
                        witness = i,j,keys[j],states[False]/S,states[True]/S
        model += bool(masks[0])
        control += bool(masks[1])
        if any(masks):
            print('case',tag,i,*masks)
    print('tag',tag,len(raw),len(times),sum(map(bool,bands)),
          sum(v>S//1000 for v in spacing),total,model,control)
    if witness:
        print('example',tag,*witness)
    # Added after the initial single-time test.
    assert all(bands)
    enclosure(tag,[interval(b) for b in bands])
    print('spacing_us',tag,sorted(Counter(v/float(S)*10**6 for v in spacing).items()))


if __name__=='__main__':
    toy = [interval(options(Decimal(20000+k))[0]) for k in (0,1,2,3,4,6)]
    assert enclosure('planted',toy)==(0,1)
    table = read(Path(sys.argv[1]))
    for k in NAMES:
        analyse(k,table[k])
