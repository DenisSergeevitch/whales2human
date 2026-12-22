"""Direct decimal recount and limited alternatives preserving acoustic summaries."""
from collections import Counter,defaultdict
from csv import reader
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import combinations,groupby
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


def library():
    p = Path(__file__).with_name('target_specificity_bounds.py')
    digest = 'c4c5d47ea2486dadf5363fa9ae31a0b62aaaf8ed933813d8a2548c54a7274184'
    if not __debug__ or p.is_symlink() or sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError('Check solver and flags')
    return SimpleNamespace(**runpy.run_path(str(p)))


s = library()
r = s.r


def recount(path):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest()==r.PIN
    table = reader(StringIO(raw.decode('ascii')))
    header = next(table)
    assert (header[0],header[-2],header[-1])==('REC','Whale','TsTo')
    records = defaultdict(list)
    for line,row in enumerate(table,2):
        records[row[0]].append((Decimal(row[-1]),int(row[-2]),line))
    result = []
    for rec,v in records.items():
        seq = sorted(v)
        cuts = [0]+[j for j in range(1,len(seq)) if seq[j][0]-seq[j-1][0]>30]+[len(seq)]
        for a,b in zip(cuts,cuts[1:]):
            part = seq[a:b]
            if part[0][2]==3508 or len({w for t,w,i in part})<3:
                continue
            for j in range(1,len(part)-1):
                t,x,_ = part[j-1]
                u,w,k = part[j]
                v,y,_ = part[j+1]
                if not (t<u<v and w==1 and min(x,y)>1):
                    continue
                if j>=2 and part[j-2][0]==t or j+2<len(part) and part[j+2][0]==v:
                    continue
                recent = len({role for time,role,i in part[:j] if role!=1 and u-time<=30})>=2
                result.append((part[0][2],j,k,u,x,y,u-t,v-u,recent))
    return sorted(result)


def summarize(rows):
    by_role = {flag:[item for item in rows if (item[4]==item[5])==flag] for flag in (0,1)}
    def avg(flag,j):
        part = by_role[flag]
        return sum(item[j] for item in part)/len(part) if part else Decimal('NaN')
    post = avg(0,7)-avg(1,7)
    pre = avg(0,6)-avg(1,6)
    return len(rows),len(by_role[1]),float(post),float(pre),float(post-pre)


def split_means(rows):
    # Post hoc. Replace each lag by the mean for its bout. The contribution
    # after centering comes only from bouts with both returns and misses.
    hits = sum(x[4]==x[5] for x in rows)
    misses = len(rows)-hits
    mix = [0,0]
    within = [0,0]
    mixed = []
    for _,v in groupby(rows,key=lambda x:x[0]):
        bout = list(v)
        h = sum(x[4]==x[5] for x in bout)
        m = len(bout)-h
        for j in (0,1):
            avg = sum(Fraction(x[7-j]) for x in bout)/len(bout)
            mix[j] += (Fraction(m,misses)-Fraction(h,hits))*avg
            if m and h:
                other = sum(Fraction(x[7-j]) for x in bout if x[4]!=x[5])/m
                same = sum(Fraction(x[7-j]) for x in bout if x[4]==x[5])/h
                within[j] += Fraction(m*h*len(rows),len(bout)*hits*misses)*(other-same)
                if not j:
                    mixed.append(other-same)
    assert all(abs(float(a+b)-c)<1e-10 for a,b,c in zip(mix,within,summarize(rows)[2:4]))
    print('post hoc mix and within for outgoing, incoming and difference',
          *[f'{float(v):.7f}' for pair in zip(mix+[mix[0]-mix[1]],within+[within[0]-within[1]])
            for v in pair])
    print('mixed bouts and equal-bout outgoing difference',len(mixed),float(sum(mixed)/len(mixed)))


def controls(rows):
    paired = Counter()
    for _,v in groupby(rows,key=lambda x:x[0]):
        waiting = []
        last = -3
        for item in v:
            if item[1]-last<3:
                continue
            waiting = [u for u in waiting if item[3]-u[3]<=30]
            if waiting and item[1]-waiting[0][1]>=3:
                a,b = waiting[0][4:6]
                x,y = item[4:6]
                paired[(a==b)+(x==y),(a==y)+(x==b)] += 1
                last = item[1]
                waiting = []
            else:
                waiting.append(item)
    return (sum(paired.values()),sum(a*n for (a,b),n in paired.items()),
            sum(b*n for (a,b),n in paired.items()),sum(n for (a,b),n in paired.items() if a!=b))


def pair_limits(items):
    # dp[i] summarizes every best schedule in the first i windows.
    dp = [(0,0,0)]
    for j,q in enumerate(items):
        choices = [dp[-1]]
        for i,p in enumerate(items[:j]):
            if q[1]-p[1]<3 or q[3]-p[3]>30:
                continue
            allowed = sum(t[1]<=p[1]-3 for t in items[:i])
            n,lo,hi = dp[allowed]
            a,b = p[4:6]
            c,d = q[4:6]
            gain = (a==b)+(c==d)-(a==d)-(b==c)
            choices.append((n+1,lo+gain,hi+gain))
        m = max(x[0] for x in choices)
        dp.append((m,min(x[1] for x in choices if x[0]==m),max(x[2] for x in choices if x[0]==m)))
    return dp[-1]


def schedules(rows,by_id):
    values = []
    for _,v in groupby(rows,key=lambda x:x[0]):
        items = list(v)
        n,lo,hi = pair_limits(items)
        size,x,y,_ = controls(items)
        assert size<=n and (size<n or lo<=x-y<=hi)
        values.append((by_id[items[0][2]][0].date,n,lo,hi))
    for day in ['none']+sorted(set(x[0] for x in values)):
        print('pairs omit',day,*[sum(x[i] for x in values if x[0]!=day) for i in (1,2,3)])


def copies(groups):
    by_tag = defaultdict(list)
    for g in groups:
        for x in g:
            if len(x.gaps)>=3:
                by_tag[x.date,len(x.gaps)].append(x)
    links = defaultdict(list)
    for items in by_tag.values():
        for a,b in combinations(items,2):
            if a.tag!=b.tag and all(abs(x-y)*500<=r.UNIT for x,y in zip(a.gaps,b.gaps)):
                links[a].append(b)
                links[b].append(a)
    return links


def profile(a,b,matches):
    if a in matches or b in matches:
        return 0
    if len(a.gaps)!=len(b.gaps):
        return 1
    if a.gaps and a.gaps[0]*10//r.UNIT==b.gaps[0]*10//r.UNIT:
        return 3
    return 2


def exchanges(g,matches,runs):
    # At most one exchanged pair per group. Only changed hits can affect timing.
    labels = tuple(x.role for x in g)
    slots = [list(v) for key,v in groupby(range(len(g)),key=lambda i:labels[i]) if key!=1]
    if not runs:
        slots = [[i] for block in slots for i in block]
    before = s.check(g,labels,'full',True)
    options = []
    targets = {i+j for i in r.positions(g) for j in (-1,1)}
    for a,b in combinations(slots,2):
        if len(a)!=len(b) or labels[a[0]]==labels[b[0]] or not targets.intersection(a+b):
            continue
        alt = list(labels)
        for i,j in zip(a,b):
            alt[i],alt[j] = alt[j],alt[i]
        try:
            after = s.check(g,alt,'full',True)
        except AssertionError:
            continue
        if before[0]==after[0] and before!=after:
            level = min(profile(g[i],g[j],matches) for i,j in zip(a,b))
            options.append((level,tuple(alt),after[1]-before[1],after[2]-before[2]))
    return options


def stress(main,matches,runs):
    options = [exchanges(g,matches,runs) for g in main]
    for level in range(4):
        allowed = [[v for v in group if v[0]>=level] for group in options]
        for j,sign in [(2,-1),(3,1)]:
            # Positive improvement is a move toward reversal. All denominators
            # are fixed. Choose the best pair per group and sort by gain.
            chosen = []
            for i,group in enumerate(allowed):
                if group:
                    best = max(group,key=lambda v:sign*v[j])
                    if sign*best[j]>0:
                        chosen.append((sign*best[j],i,best[1]))
            strings = [tuple(x.role for x in g) for g in main]
            old = [s.check(g,q,'full',True) for g,q in zip(main,strings)]
            tot = sum((y.time-z.time if j==2 else y.time+x.time-2*z.time) for x,z,y in r.cases(main))
            n = len(r.cases(main))
            h = sum(k[0] for k in old)
            subtotal = sum(x[j-1] for x in old)
            first = None
            for count,(gain,i,alt) in enumerate(sorted(chosen,reverse=True),1):
                strings[i] = alt
                score = s.check(main[i],alt,'full',True)
                assert score[0]==old[i][0] and score[j-1]-old[i][j-1]==sign*gain
                subtotal += sign*gain
                if first is None and sign*(n*subtotal-h*tot)>=0:
                    first = count
            print('blocks',int(runs),'guard',level,'objective',j,'options',
                  sum(map(len,allowed)),'useful groups',len(chosen),
                  'first',first,'at limit',f'{r.contrast(n,h,tot,subtotal):.7f}')


def main(path):
    data = r.read(path)
    groups = [g for g in data if g[0].row!=3508 and r.multiple(g) and r.positions(g)]
    rows = recount(path)
    assert sorted(x[2] for x in rows)==sorted(z.row for x,z,y in r.cases(groups))
    assert summarize(rows)[:2]==(287,200)
    assert all(abs(a-b)<1e-8 for a,b in zip(summarize(rows),r.estimate(r.cases(groups))))
    assert controls(rows)==(87,110,107,13)
    print('independent',summarize(rows),controls(rows))
    for hit in (True,False):
        part = [(x,z,y) for x,z,y in r.cases(groups) if (x.role==y.role)==hit]
        print('return',hit,'mean incoming outgoing',
              sum(z.time-x.time for x,z,y in part)/(r.UNIT*len(part)),
              sum(y.time-z.time for x,z,y in part)/(r.UNIT*len(part)),
              'prior series still active',sum(x.end>y.time for x,z,y in part))
    by_id = {z.row:(z,y) for x,z,y in r.cases(groups)}
    recent = [item for item in rows if item[-1]]
    print('recent',summarize(recent),controls(recent))
    for day in sorted({z.date for z,y in by_id.values()}):
        part = [item for item in recent if by_id[item[2]][0].date==day]
        print('recent on',day,summarize(part),controls(part))
    for early in (True,False):
        out = []
        for item in rows:
            z,y = by_id[item[2]]
            if z.gaps and (y.time<z.time+z.gaps[0])==early:
                out.append(item)
        print('before second',early,summarize(out))
    for label,seq in [('all',rows),('recent',recent)]:
        print('maximum pairs, lowest and highest hit advantage',label)
        schedules(seq,by_id)
        split_means(seq)
    # After seeing the ten overlaps, remove cases where X cannot occupy Y.
    occupied = {z.row for x,z,y in r.cases(groups) if x.end>y.time}
    eligible = [item for item in rows if item[2] not in occupied]
    assert len(occupied)==10 and summarize(eligible)[:2]==(277,200)
    print('post hoc excluding X active at Y',summarize(eligible))
    split_means(eligible)
    matches = copies(data)
    loc = {x.row:(g[0].row,i) for g in data for i,x in enumerate(g)}
    linked = []
    for g in groups:
        for i in r.positions(g):
            x,z,y = g[i-1:i+2]
            for p in matches.get(z,()):
                def unique(a):
                    pool = [b for b in matches.get(a,()) if b.tag==p.tag]
                    if len(pool)==1 and sum(b.tag==a.tag for b in matches[pool[0]])==1:
                        return pool[0]
                l,mid,u = map(unique,(x,z,y))
                rec,j = loc[p.row]
                if l and mid and u and (loc[l.row],loc[u.row])==((rec,j-1),(rec,j+1)):
                    if max(abs(x.time-z.time-l.time+p.time),abs(y.time-z.time-u.time+p.time))<=r.UNIT//10:
                        linked.append((z.row,p.row,x.role==y.role,
                                       {x.row,z.row,y.row,l.row,p.row,u.row}))
                        print('roles',z.row,p.row,(x.role,z.role,y.role),(l.role,mid.role,u.role))
    assert len(linked)==7
    runs = []
    for local,other,hit,used in linked:
        if not runs or not used.intersection(runs[-1][1]):
            runs.append(([],set()))
        runs[-1][0].append(local)
        runs[-1][1].update(used)
    assert all(a.isdisjoint(b) for (_,a),(_,b) in combinations(runs,2))
    largest = max(k for k in range(len(linked)+1) for subset in combinations(linked,k)
                  if len(set().union(*(v[3] for v in subset)))==6*k)
    print('linked middle runs, returns, maximum row-disjoint',
          [v for v,_ in runs],sum(x[2] for x in linked),largest)
    for runs in (False,True):
        stress(groups,matches,runs)


if __name__=='__main__':
    main(Path(sys.argv[1]))
