"""Two records of one completed call. No role, source or listener inference.

Usage: python -I compare.py RETAGGED PAIRS
All outputs are aggregate statistics. Standard library only.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import csv
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import registry


SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
LINKS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
SUFFIXES, GUARDS = registry.rules()
DATES = {f'date {i}':s for i,s in enumerate(SUFFIXES,1)}
GROUPS = {'encounter 1': (1, 0, 0), 'encounter 2': (0, 1, 1), 'pooled': (2, 1, 1)}
CUT = Q(1,4)
SMALL = Q(15)


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('input digest mismatch')
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return dict(enumerate(csv.DictReader(stream),2))


def start_sets(records, day):
    stamp = DATES[day]
    a, b = [], []
    missing = 0
    omit = 0
    for i, row in records.items():
        key = row['Tag'].strip()
        if not key.endswith((stamp+'a', stamp+'b')):
            continue
        try:
            t = Q(row['TsTo'])
        except ValueError:
            missing += 1
            continue
        bounds = GUARDS.get(key[-4:])
        if bounds and bounds[0] <= t <= bounds[1]:
            omit += 1
            continue
        (a if key.endswith('a') else b).append((t,i))
    print(day, 'A B missing clock-excluded', len(a), len(b), missing, omit)
    segments = [a]
    if stamp+'a' in GUARDS:
        lower,upper = GUARDS[stamp+'a']
        segments = [[p for p in a if p[0] < lower], [p for p in a if p[0] > upper]]
    return segments,b


def match(records, day):
    # This function accesses starts and tag labels only.
    segments, b = start_sets(records, day)
    proposals = {shift:[] for shift in (0,-30,30)}
    for a in segments:
        offsets = [(u-t,i,j) for t,i in a for u,j in b]
        counts = Counter(round(d) for d,_,_ in offsets)
        size = max(counts.values(), default=0)
        modes = [k for k,v in counts.items() if v == size]
        if size < 5 or len(modes) != 1:
            print('unsupported segment', len(a), 'bin size', size, 'ties', len(modes))
            continue
        center = median(d for d,_,_ in offsets if round(d) == modes[0])
        print('supported segment', len(a), 'bin size', size)
        for shift, rows in proposals.items():
            rows.extend((i,j) for d,i,j in offsets if abs(d-center-shift) <= CUT)
    out = {}
    for shift, rows in proposals.items():
        degrees = Counter(k for pair in rows for k in pair)
        out[shift] = [(i,j) for i,j in rows if degrees[i] == 1 and degrees[j] == 1]
        print('shift proposed unique unmatched-A unmatched-B',shift,len(rows),len(out[shift]),
              sum(map(len,segments))-len(out[shift]),len(b)-len(out[shift]))
    return out


def vector(row, n):
    if Q(row['nClicks']) != n:
        return ()
    try:
        g = tuple(1000*Q(row['ICI'+str(i)]) for i in range(1,n))
    except ValueError:
        return ()
    return g if min(g) > 0 else ()


def second(a, b):
    d = [x-y for x,y in zip(a,b)]
    return tuple(x-2*y+z for x,y,z in zip(d,d[1:],d[2:]))


def select(records, choices, links, n):
    by_filter = {k:[] for k in ('primary','intersection','screened')}
    ghosts = []
    for day, match_map in zip(DATES,choices):
        shifted = {}
        for shift, pairs in match_map.items():
            rows = []
            for i,j in pairs:
                a,b = vector(records[i],n),vector(records[j],n)
                if a and b:
                    rows.append((a,b,frozenset((i,j)) in links))
            if shift:
                shifted[shift] = len(rows)
                continue
            short = sum(min(a+b) < SMALL for a,b,_ in rows)
            copied = sum(a == b for a,b,_ in rows)
            print(day,'clicks',n,'target pairs / rejected incl other lengths, short, identical',
                  len(rows), len(pairs)-len(rows), short, copied)
            for key, data in by_filter.items():
                data.append([second(a,b) for a,b,agree in rows if
                            key == 'primary' or (key == 'intersection' and agree) or
                            (key == 'screened' and min(a+b) >= SMALL and a != b)])
        print('shifted usable -30 +30', shifted[-30], shifted[30])
        ghosts.append(shifted)
    main = by_filter['primary']
    enough = all(len(x) >= 2 for x in main)
    for indices in ((0,), (1,2)):
        count = sum(len(main[i]) for i in indices)
        enough &= count >= 10 and all(sum(ghosts[i][s] for i in indices) < count for s in (-30,30))
    print('support', enough)
    return by_filter, enough


def covariance(rows):
    n = len(rows)
    if n < 2:
        return None
    cols = list(zip(*rows))
    return {(i,j):(sum(x*y for x,y in zip(a,b))-sum(a)*sum(b)/n)/(n-1)
            for i,a in enumerate(cols) for j,b in enumerate(cols) if j>=i}


def average(covs, weights):
    active = [(matrix,w) for matrix,w in zip(covs,weights) if matrix and w]
    if not active:
        return None
    return {k:sum(s[k]*w for s,w in active)/sum(w for _,w in active)
            for k in active[0][0]}


def vw(matrix):
    return matrix[0,0],matrix[1,1],-matrix[0,1]


def limits(matrix):
    v,w,r = vw(matrix)
    return (Q(0),(10*r-3*v-3*w)/36), (r/9,(3*v-r)/18,(3*w-r)/18)


def margins(matrix):
    lower, upper = limits(matrix)
    return [lower[1]]+[b-a for a in lower for b in upper]


def ratio(matrix):
    v,w,r = vw(matrix)
    p,q = v+w-2*r,v+w+2*r
    if not p:
        return 'infinite 0.333333' if q else 'undefined'
    k = q/p
    if k <= 4:
        return f'{float(k):.6f} outside k>4 test'
    rho = (k-1)*(k-4)/(3*k*k-5*k-4)
    return show([k,rho])


def show(values):
    return ' '.join(f'{float(v):+.8f}' for v in values)


def omit(tables):
    # Each margin is linear. Select its separate worst case per date.
    choices = []
    for rows in tables:
        candidates = [margins(covariance(rows))]
        if len(rows) > 2:
            candidates += [margins(covariance(rows[:j]+rows[j+1:])) for j in range(len(rows))]
        choices.append(tuple(map(min, zip(*candidates))))
    passed = True
    for group, weights in GROUPS.items():
        worst = [sum(w*x for w,x in zip(weights,col))/sum(weights) for col in zip(*choices)]
        print(group, 'minimum raw lower, then six width inequalities', show(worst))
        passed &= worst[0] > 0 and min(worst[1:]) >= 0
    return passed

def basis(n):
    rows = []
    for i in range(n-3):
        rows.append([Q(0)]*i + list(map(Q,(-1,3,-3,1))) + [Q(0)]*(n-i-4))
    return {(i,j):[a*b for a,b in zip(u,v)] for i,u in enumerate(rows)
            for j,v in enumerate(rows) if j>=i}


def reduce_system(matrix, values):
    n = len(next(iter(matrix.values())))
    augmented = [list(row)+[values[k]] for k,row in matrix.items()]
    h = 0
    for j in range(n):
        pos = next((i for i in range(h,len(augmented)) if augmented[i][j]),None)
        if pos is None:
            continue
        augmented[h],augmented[pos] = augmented[pos],augmented[h]
        first = augmented[h][j]
        augmented[h] = [v/first for v in augmented[h]]
        for i,row in enumerate(augmented):
            if i != h and row[j]:
                augmented[i] = [v-row[j]*u for v,u in zip(row,augmented[h])]
        h += 1
    return h, [r[-1] for r in augmented[h:]], [r[-1] for r in augmented[:h]]


def vertices(matrix, values):
    """Nonnegative solutions with at most rank positive components."""
    n = len(next(iter(matrix.values())))
    rank, errors, _ = reduce_system(matrix,values)
    if any(errors):
        return []
    output = []
    for subset in combinations(range(n),rank):
        narrow = {k:[row[j] for j in subset] for k,row in matrix.items()}
        h, err, vals = reduce_system(narrow,values)
        if h == rank and not any(err) and min(vals)>=0:
            ans = [Q(0)]*n
            for j,value in zip(subset, vals):
                ans[j] = value
            output.append(ans)
    return output


def report(n, data):
    full = all(len(x) >= 2 for x in data)
    covs = [covariance(rows) for rows in data]
    panels = list(zip(DATES,covs))
    for label,weights in GROUPS.items():
        if label == 'pooled' and sum(bool(s) for s in covs[1:]) == 1:
            weights = (1,1,1)
        panels.append((label,average(covs,weights)))
    passed = full
    for label,s in panels:
        if s is None:
            print(label, 'insufficient observations')
            continue
        design = basis(n)
        rank, errors, _ = reduce_system(design,s)
        vtx = vertices(design,s)
        print(label,'rank',rank,'fits',bool(vtx))
        if n == 5:
            print('upper triangle',show(s.values()))
            lo,hi = limits(s)
            a,b = max(lo),min(hi)
            assert bool(vtx) == (a <= b)
            if vtx:
                assert a == min(r[2] for r in vtx) and b == max(r[2] for r in vtx)
            print('L H, k rho',show([a,b]),ratio(s))
            if label in GROUPS:
                passed &= 0 < a <= b
        else:
            print('constraints residuals', show(errors))
            if n == 6:
                delta = 3*s[1,1]+s[0,1]+s[1,2]-5*s[0,2]
                assert bool(delta) == any(errors)
                print('identity', show([delta]))
            if n == 7 and vtx:
                print('variances', show(vtx[0]))
    return passed


def synthetic():
    for k in (5,6,7):
        model = basis(k)
        variances = list(range(1,k+1))
        obs = {key:sum(x*y for x,y in zip(row,variances)) for key,row in model.items()}
        rank, res, _ = reduce_system(model,obs)
        assert not any(res) and rank == {5:3, 6:5, 7:7}[k]
        paths = vertices(model,obs)
        assert paths
        if k == 7:
            assert paths == [variances]
        print('synthetic', k, 'rank', rank, 'number of constraints',len(res))


def main():
    synthetic()
    path, other = map(Path,sys.argv[1:])
    records = read(path,SOURCE)
    choices = [match(records,d) for d in DATES]
    links = {frozenset((int(r['line']),int(r['other_line'])))
             for r in read(other,LINKS).values() if r['table']=='S19A'}
    for n in (5,6,7):
        filters, supported = select(records, choices, links, n)
        ok = supported
        for key,data in filters.items():
            print('selection',key,n,'counts',*[len(rows) for rows in data])
            ok &= report(n,data)
        if n == 5:
            if all(len(x)>=2 for x in filters['primary']):
                ok &= omit(filters['primary'])
            print('stable positive bound',ok)


if __name__ == '__main__':
    main()
