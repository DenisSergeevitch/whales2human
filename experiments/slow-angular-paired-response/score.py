"""Frozen T-3806 directional detector audit; see plan.md and pre-score-note.md."""
import csv, hashlib, re, sys, json, random, math
from collections import defaultdict, Counter
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
from statistics import mean

HASHES = """
878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4 2022-bouts.csv
01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4 2022-listeners.csv
22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0 2022-recordings.csv
173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b 2023-bouts.csv
43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919 2023-listeners.csv
fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d 2023-recordings.csv
65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31 2024-bouts.csv
9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40 2024-listeners.csv
62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9 2024-recordings.csv
"""
NAMES = ["inactive_share", "negative_clicks_per_bin", "initial_inactive_run", "longest_inactive_run","all_inactive"]
MIN = [.05,.5,.05,.05,.05]
def week(n):
    stamp = re.search(r'\d{8}T\d{6}',n).group()
    return int(datetime.strptime(stamp,'%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc).timestamp())//604800
def ticks(v,m=100): return int(Decimal(v)*m)
def distance(a,b): return abs((a-b+1800)%3600-1800)
def load(root):
    for line in HASHES.strip().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
    rr={}; bb=defaultdict(list); ll=defaultdict(list); weeks=defaultdict(set)
    for yr in (2022,2023,2024):
        for kind in ('recordings','bouts','listeners'):
            with (root/f'{yr}-{kind}.csv').open() as f:
                for r in csv.DictReader(f):
                    n=r['recording']
                    if kind=='recordings':
                        assert n not in rr
                        rr[n]=(yr,int(r['seconds']),week(n)); weeks[week(n)].add(yr)
                    else:
                        assert rr[n][0]==yr
                        if kind=='bouts':
                            bb[n].append((ticks(r['begin']),ticks(r['end']),ticks(r['bearing'],10),int(r['clicks']),Decimal(r['scatter'])))
                        elif r['who']=='listener':
                            ll[n].append((ticks(r['bearing'],10),tuple(int(c,36) for c in r['clicks_in_5s'])))
    return rr,bb,ll,{k for k,v in weeks.items() if len(v)>1}
def bits(a): return tuple(x>=2 for x in a)
def overlap(b,lo,hi): return b[0]<hi and b[1]>=lo
def select(data,late=False,mutate=False):
    rr,bb,ll,shared=data
    rows=[]; counts=defaultdict(Counter)
    for n in sorted(bb):
        yr,seconds,w=rr[n]; c=counts[yr]; c['bout_recordings']+=1
        if w in shared: c['shared_week_recordings']+=1; continue
        tracks=ll[n]
        if len(set(a for a,_ in tracks))!=len(tracks): c['duplicate_bearing_recordings']+=1; continue
        bouts=sorted(bb[n]); last=-10**12
        for j,b in enumerate(bouts):
            start,end,angle,nclick,scatter=b; prev=last; last=start
            c['bouts_considered']+=1
            if not (6000<=start<=seconds*100-6000 and start-prev>9000):
                c['onset_gate']+=1; continue
            o=start//500; i=(end+(3500 if late else 1000))//500+1
            if not (o>=12 and i-6>=o and (i+6)*5<=seconds):
                c['recording_window_gate']+=1; continue
            if late and not(nclick>=7 and scatter<Decimal('.05') and (i-6)*500>end+50):
                c['late_clear_gate']+=1; continue
            if any(overlap(v,(o-12)*500,i*500) for k,v in enumerate(bouts) if k!=j):
                c['earlier_other_bout']+=1; continue
            eligible=[]; prefix=[]; nnear=nfar=0
            for ang,x in tracks:
                assert all(0<=v<=35 for v in x)
                if len(x)<i+6: c['direction_incomplete']+=1; continue
                if sum(x[:o])<30: c['direction_prefix_below30']+=1; continue
                if mutate:
                    x=x[:i]+tuple(35-v for v in x[i:])
                d=distance(angle,ang); p=x[i-6:i]; bp=bits(p)
                if sum(bp)>=1: prefix.append((ang,x,d,p,bp))
            for a,x,d,p,bp in prefix:
                if not 150<d<=600: continue
                nnear+=1
                for z,y,e,q,bq in prefix:
                    if e<900 or distance(a,z)<300 or (late and e-d<450): continue
                    nfar+=1
                    h=sum(u!=v for u,v in zip(bp,bq))
                    if h>2 or abs(sum(bp)-sum(bq))>1 or bp[-1]!=bq[-1]: continue
                    eligible.append(((h,abs(sum(p)-sum(q)),d-e,a,z),a,z,x,y))
            if not eligible:
                c['pair_gate']+=1
                if not nnear or not nfar: c['no_angular_pair']+=1
                else: c['no_history_match']+=1
                continue
            rank,a,z,x,y=min(eligible,key=lambda v:v[0]); c['prospective_pair']+=1
            if any(overlap(v,i*500,(i+6)*500) for k,v in enumerate(bouts) if k!=j):
                c['future_other_bout']+=1; break
            c['scored_pairs']+=1
            rows.append((yr,w,n,j,a,z,o,i,x,y))
            break
    return rows,counts
def metric(x):
    inactive=[v<2 for v in x]; runs=[]; run=0
    for v in inactive:
        run=run+1 if v else 0; runs.append(run)
    first=next((k for k,v in enumerate(inactive) if not v),6)
    return (sum(inactive)/6,-sum(x)/6,first/6,max(runs)/6,float(all(inactive)))
def values(r):
    yr,w,n,j,a,z,o,i,x,y=r
    def d(k):
        return tuple(v-u for v,u in zip(metric(x[k:k+6]),metric(y[k:k+6])))
    p,f,q,s=d(i-6),d(i),d(o-12),d(o-6)
    return tuple(a-b for a,b in zip(f,p)),tuple(a-b for a,b in zip(s,q))
def avg(v): return tuple(map(mean,zip(*v))) if v else [None]*5
def grouped(rows):
    by=defaultdict(list)
    for r in rows: by[r[1]].append(values(r))
    return [(w,len(v),avg([x for x,l in v]),avg([l for x,l in v])) for w,v in sorted(by.items())]
def ideal(n):
    if not n:return None
    critical=next((k for k in range(n+1) if sum(math.comb(n,j) for j in range(k,n+1))/2**n<=.01),None)
    return {'weeks':n,'critical':critical,'power_75pct':sum(math.comb(n,j)*.75**j*.25**(n-j) for j in range(critical,n+1)) if critical is not None else 0}
def summarize(rows,full=False):
    g=grouped(rows); n=len(g); effect=avg([v[2] for v in g]); lead=avg([v[3] for v in g])
    out={'pairs':len(rows),'weeks':n,'dates':len({re.search(r'\d{8}',r[2]).group() for r in rows}),'effect':effect,'lead':lead,'lead_adjusted':[a-b for a,b in zip(effect,lead)] if n else None,'weekly':[{'week':w,'n':k,'effect':v,'lead':l} for w,k,v,l in g]}
    if not n:return out
    out['largest_week']=max(k for w,k,v,l in g)
    out['pair_signs']=[dict(Counter('positive' if v[j]>1e-12 else 'negative' if v[j]<-1e-12 else 'tie' for v,l in map(values,rows))) for j in range(5)]
    out['leave_week_range']=[[min((effect[j]*n-v[2][j])/(n-1) for v in g),max((effect[j]*n-v[2][j])/(n-1) for v in g)] for j in range(5)] if n>1 else None
    if not full:return out
    rng=random.Random(82751); exceed=[0]*5
    for _ in range(9999):
        signs=[rng.choice((-1,1)) for v in g]
        for j in range(5):
            stat=sum(s*v[2][j] for s,v in zip(signs,g))/n
            exceed[j]+=stat>=effect[j]-1e-12
    out['p']=[(1+x)/10000 for x in exceed]
    rng=random.Random(82752); bs=[[] for _ in range(5)]
    for _ in range(4000):
        sampled=[g[rng.randrange(n)][2] for z in range(n)]
        for j,v in enumerate(avg(sampled)):bs[j].append(v)
    out['ci']=[[sorted(b)[100],sorted(b)[3899]] for b in bs]
    out['counterexamples']=[{'endpoint':NAMES[j],'recording':r[2],'bout_index_zero_based':r[3],'value':values(r)[0][j]} for j in range(5) for r in [min(rows,key=lambda a:values(a)[0][j])]]
    return out
def key(r):return r[:8]
def checksum(rows):
    return hashlib.sha256(json.dumps([key(r) for r in rows],separators=(',',':')).encode()).hexdigest()
def main(root):
    data=load(root); report={'names':NAMES,'minimum':MIN,'shared_weeks':sorted(data[-1]),'ideal_sign_power':[ideal(k) for k in (12,20,40)],'runs':{}}
    for late in (False,True):
        rows,counts=select(data,late); changed,_=select(data,late,True)
        assert [key(r) for r in rows]==[key(r) for r in changed]
        group={str(y):summarize([r for r in rows if r[0]==y]) for y in (2022,2023,2024)}
        test=summarize([r for r in rows if r[0]!=2023],True)
        if test['weeks']:
            if test['pairs']<50 or test['weeks']<12: verdict=['INCONCLUSIVE_COVERAGE']*5
            else:
                verdict=['PASS' if test['effect'][j]>=MIN[j] and test['ci'][j][0]>0 and test['p'][j]<=.01 and all(group[str(y)]['effect'][j] is not None and group[str(y)]['effect'][j]>0 for y in (2022,2024)) and test['leave_week_range'][j][0]>0 and test['lead_adjusted'][j]>0 else 'FAIL_RULE' for j in range(5)]
        else: verdict=['INCONCLUSIVE_COVERAGE']*5
        report['runs']['late' if late else 'primary']={'coverage':counts,'case_sha256':checksum(rows),'changed_outcome_vectors':sum(values(r)[0]!=values(s)[0] for r,s in zip(rows,changed)),'seasons':group,'test':test,'verdict':verdict,'ideal_actual':ideal(test['weeks'])}
    print(json.dumps(report,indent=2,sort_keys=True))
if __name__=='__main__':main(Path(sys.argv[1]))
