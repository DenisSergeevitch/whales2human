"""Bounds on the time between a click's arrival at a site and a later emission.
Standard library only. Exact stored times in milliseconds.
"""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import accumulate, combinations, product
from pathlib import Path
import sys

PIN = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
ERRORS = (F(1,10),F(1,4),F(1,2),1,2,5,10)
RADII = (0,5,10,15,20)
SETTINGS = [(1,10),(5,15),(F(5,2),15)]
RATE = F(1,10000)
C = F(3,2)      # static witness, metres per ms
V = F(1385,1000)  # speed floor less motion allowance


@dataclass(frozen=True,eq=False)
class Call:
    line: int
    tag: str
    rec: str
    credit: str
    t: tuple

    @property
    def day(self):
        return self.tag[2:5]


def load(path):
    if not __debug__ or path.is_symlink() or not path.is_file() or path.stat().st_size>3_000_000:
        raise ValueError('check interpreter and input')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError('check table version')
    tags,records = defaultdict(list),defaultdict(list)
    counts = Counter()
    for i,r in enumerate(DictReader(StringIO(raw.decode())),2):
        tag = r['Tag']
        tags[tag]
        n = int(r['nClicks'])
        counts['rows']+=1
        gaps = [1000*F(r['ICI'+str(j)]) for j in range(1,min(n,41))]
        if n>41 or any(g<=0 for g in gaps):
            continue
        times = tuple(accumulate(gaps,initial=1000*F(r['TsTo'])))
        x = Call(i,tag,r['REC'],r['Focal'],times)
        records[x.rec].append(x)
        counts['complete']+=1
        if n>=4:
            counts['four']+=1
            tags[tag].append(x)
    print('input',counts,len(tags),'tags')
    return tags,records


def matched(tags):
    broad,close = {},{}
    for a,b in combinations(sorted(tags),2):
        if a[2:5]!=b[2:5]:
            continue
        rows = tags[a]+tags[b]
        gaps = {x:[j-i for i,j in zip(x.t,x.t[1:])] for x in rows}
        all_pairs,strict = [],[]
        for x,y in product(tags[a],tags[b]):
            if len(x.t)!=len(y.t):
                continue
            d = max(abs(p-q) for p,q in zip(gaps[x],gaps[y]))
            if d<=2:
                all_pairs.append((x,y))
            if d<1:
                strict.append((x,y))
        def unique(pool):
            degree = Counter(v for edge in pool for v in edge)
            return [edge for edge in pool if all(degree[z]==1 for z in edge)]
        broad[a,b] = unique(all_pairs)
        freq = Counter(round((y.t[0]-x.t[0])/1000) for x,y in strict)
        if max(freq.values(),default=0)>=5:
            mode,support = freq.most_common(1)[0]
            assert list(freq.values()).count(support)==1
            close[a,b] = unique([(x,y) for x,y in strict if abs(y.t[0]-x.t[0]-mode*1000)<=1500])
    print('broad',sum(map(len,broad.values())),'narrow',{k:len(v) for k,v in close.items()})
    return broad,close


def gaps(pair,k=0,j=0):
    x,y = pair
    return tuple(b.t[j]-a.t[k] for a,b in zip(x,y))


def roster(tags):
    wide,narrow = matched(tags)
    overlaps,limited = [],[]
    for links in wide.values():
        for x,y in combinations(sorted(links,key=lambda link:link[0].t[0]),2):
            if x[0].t[0]<y[0].t[0]<x[0].t[-1]:
                a,b = gaps((x,y))
                assert x[1].t[0]<y[1].t[0]<x[1].t[-1] and abs(a-b)<=100
                overlaps.append((x,y))
    assert len(overlaps)==26 and sum(map(len,wide.values()))==308
    for links in narrow.values():
        good = [pair for pair in links if {r.credit for r in pair}=={'0.0','1.0'}]
        for x,y in combinations(sorted(good,key=lambda link:sum(c.t[0] for c in link)),2):
            if x[0].credit==y[0].credit or max(map(abs,gaps((x,y))))>500:
                continue
            if x[0].credit=='0.0':
                x,y = x[::-1],y[::-1]
            limited.append((x,y))
    print('overlaps',Counter(p[0][0].day for p in overlaps),'close',len(limited))
    for p in limited:
        d = gaps(p)
        print('close',*[c.line for link in p for c in link],list(map(float,d)),float(sum(d)/2))
    return overlaps,limited


def one(g,e,r):
    # The physical rate is positive even at the lower clock bound.
    limits = [(g+u)/(1+q) for u,q in product((-2*e,2*e),(-RATE,RATE))]
    return min(limits)-2*r/V,max(limits)+r/V


def window(pair,k,j,e,r,side=None):
    vals = [one(g,e,r) for g in gaps(pair,k,j)]
    if side is not None:
        return vals[side]
    return min(z[0] for z in vals),max(z[1] for z in vals)


def budget(pair,e,r,j=0,start=0,side=None):
    slots = [window(pair,k,j,e,r,side) for k in range(start,len(pair[0][0].t))]
    assert all(x>u and y>v for (x,y),(u,v) in zip(slots,slots[1:]))
    # Strictly earlier arrival, including equality as a boundary only.
    return sum(a>0 for a,b in slots),sum(b>0 for a,b in slots)


def critical(pair,k,e):
    a,b = window(pair,k,0,e,0)
    return max(0,a*V/2),max(0,-b*V)


def construct(pair,e,full=True):
    # A and B have unit rates. X at A. Y emits and receives r past B.
    # u,w are true B-minus-A lags for X,Y, respectively.
    intervals = []
    for a,b in pair:
        d = [v-t for t,v in zip(a.t,b.t)]
        if not full:
            d = d[:1]
        intervals.append((max(d)-2*e,min(d)+2*e))
    if any(p>q for p,q in intervals):
        return None
    u,w = intervals[0][1],intervals[1][0]
    if u<w:
        return None
    sep = C*(u-w)/2
    offset = (u+w)/2
    x,y = pair
    bx = [min(v+e,t+e+u) for t,v in zip(x[0].t,x[1].t)]
    by = [max(v-e,t-e+w) for t,v in zip(y[0].t,y[1].t)]
    if not full:
        bx,by = bx[:1],by[:1]
    return sep,offset,bx,by


def evaluate(pair,e,r,witness):
    sep,offset,bx,by = witness
    # Forward check all marks on both receivers using one time origin.
    tx = [t-offset-sep/C for t in bx]
    ty = [t-offset-r/C for t in by]
    for (a,b),source,events in zip(pair,(0,sep+r),(tx,ty)):
        assert all(t<s for t,s in zip(events,events[1:]))
        for side,receiver,h in [(a,0,0),(b,sep,offset)]:
            assert all(abs(t+abs(source-receiver)/C+h-z)<=e for t,z in zip(events,side.t))
    return ty[0]-tx[0],ty[0]-tx[0]-(sep+r)/C,tx[0]-ty[0]-(sep+r)/C


def clean(pair,k,j,e,recs):
    for link,i in zip(pair,(k,j)):
        for call in link:
            for y in recs[call.rec]:
                if y!=call and any(abs(t-call.t[i])<=2*e for t in y.t):
                    return False
    return True


def values(xs):
    return [round(float(x),6) for x in xs]


def close_study(p,recs):
    print('case',p[0][0].day,[x.line for link in p for x in link])
    for e in ERRORS:
        solo,whole = (construct(p,e,mode) for mode in (False,True))
        def radius(w):
            if w is None:
                return None
            return round(float(max(0,w[3][0]-w[2][0])*C/2),6)
        print('error',float(e),'outer first,second critical',
              values(critical(p,0,e)),values(critical(p,1,e)),
              'static first/full',radius(solo),radius(whole))
        print('grid',[(r,budget(p,e,r)) for r in RADII])
        if whole:
            print('static separation',values(whole[:1]),'emission and two margins',
                  [values(evaluate(p,e,r,whole)) for r in RADII])
    for e,r in SETTINGS:
        print('sensitivity',e,r,'near A/B/either',
              [(budget(p,e,r,side=side),values(window(p,0,0,e,r,side))) for side in (0,1,None)],
              'Y2',budget(p,e,r,j=1),'X2',budget(p,e,r,start=1))
        print('rank bounds and no competitor',
              [(values(window(p,k,0,e,r)),clean(p,k,0,e,recs)) for k in range(len(p[0][0].t))])


def overlap_study(pairs,recs):
    for e in ERRORS:
        for r in RADII:
            counts = Counter(budget(p,e,r) for p in pairs)
            print('overlap',float(e),r,dict(sorted(counts.items())))
    days = sorted({p[0][0].day for p in pairs})
    for e,r in SETTINGS:
        for p in pairs:
            status = [budget(p,e,r,side=t) for t in (0,1,None)]
            print('one',e,r,p[0][0].day,[t.line for col in p for t in col],status,
                  'no competitor',all(clean(p,k,0,e,recs) for k in (0,1)),
                  'X2',budget(p,e,r,start=1),'Y2',budget(p,e,r,j=1))
        for d in days:
            same = [p for p in pairs if p[0][0].day==d]
            rest = [p for p in pairs if p[0][0].day!=d]
            for label,pool in [('date',same),('omit',rest)]:
                dist = Counter(budget(p,e,r) for p in pool)
                print(label,d,e,r,'exactly one',dist[1,1],'among',len(pool),
                      'at least two',sum(m for (a,b),m in dist.items() if a>=2),
                      'guarded one',sum(budget(p,e,r)==(1,1) and
                                        all(clean(p,k,0,e,recs) for k in (0,1)) for p in pool))


if __name__=='__main__':
    tags,recs = load(Path(sys.argv[1]))
    wide,close = roster(tags)
    assert sorted(sum(gaps(p))/2 for p in close)==list(map(F,['27.50','62.55','172.85']))
    for p in close:
        close_study(p,recs)
    overlap_study(wide,recs)
