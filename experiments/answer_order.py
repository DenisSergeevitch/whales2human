"""Calibrate an opening-order test without testing recorded concordance."""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import comb
from pathlib import Path
import sys


S = 10**18
MS = S//1000
TRAIN = '106a 114b 119a 061b 078a 085a 090b'.split()
LATE = '091a 097a 100a 103a 115b 133a 134a'.split()
ALT = ['091b','097a','100b'] + LATE[3:]
RELEASE = dict(zip(TRAIN,(30655,23390,33470,26830,35600,34260,32485)))
S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def read(path,key):
    if not __debug__ or path.is_symlink() or path.stat().st_size>5000000:
        raise ValueError('Check flags and files')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=key:
        raise ValueError('Unexpected table')
    return DictReader(raw.decode('utf-8-sig').splitlines())


def tick(x):
    v = Decimal(x or '0')*S
    assert int(v)==v
    return int(v)


@dataclass
class Call:
    line: int
    tag: str
    time: int
    wearer: bool
    n: int
    gaps: tuple
    complete: bool
    end: int

    @property
    def contrast(self):
        return self.gaps[0]-self.gaps[1]

    def marks(self):
        yield from accumulate(self.gaps,initial=self.time)
        if self.wearer and self.complete:
            yield self.time+self.gaps[1]


def records(root):
    names = defaultdict(set)
    for r in read(root/'S01/sperm-whale-dialogues.csv',S01):
        if r['REC'].startswith('sw061b'):
            names[tick(r['TsTo'])].add(r['REC'])
    groups,others = defaultdict(list),defaultdict(list)
    repaired = 0
    for line,r in enumerate(read(root/'S19A/retagged.csv',S19A),2):
        tag = r['Tag'][2:]
        if tag=='133b':
            continue
        assert r['Focal'] in ('1.0','0.0')
        wearer = r['Focal']=='1.0'
        t,rec,n = tick(r['TsTo']),r['REC'],int(r['nClicks'])
        if rec=='sw061b00':
            rec, = names[t]
            repaired += 1
        gaps = tuple(tick(r['ICI'+str(j)]) for j in range(1,41))
        prefix = gaps[:n-1]
        complete = 3<=n<=41 and min(prefix)>0 and not any(gaps[n-1:])
        span = sum(prefix)
        if not complete:
            span = max(span,tick(r['Duration']))
        call = Call(line,tag,t,wearer,n,prefix,complete,t+span)
        groups[tag,rec].append(call)
        if wearer and complete:
            others[tag[:3],n].append(call)
    disputed = set()
    for calls in others.values():
        for a,b in combinations(calls,2):
            if a.tag!=b.tag and all(abs(x-y)<=2*MS for x,y in zip(a.gaps,b.gaps)):
                disputed.update((a.line,b.line))
    print('restored',repaired,'disputed',sorted(Counter(
        a.tag for g in groups.values() for a in g if a.line in disputed).items()))
    return groups,disputed


@dataclass
class Slot:
    time: int
    bit: int
    bucket: tuple
    locked: bool
    cue: int
    parity: int = 0


def enrol(data,tag,mode,support=None):
    groups,disputed = data
    counts = Counter()
    chains,eligible = [],[]
    margin,radius,lead = (8,6,154) if mode=='tight' else (4,2,150)
    end = (RELEASE.get(tag,10**7)-30)*S
    for (name,rec),rows in sorted(groups.items()):
        if name!=tag:
            continue
        seq = sorted(rows,key=lambda a:a.time)
        mult = Counter(a.time for a in seq)
        marks = [(t,a.line) for a in seq for t in a.marks()]
        def valid(a):
            return a.complete and a.end<=end and mult[a.time]==1
        chain = []
        for i,b in enumerate(seq):
            if not b.wearer:
                continue
            counts['wearer'] += 1
            if (not valid(b) or b.line in disputed or (b.n!=5 and mode!='sizes')
                or not b.contrast or any(x is not b and x.wearer and x.end>=b.time
                                         and x.time<=b.end for x in seq)):
                chain = []
                continue
            if not chain or b.time-chain[-1].time>30*S:
                chain = []
                chains.append(chain)
            bucket = sum(b.gaps[:2])//(100*MS),abs(b.contrast)//(20*MS)
            lock = abs(b.contrast)<=margin*MS or (support is not None and bucket not in support)
            lock |= any(abs(b.time+gap-t)<=radius*MS
                        for t,j in marks if j!=b.line for gap in b.gaps[:2])
            slot = Slot(b.time,int(b.contrast>0),bucket,lock,0)
            chain.append(slot)
            counts['slots'] += 1
            counts['locks'] += lock
            if not i:
                continue
            a = seq[i-1]
            if a.wearer or not valid(a) or min(abs(a.contrast),abs(b.contrast))<=margin*MS:
                continue
            lag = b.time-a.time
            if not 150*MS<=lag<=3*S:
                continue
            if mode=='tight' and (not 154*MS<=lag<=2996*MS or abs(lag-S)<=4*MS):
                continue
            key = 'fast' if lag<S else 'slow'
            counts['before '+key] += 1
            if lag-sum(a.gaps[:2])>=lead*MS:
                counts[key] += 1
                slot.cue = 1 if a.contrast>0 else -1
                eligible.append(slot)
    for j,item in enumerate(sorted(eligible,key=lambda a:a.time)):
        item.parity = j%2
    counts['chains'] = len(chains)
    counts['eligible'] = len(eligible)
    return chains,counts


@dataclass
class Design:
    positive: int
    transitions: tuple
    pins: tuple
    cue: tuple
    parity: tuple


def design(chain,mode):
    bits = [x.bit for x in chain]
    tr = Counter(zip(bits,bits[1:]))
    transitions = tuple(tr[u,v] for u,v in product(range(2),repeat=2))
    if mode in ('counts','loose'):
        transitions = ()
    pins = tuple(x.bit if mode!='loose' and (x.locked or j in (0,len(chain)-1))
                 else -1 for j,x in enumerate(chain))
    return Design(sum(bits),transitions,pins,tuple(x.cue for x in chain),
                  tuple(x.parity for x in chain))


def calibrated(d):
    # Accumulate +bit or -bit rather than agreement. Remove all fixed
    # positions and a further constant per chain. Never use a realized score.
    n = len(d.cue)
    start = (-1,d.positive,d.transitions,0,0)
    states = {start:(1,0,0)}
    for j,(pin,cue,parity) in enumerate(zip(d.pins,d.cue,d.parity)):
        new = {}
        for (u,p,tr,s,t),(count,ones,zeros) in states.items():
            for v in (0,1) if pin<0 else (pin,):
                if not 0<=p-v<=n-j-1:
                    continue
                rest = tr
                if j and tr:
                    i = 2*u+v
                    if not tr[i]:
                        continue
                    rest = tr[:i]+(tr[i]-1,)+tr[i+1:]
                a = cue*v if pin<0 else 0
                state = (v,p-v,rest,s+a,t+parity*a)
                c,y,z = new.get(state,(0,0,0))
                new[state] = c+count,y|ones|(v<<j),z|zeros|((1-v)<<j)
        states = new
    out = Counter()
    one = zero = 0
    for (_,p,tr,s,t),(count,y,z) in states.items():
        assert not p and not any(tr)
        out[s,t] += count
        one |= y
        zero |= z
    assert out
    return out,one & zero


def verify_small(d):
    # Independent exhaustive enumeration with the same nuisance totals.
    gaps = [i for i,pin in enumerate(d.pins) if pin<0]
    values = list(d.pins)
    out = Counter()
    any1 = any0 = 0
    for plus in combinations(gaps,d.positive-d.pins.count(1)):
        for i in gaps:
            values[i] = int(i in plus)
        if d.transitions:
            tr = Counter(2*u+v for u,v in zip(values,values[1:]))
            if tuple(tr[u] for u in range(4))!=d.transitions:
                continue
        v = sum(d.cue[i] for i in plus)
        w = sum(d.cue[i] for i in plus if d.parity[i])
        out[v,w] += 1
        for i in gaps:
            if values[i]:
                any1 |= 1<<i
            else:
                any0 |= 1<<i
    return out,any1 & any0


def combine(masses):
    result = Counter({(0,0):1})
    for mass in masses:
        tmp = Counter()
        for (s,t),x in result.items():
            for (u,v),y in mass.items():
                tmp[s+u,t+v] += x*y
        result = tmp
    return result


def power(hist,multiplier,sign=1,subset=None):
    # Zero multiplier denotes the limit on the maximizing paths.
    ref,alt = Counter(),Counter()
    def exponent(s,t):
        return sign*(s if subset is None else t if subset else s-t)
    low = min(exponent(*point) for point in hist)
    high = max(exponent(*point) for point in hist)
    for (s,t),count in hist.items():
        u = exponent(s,t)
        ref[sign*s] += count
        alt[sign*s] += count*(multiplier**(u-low) if multiplier else int(u==high))
    left = Fraction(sum(ref.values()),20)
    hit = 0
    for k in sorted(ref,reverse=True):
        used = min(left,ref[k])
        hit += Fraction(used,ref[k])*alt[k]
        left -= used
    assert not left
    return hit/sum(alt.values())


def span(hist):
    return max(a for a,b in hist)-min(a for a,b in hist)


def day(data,tag,mode,support):
    chains,summary = enrol(data,tag,mode,support if mode=='bins' else None)
    all_mass = []
    for chain in chains:
        d = design(chain,mode)
        mass,movable = calibrated(d)
        if d.pins.count(-1)<=12:
            assert (mass,movable)==verify_small(d)
        targets = sum(1<<j for j,x in enumerate(d.cue) if x)
        summary['vary'] += movable.bit_count()
        summary['exposed'] += (movable & targets).bit_count()
        summary['ends'] += sum(bool(d.cue[j]) for j in {0,len(chain)-1})
        if mode=='loose':
            n,p = len(chain),d.positive
            a,b = d.cue.count(1),d.cue.count(-1)
            assert sum(mass.values())==comb(n,p)
            assert span(mass)==sum(min(k,n-k,p,n-p) for k in (a,b))
            if movable & targets:
                summary['mixed'] += int(a*b>0)
                if tag in LATE or tag in ALT:
                    print('loose component',tag,n,min(p,n-p),a+b,min(a,b),span(mass))
        all_mass.append(mass)
    return combine(all_mass),summary


def assay(data,tags,mode,support):
    panels = [day(data,t,mode,support) for t in tags]
    hist = combine(h for h,_ in panels)
    totals = sum((c for _,c in panels),Counter())
    columns = ('wearer','slots','chains','locks','before fast','before slow','fast','slow',
               'eligible','ends','vary','exposed','mixed')
    def nums(c):
        return ' '.join(str(c[k]) for k in columns)
    print(mode,tags[0],len(tags),nums(totals))
    if mode=='plan':
        for name,(h,c) in zip(tags,panels):
            print(name,nums(c),'width',span(h),'paths',sum(h.values()))
    print('paths, dates with variation, width',sum(hist.values()),
          sum(span(h)>0 for h,_ in panels),span(hist))
    def fmt(x):
        return '%.8f'%float(x)
    for sign in (1,-1):
        ps = [power(hist,m,sign) for m in (1,2,4,0)]
        assert ps[0]==Fraction(1,20)
        print('match' if sign==1 else 'avoid',*(fmt(v) for v in ps))
    if mode=='plan':
        drop = [power(combine(h for j,(h,_) in enumerate(panels) if i!=j),2)
                for i in range(len(panels))]
        print('drop one',*(fmt(v) for v in drop))
        print('alternate cues',*(fmt(power(hist,2,subset=k)) for k in (0,1)))
    if mode=='loose':
        print('any law M2 upper',Fraction(2**span(hist),19+2**span(hist)))
    return hist,totals,sum(span(h)>0 for h,_ in panels)


def main(root):
    data = records(root)
    bins = defaultdict(set)
    for tag in TRAIN:
        for c in enrol(data,tag,'plan')[0]:
            for x in c:
                bins[x.bucket].add(x.bit)
    support = {k for k,v in bins.items() if len(v)==2}
    print('wearer slots chains locks fast/slow before and after A3 eligible endpoints',
          'movable exposed-movable mixed-direction chains (loose only)')
    for mode in ('plan','sizes','counts','tight','bins','loose'):
        for tags in (TRAIN,LATE,ALT,TRAIN+LATE) if mode=='plan' else (LATE,ALT,TRAIN):
            hist,counts,varying = assay(data,tags,mode,support)
            if mode=='plan' and tags==LATE:
                if power(hist,2)<Fraction(4,5) or varying<5:
                    print('Stop at calibration. No test of observed agreement.')


if __name__=='__main__':
    main(Path(sys.argv[1]))
