"""Direct range check and independent static construction, with S19A only."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
import sys

DIGEST = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
# Alphabetical a, b tags in the two nearby excerpts.
SHORT = ((2675,2745),(2676,2746))
SECOND = ((2684,2754),(2685,2755))
OTHER = ((2705,2614),(2706,2615))


def annotations(f):
    if not __debug__ or f.is_symlink() or not f.is_file() or f.stat().st_size>3_000_000:
        raise ValueError('check input')
    raw = f.read_bytes()
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('wrong version')
    data = dict(enumerate(DictReader(StringIO(raw.decode())),2))
    ts,group = {},defaultdict(list)
    for i,r in data.items():
        n = int(r['nClicks'])
        if 4<=n<=41:
            xs = [1000*Q(r['TsTo'])]
            for j in range(1,n):
                xs.append(xs[-1]+1000*Q(r['ICI'+str(j)]))
            if all(p<q for p,q in zip(xs,xs[1:])):
                ts[i] = xs
                group[r['Tag'][:5],n].append(i)
    return data,ts,group


def independent():
    hits = defaultdict(list)
    for group in groups.values():
        for i,j in combinations(group,2):
            a,b = sorted((i,j),key=lambda x:rows[x]['Tag'])
            ta,tb = rows[a]['Tag'],rows[b]['Tag']
            if ta==tb:
                continue
            lag = [y-x for x,y in zip(times[a],times[b])]
            if all(abs(y-x)<=2 for x,y in zip(lag,lag[1:])):
                hits[ta,tb].append((a,b))
    cases = []
    for edges in hits.values():
        degrees = Counter(x for p in edges for x in p)
        links = [(i,j) for i,j in edges if degrees[i]==degrees[j]==1]
        for (i,j),(u,v) in combinations(sorted(links,key=lambda x:times[x[0]][0]),2):
            if times[i][0]<times[u][0]<times[i][-1]:
                cases.append((i,j,u,v))
    assert len(cases)==26
    for e,r in [(1,10),(5,15),(Q('2.5'),15)]:
        counts = Counter()
        for i,j,u,v in cases:
            # Convert the physical tolerance to the worst allowed clock
            # scale, then compare directly to both recorded differences.
            tick = Q(10001,10000)*r/Q(1385,1000)
            l = h = 0
            for x,y in zip(times[i],times[j]):
                a,b = times[u][0]-x,times[v][0]-y
                l += min(a,b)>2*e+2*tick
                h += max(a,b)>-2*e-tick
            counts[l,h]+=1
        print('independent overlap check',e,r,dict(sorted(counts.items())))


def close_check(pair):
    (x,u),(y,v) = pair
    g,h = times[y][0]-times[x][0],times[v][0]-times[u][0]
    print('close check',x,'gaps',float(g),float(h))
    # With all X arrivals on B late by e and all Y arrivals early by e
    # at their FIRST marks, can fixed delays fit the remaining ranks?
    # Keep the lag at its observed onset. Split residuals symmetrically
    # on all *other* ranks, using no mark from another link.
    d = times[u][0]-times[x][0]
    f = times[v][0]-times[y][0]
    off = (d+f)/2
    distance = Q(3,4)*(d-f)
    assert distance>=0
    worst = max(abs(a-b-s)/2 for i,j,s in [(x,u,d),(y,v,f)]
                for b,a in zip(times[i],times[j]))
    print('residual with first lags',float(worst))
    for e in (1,5):
        assert worst<=e
        # The lower bound h-2e is therefore attained for the B gap.
        r = (h-2*e)*Q(3,4)
        em = g-2*e-(distance+r)/Q(3,2)
        assert em==(distance+r)/Q(3,2)
        print('static radius at',e,float(r))


def narrow_links():
    # Rebuild only the two April 1 excerpts, checking uniqueness across
    # the complete tag pair before restricting to the excerpts.
    pool = []
    for (day,n),indices in groups.items():
        if day!='sw091':
            continue
        for i,j in combinations(indices,2):
            x,y = sorted((i,j),key=lambda k:rows[k]['Tag'])
            if rows[x]['Tag']==rows[y]['Tag']:
                continue
            dt = [q-p for p,q in zip(times[x],times[y])]
            if max(abs(a-b) for a,b in zip(dt,dt[1:]))<1:
                pool.append((x,y,dt[0]))
    mode,n = Counter(round(d/1000) for x,y,d in pool).most_common(1)[0]
    assert n>=5
    near = [(a,b) for a,b,d in pool if abs(d-1000*mode)<=1500]
    freq = Counter(x for link in near for x in link)
    recs = {(rows[a]['REC'],rows[b]['REC']) for a,b in SHORT+SECOND}
    return sorted((a,b) for a,b in near if freq[a]==freq[b]==1
                  and (rows[a]['REC'],rows[b]['REC']) in recs
                  and {rows[a]['Focal'],rows[b]['Focal']}=={'0.0','1.0'})


def experiment(links,offset):
    # All times in ms. Source A is 10 ms left of tag A. Tag B is 5 ms
    # right of A, and source B 10 ms beyond its tag. Static geometry.
    print('links',len(links),'marks',sum(len(times[a]) for a,b in links))
    schedules = []
    for world in [0,1]:
        predicted = {}
        errs = []
        events = defaultdict(list)
        for a,b in links:
            source = -10 if rows[a]['Focal']=='1.0' else 15
            shift = world*({SHORT[0]:2,SHORT[1]:-2}.get((a,b),0))
            emission = []
            for ta,tb in zip(times[a],times[b]):
                t = (ta-abs(source)+tb-offset-abs(source-5))/2+shift
                emission.append(t)
                errs.extend([abs(t+abs(source)-ta),abs(t+abs(source-5)+offset-tb)])
            assert all(x<y for x,y in zip(emission,emission[1:]))
            events[source].append((emission[0],emission[-1]))
            predicted[a] = emission
        for periods in events.values():
            periods.sort()
        overlaps = sum(b>u for periods in events.values()
                       for (a,b),(u,v) in combinations(periods,2))
        t = predicted[SHORT[1][0]][0]-predicted[SHORT[0][0]][0]
        print('world',world,'max error',float(max(errs)),'over 5',sum(e>5 for e in errs),
              'self-overlap',overlaps,'separation',float(t),'forward/reverse',float(t-25),float(-t-25))
        schedules.append(predicted)
    for i in schedules[0]:
        assert len({b-a for a,b in zip(schedules[0][i],schedules[1][i])})==1


def joint(links):
    # Each corrected time in either world must be within 5 ms. The
    # two-world worst residual is |raw difference after paths|/2+|shift|.
    centers = []
    for a,b in links:
        delta = 5 if rows[a]['Focal']=='1.0' else -5
        shift = 2 if (a,b) in SHORT else 0
        for ta,tb in zip(times[a],times[b]):
            centers.append((tb-ta-delta,shift))
    ceiling = min(c-2*s for c,s in centers)
    floor = max(c+2*s for c,s in centers)
    print('common offset width at 5',float(20+ceiling-floor),
          'needed error',float((floor-ceiling)/4))
    experiment(links,(floor+ceiling)/2)


def sharp(links,r,late):
    # At B the earliest allowed start gap for Y in the shifted schedule
    # is 27.2 - 2*e. A signal travelling from A's source to B's source
    # needs 2*r/c more time than this local gap would assign.
    own = r/Q(3,2)
    heard = 5+2*own
    (x,u),(y,v) = SHORT
    e = (times[v][0]-times[u][0]-2*own+late)/2
    assert e>0
    # The two versions of a train, separated by shift, require each
    # first-world timestamp inside a 2*e-|shift| interval on each tag.
    shifts = {SHORT[0]:2,SHORT[1]:-2}
    constraints = []
    for a,b in links:
        s = shifts.get((a,b),0)
        delay = 5 if rows[a]['Focal']=='1.0' else -5
        for ta,tb in zip(times[a],times[b]):
            center = tb-ta-delay
            constraints.append((center-2*e+abs(s),center+2*e-abs(s)))
    lo = max(i for i,j in constraints)
    hi = min(j for i,j in constraints)
    print('offset',float(r),'late',float(late),'necessary',float(e),'clock width',float(hi-lo))
    if lo>hi:
        return
    clock = (lo+hi)/2
    def source(a):
        return -own if rows[a]['Focal']=='1.0' else 5+own
    schedules = {}
    for a,b in links:
        s = shifts.get((a,b),0)
        pa,pb = abs(source(a)),abs(source(a)-5)
        baseline = []
        for i,(ta,tb) in enumerate(zip(times[a],times[b])):
            t = (ta-pa+tb-clock-pb-s)/2
            if i==0 and s:
                t = tb-clock-pb+(e if s>0 else -e)-s
            baseline.append(t)
        schedules[a,b] = baseline
    used = {i for link in links for i in link}
    for world in [0,1]:
        errors = []
        events = defaultdict(list)
        for (a,b),base in schedules.items():
            pos = source(a)
            seq = [t+world*shifts.get((a,b),0) for t in base]
            assert all(p<q for p,q in zip(seq,seq[1:]))
            events[pos].append((seq[0],seq[-1]))
            errors += [abs(t+abs(pos)-v) for t,v in zip(seq,times[a])]
            errors += [abs(t+abs(pos-5)+clock-v) for t,v in zip(seq,times[b])]
        def conflicts():
            return sum(max(t,u)<min(s,w) for calls in events.values()
                       for (t,s),(u,w) in combinations(calls,2))
        assert not conflicts() and max(errors)<=e
        margin = schedules[SHORT[1]][0]-schedules[SHORT[0]][0]-4*world-heard
        assert margin==4-late-4*world
        print('confirmed',world,'marks',len(errors),'worst',float(max(errors)),
              'forward margin',float(margin))
        if r==15 and late==Q(5,2):
            # Reception 12 m beyond B, with emission 15 m beyond it.
            site = (15+Q(15,2)+12)/Q(3,2)
            observed = schedules[SHORT[1]][0]-schedules[SHORT[0]][0]-4*world-site
            assert e==Q('4.85') and observed==Q(7,2)-4*world
            print('separate reception margin',float(observed))
        if r==15:
            print('relative clock',float(clock-(times[u][0]-times[x][0])),
                  'first corrections A/B in X/Y order',
                  [(float(schedules[a,b][0]+shifts[(a,b)]*world+abs(source(a))-times[a][0]),
                    float(schedules[a,b][0]+shifts[(a,b)]*world+abs(source(a)-5)+clock-times[b][0]))
                   for a,b in SHORT])
            selected = {rows[i]['REC'] for i in used}
            extra = {i for i in rows if rows[i]['REC'] in selected and i not in used}
            credited = [i for i in extra if rows[i]['Focal']=='1.0']
            for i in credited:
                row = rows[i]
                pos = -own if row['Tag']=='sw091a' else 5+own
                start = 1000*Q(row['TsTo'])-own-(clock if pos>0 else 0)
                gaps = [1000*Q(row['ICI'+str(j)]) for j in range(1,int(row['nClicks']))]
                assert all(g>0 for g in gaps)
                events[pos].append((start,start+sum(gaps)))
            print('other rows, credited additions, overlaps',len(extra),len(credited),conflicts())


if __name__=='__main__':
    rows,times,groups = annotations(Path(sys.argv[1]))
    independent()
    for pair in (SHORT,SECOND,OTHER):
        close_check(pair)
    print('first-lag clock center')
    experiment(SHORT,sum(times[b][0]-times[a][0] for a,b in SHORT)/2)
    print('shared clock, two pairs')
    joint(SHORT+SECOND)
    print('shared clock, narrow links')
    joint(narrow_links())
    for r in (5,10,Q('12.9'),15):
        for late in (0,Q(1,2)):
            sharp(narrow_links(),r,late)
    sharp(narrow_links(),15,Q(5,2))
