"""T-1261. Transfer of within-form timing variation. No speaker or listener labels."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

PINS = {
    'S01':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M':'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
}
EPS = 1e-12


def read(path,source):
    if sha256(path.read_bytes()).hexdigest()!=PINS[source]:
        raise ValueError('Input checksum mismatch')
    counts = Counter()
    rows = []
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if source=='S01':
                if int(r['codaNUM2018'])>4930:
                    counts['outside era'] += 1
                    continue
                d = datetime.strptime(r['Date'],'%d/%m/%Y').date()
                n,t,area,u = int(r['nClicks']),r['CodaType'],source,r['Unit']
            else:
                try:
                    d = datetime.strptime(r['date'],'%Y-%m-%d' if source=='S02' else '%m/%d/%Y').date()
                    if str(d.year)!=r['year']:
                        raise ValueError('year')
                except ValueError:
                    counts['date'] += 1
                    continue
                n = int(r['nclicks'])
                t = r['coda_type' if source=='S02' else 'codatype']
                area,u = r['loc'],r.get('clan_name','all')
            if n not in range(4,11) or {t,area,u}&{'','NA','#N/A','UNK','unclassified'} or 'NOISE' in t:
                counts['metadata'] += 1
                continue
            g = tuple(round(1e9*float(r['ICI'+str(i)])) for i in range(1,n))
            if min(g)<=0:
                counts['gap'] += 1
                continue
            counts['positive'] += 1
            rows.append((d,area,(n,t),g,r.get('codacontam','clean')))
    print('rows',source,dict(counts))
    return rows


def subset(rows,name,mode,excluded):
    seen = defaultdict(list)
    keep = []
    count = Counter()
    for d,area,key,g,flag in rows:
        if name in ('HEL','BAL') and area!=name:
            continue
        if d in excluded:
            count['shared date'] += 1
            continue
        if mode=='clean' and flag!='clean':
            count['quality'] += 1
            continue
        earlier = seen[d,key[0]]
        if mode!='copies' and any(all(abs(x-y)<2_000_000 for x,y in zip(g,h)) for h in earlier):
            count['near copy'] += 1
            continue
        earlier.append(g)
        keep.append((d,key,np.array(g)/1e9))
    print('filter',name,mode,dict(count),len(keep))
    return keep


def covariance(part,within):
    grouped = defaultdict(list)
    for d,g in part:
        grouped[d if within else None].append(g/g.sum())
    pieces = [np.cov(v,rowvar=False) for v in grouped.values() if len(v)>1]
    return np.mean(pieces,axis=0) if pieces else None


def principal(C):
    value,V = np.linalg.eigh(C)
    return V[:,-1] if value[-1]-value[-2]>EPS else None


def axes(A,P):
    m = P.shape[0]
    j = np.argmax(np.diag(P))
    single = np.eye(m)[j]-1/m
    pair = np.diff(np.eye(m),axis=0)
    strongest = pair[np.argmax(np.diag(pair@P@pair.T))]
    D = np.diff(np.eye(m+1),axis=0)
    jitter = np.zeros_like(P)
    for _,g in A:
        p = g/g.sum()
        J = (np.eye(m)-p[:,None])@D/g.sum()
        jitter += J@J.T
    return (principal(P),single/np.linalg.norm(single),principal(jitter/len(A)),
            principal(pair.T@pair),strongest/np.linalg.norm(strongest))


def fmt(values):
    return ' '.join(f'{v:.8f}' for v in values)


def stress(name,eligible,scores):
    # Additional comparison after the planned scores. A change to one raw gap
    # followed by normalization moves p in the direction e_j - p.
    probes = []
    for ((n,t),A,B,V,Q),s in zip(eligible,scores):
        p = np.mean([g/g.sum() for d,g in A],axis=0)
        R = np.eye(n-1)-p
        R /= np.linalg.norm(R,axis=1)[:,None]
        b = R[np.argmax(np.diag(R@covariance(A,False)@R.T))]
        probes.append((n,len(B),{d for d,g in B},[s[0],s[1],b@Q@b/Q.trace()]))
    for lower in (4,5):
        subset = [r for r in probes if r[0]>=lower]
        if subset:
            days = set.union(*(r[2] for r in subset))
            print('stress',name,lower,len(subset),len(days),sum(r[1] for r in subset),
                  fmt(np.mean([r[3] for r in subset],axis=0)))


def evaluate(rows,name,split,mode,report=True):
    table = defaultdict(lambda:[[],[]])
    for d,t,g in rows:
        table[t][int(d>=split)].append((d,g))
    eligible = []
    losses = Counter()
    for t,(A,B) in sorted(table.items()):
        if len(A)<10 or len(B)<5 or min(len({d for d,g in v}) for v in (A,B))<2:
            losses['coverage'] += 1
            continue
        P,Q = [covariance(z,mode=='within') for z in (A,B)]
        if P is None or Q is None or Q.trace()<=EPS:
            losses['scatter'] += 1
            continue
        directions = axes(A,P)
        if any(v is None for v in directions):
            losses['ambiguous'] += 1
            continue
        if mode=='within':
            # Count only calls on days contributing sample covariance.
            countA,countB = (Counter(d for d,g in z) for z in (A,B))
            A = [(d,g) for d,g in A if countA[d]>1]
            B = [(d,g) for d,g in B if countB[d]>1]
        eligible.append((t,A,B,directions,Q))
    if not eligible:
        return None
    dates = {d for t,A,B,_,_ in eligible for d,g in B}
    distinct = [sum(1-(v[0]@v[i])**2>1e-10 for t,A,B,v,Q in eligible) for i in (1,2)]
    support = (len(eligible),len(dates),*distinct)
    if report:
        print('support',name,mode,*support,'lost forms',dict(losses))
    scores = []
    for (n,t),A,B,V,Q in eligible:
        shares = [v@Q@v/Q.trace() for v in V]
        scores.append(shares)
        if report:
            print('form',name,mode,n,t,len(A),len(B),len({d for d,g in B}),fmt(shares))
    mean = np.mean(scores,axis=0)
    by_form = {entry[0]:row for entry,row in zip(eligible,scores)}
    if report:
        print('summary',name,mode,*support,sum(len(A) for _,A,*_ in eligible),
              sum(len(B) for _,_,B,*_ in eligible),fmt(mean))
        if mode=='main':
            # Exploratory after the primary scores. Leave the planned means intact.
            w = [len(B) for _,_,B,*_ in eligible]
            print('weighted',name,fmt(np.average(scores,axis=0,weights=w)))
            stress(name,eligible,scores)
            if len(scores)>1:
                for t in by_form:
                    rest = np.mean([v for k,v in by_form.items() if k!=t],axis=0)
                    print('drop-form',name,*t,fmt(rest[:3]))
    return support,mean[0]-mean[1:3],mean,by_form


def run(rows,name):
    shared = set()
    if name in ('HEL','BAL'):
        shared = {d for d,a,*_ in rows if a=='HEL'} & {d for d,a,*_ in rows if a=='BAL'}
        print('shared',name,*sorted(shared))
    data = subset(rows,name,'main',shared)
    days = sorted({d for d,t,g in data})
    split = (date(2010 if name=='S01' else 2000,1,1)
             if name in ('S01','S02') else days[len(days)//2])
    before,after = [sorted(d for d in days if (d<split)==a) for a in (True,False)]
    print('split',name,split,len(before),len(after))
    print('partition',name,sum(d<split for d,t,g in data),sum(d>=split for d,t,g in data))
    print('train',name,*before)
    print('test',name,*after)
    result = evaluate(data,name,split,'main')
    if result is None:
        print('no support',name)
        return
    support,deltas,_,by_form = result
    status = ('insufficient' if support[0]<3 or support[1]<5 or min(support[2:])<2
              else 'gain' if min(deltas)>0 else 'loss')
    print('decision',name,status,fmt(deltas))
    evaluate(data,name,split,'within')
    if name in ('HEL','BAL'):
        for mode in ('clean','copies'):
            evaluate(subset(rows,name,mode,shared),name,split,mode)
    for kind,values in [('year',sorted({d.year for d in after})),('date',after)]:
        changes = []
        for item in values:
            # Excluding a test year leaves any early dates that same year in training.
            reduced = [(d,t,g) for d,t,g in data if d<split or (d!=item and d.year!=item)]
            out = evaluate(reduced,name,split,'main',report=False)
            if out is None:
                print('omit',name,item,'no support')
                continue
            n,gain,scores,retained = out
            changes.append(gain)
            print('omit',name,item,*n,fmt(gain),fmt(scores[:3]))
            if kind=='year':
                # Additional comparison after seeing the omissions.
                both = sorted(retained.keys() & by_form.keys())
                if both:
                    full = np.mean([by_form[t] for t in both],axis=0)
                    reduced_mean = np.mean([retained[t] for t in both],axis=0)
                    print('common',name,item,len(both),fmt(full[:3]),fmt(reduced_mean[:3]),
                          'lost',sorted(by_form.keys()-retained.keys()))
        if changes:
            print('range',name,kind,len(changes),fmt(np.min(changes,axis=0)),fmt(np.max(changes,axis=0)))


if __name__=='__main__':
    dom,pac,med = map(Path,sys.argv[1:])
    run(read(dom,'S01'),'S01')
    run(read(pac,'S02'),'S02')
    x = read(med,'S782M')
    run(x,'HEL')
    run(x,'BAL')
