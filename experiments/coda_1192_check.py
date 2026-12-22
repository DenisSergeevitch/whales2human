"""Rebuild T-1192 as a date-weighted table. TV = one minus shared mass."""
from collections import Counter, defaultdict
from csv import DictReader
from datetime import datetime
from decimal import Decimal as D, getcontext
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

getcontext().prec = 48


def read(path):
    if sha256(path.read_bytes()).hexdigest() != '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf':
        raise ValueError('Unexpected version')
    seen = defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for r in DictReader(f):
            try:
                d = datetime.strptime(r['date'],'%Y-%m-%d').date()
            except ValueError:
                continue
            clan, place, kind = r['clan_name'], r['loc'], r['coda_type']
            if str(d.year) != r['year'] or any(
                    s in ('','NA','#N/A') for s in [place,clan,kind]) or 'NOISE' in kind:
                continue
            n = int(r['nclicks'])
            if n not in range(3,11):
                continue
            gaps = [D(r['ICI'+str(i)]) for i in range(1,n)]
            if any(x <= 0 for x in gaps):
                continue
            match = any(all(abs(a-b) < D('.002') for a,b in zip(gaps,g)) for g in seen[n,d])
            if not match:
                seen[n,d].append(gaps)
            yield (d.year,place,clan),n <= 5,d,(n,kind),match


def tv(a,b):
    return D(1) - sum(min(a[k],b[k]) for k in a.keys() & b.keys())


def mix(rows):
    total = Counter()
    for r in rows:
        total.update(r)
    return {k:x/len(rows) for k,x in total.items()}


def fmt(values):
    return ' '.join(f'{float(x):.9f}' for x in values)


def verify(raw, screen):
    rows = [r for r in raw if not screen or not r[-1]]
    counts = Counter((c,s,d) for c,s,d,t,_ in rows)
    days = Counter((c,s) for c,s,d in counts)
    p = defaultdict(Counter)
    for c,s,d,t,_ in rows:
        p[c,s][t] += D(1)/(counts[c,s,d]*days[c,s])
    cells = {c for c,_ in p}
    first = {a:min(y for y,b,c in cells if b==a) for _,a,_ in cells}
    complete = {c for c in cells if (c,True) in p and (c,False) in p}
    scores = defaultdict(list)
    for c in sorted(complete):
        y,a,g = c
        if first[a] != y:
            continue
        options = [k for k in complete if k[0] < y and k[1] != a]
        own = [k for k in options if k[2] == g]
        if not own or len(options) < 2:
            continue
        def recent(k):
            return -k[0], k[1], k[2]
        def nearest(group):
            # Ignore rounding at the last digits of decimal divisions.
            return min(group,key=lambda k:(round(tv(p[k,True],p[c,True]),32),recent(k)))
        def loss(k):
            return tv(p[k,False],p[c,False])
        def pooled(keys):
            return tv(p[c,False],mix([p[k,False] for k in keys]))
        pick, within = nearest(options), nearest(own)
        v = (loss(pick),pooled(own),pooled(options),loss(min(options,key=recent)),
             mean(map(loss,options)),loss(within))
        print('case',*c,len(options),len(own),*pick,*within,fmt(v))
        scores[a].append(v)
    total = [sum(row[i]/len(group) for group in scores.values() for row in group)/len(scores)
             for i in range(6)]
    print('total',sum(map(len,scores.values())),len(scores),fmt(total))


if __name__ == '__main__':
    raw = list(read(Path(sys.argv[1])))
    for screen in (True,False):
        verify(raw,screen)
