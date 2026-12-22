"""T-1221 independent reconstruction using moments and direct squared errors."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

DIGESTS = ('96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
           '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71')


def read(path,med):
    if sha256(path.read_bytes()).hexdigest()!=DIGESTS[med]:
        raise ValueError('Wrong table')
    seen = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            try:
                if med:
                    d = date(*(int(row[k]) for k in ('year','month','day')))
                    m,j,y = map(int,row['date'].split('/'))
                    assert d==date(y,m,j)
                else:
                    d = date.fromisoformat(row['date'])
            except ValueError:
                continue
            if str(d.year)!=row['year']:
                continue
            n = int(row['nclicks'])
            t = row['codatype' if med else 'coda_type']
            if n not in [4,5,6] or 'NOISE' in t or any(
                    k in ['','NA','#N/A'] for k in [row['loc'],row.get('clan_name','ok'),t]):
                continue
            v = [Decimal(row['ICI'+str(j)]) for j in range(1,n)]
            if not all(x>0 for x in v):
                continue
            dup = any(max(abs(x-y) for x,y in zip(v,w))<Decimal('.002') for w in seen[d,n])
            if not dup:
                seen[d,n].append(v)
            yield d,t,[int(x*10**9) for x in v],dup


def moment(values):
    a = list(values)
    return F(sum(x*x for x in a),len(a))-F(sum(a),len(a))**2


def rank(table):
    ratio,variance = [],[]
    m = len(next(iter(table.values()))[0])
    for i in range(m):
        rows = [[q[i] for q in v] for v in table.values()]
        between = moment([F(sum(x),len(x)) for x in rows])
        within = sum(map(moment,rows))/len(rows)
        ratio.append(between/(within+10**12))
        variance.append(moment(x for r in rows for x in r))
    def ends(x):
        return x.index(max(x)),m-1-x[::-1].index(min(x))
    return ends(ratio),ends(variance)


def fmt(v):
    return ' '.join(f'{float(x):.9f}' for x in v)


def evaluate(x,t,prototypes,goal,alt):
    def vote(vector):
        # Compare cost numerator / count squared by cross multiplication.
        hits = total = 0
        low,den = 0,1
        for label,n,sums in prototypes:
            num = sum((n*z-y)**2 for z,y in zip(vector,sums))
            if total==0 or num*den<low*n*n:
                hits,total,low,den = 0,0,num,n*n
            if num*den==low*n*n:
                hits += t==label
                total += 1
        return F(hits,total)
    def reconstruct(v,bins):
        code = min(bins-1,(bins*v)//640000000)
        return 320000000*(2*code+1)//bins
    uniform = [reconstruct(v,16) for v in x]
    out = {}
    for i,a in enumerate(x):
        for j,b in enumerate(x):
            if i==j:
                continue
            q = uniform.copy()
            q[i] = reconstruct(a,32)
            q[j] = reconstruct(b,8)
            out[i,j] = vote(q)
    return out[goal],vote(uniform),out[alt],sum(out.values())/len(out),vote(x)


def verify(rows,s,year,screen):
    active = [(d,t,v) for d,t,v,copy in rows if not screen or not copy]
    train = [(d,t,v) for d,t,v in active if d.year<year]
    scored = defaultdict(list)
    rare = set()
    for n in (4,5,6):
        refs = defaultdict(list)
        dates = defaultdict(set)
        for d,t,v in train:
            if len(v)==n-1:
                refs[t].append(v)
                dates[t].add(d)
        refs = {t:v for t,v in refs.items() if len(v)>=5 and len(dates[t])>=2}
        if len(refs)<3:
            continue
        goal,alt = rank(refs)
        print('scheme',s,screen,n,len(refs),*goal,*alt,'bits',2+4*(n-1),'header',{4:3,5:4,6:5}[n])
        rare.update((n,t) for count,t in sorted((len(v),t) for t,v in refs.items())[:len(refs)//2])
        prototypes = [(t,len(v),list(map(sum,zip(*v)))) for t,v in refs.items()]
        for d,t,v in active:
            if d.year>=year and len(v)==n-1 and t in refs:
                scored[n,t,d].append((evaluate(v,t,prototypes,goal,alt),int(max(v)>=640000000)))
        for (m,t,d),v in sorted(scored.items()):
            if m==n:
                print('day',s,screen,n,t,d,len(v),fmt(sum(z)/len(v) for z in zip(*(x for x,_ in v))))
    N = sum(map(len,scored.values()))
    print('counts',s,screen,len(train),len(active)-len(train),N,
          len({k[:2] for k in scored}),len({k[2] for k in scored}),sum(o for v in scored.values() for x,o in v))
    for label in ('all','rare'):
        cells = {k:rows for k,rows in scored.items() if label=='all' or k[:2] in rare}
        days = Counter(k[:2] for k in cells)
        types = Counter(n for n,t in days)
        totals = [F(0)]*5
        for (n,t,d),group in cells.items():
            divisor = len(types)*types[n]*days[n,t]*len(group)
            for point,_ in group:
                for j,y in enumerate(point):
                    totals[j] += y/divisor
        print('summary',s,screen,label,fmt(totals))


if __name__=='__main__':
    for med,(source,year) in enumerate((('S02',2000),('S782M',2010))):
        raw = list(read(Path(sys.argv[med+1]),med))
        for drop in (True,False):
            verify(raw,source,year,drop)
