"""Independent case rebuild, exact metric arithmetic, and post-score support ceiling.
Does not import score.py. Pass input dir and result.json.
"""
import csv, json, sqlite3, re, hashlib, sys, itertools
from decimal import Decimal
from fractions import Fraction
from datetime import datetime, timezone
from pathlib import Path
from collections import defaultdict, Counter

def read(path):return list(csv.DictReader(path.open()))
def circle(x,y):
    a=abs(x-y)%3600
    return min(a,3600-a)
def dateweek(s):
    t=datetime.strptime(re.search(r'[0-9]{8}T[0-9]{6}',s)[0],'%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc)
    return (t-datetime(1970,1,1,tzinfo=timezone.utc)).days//7
def cent(s):return int(Decimal(s)*100)
def deciang(s):return int(Decimal(s)*10)
def endpoints(s):
    z=''.join('1' if v<2 else '0' for v in s)
    return (Fraction(z.count('1'),6),Fraction(-sum(s),6),Fraction(len(z)-len(z.lstrip('1')),6),Fraction(max(map(len,z.split('0'))),6),Fraction(z=='111111'))
def diff(v,w):return tuple(a-b for a,b in zip(v,w))
def avg(it):
    v=list(it)
    return tuple(sum(a)/len(v) for a in zip(*v))
def close(a,b):
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(close(v,w) for v,w in zip(a,b))
    return abs(float(a)-float(b))<1e-10
def main(root,result):
    all_rec={}; all_b=defaultdict(list); all_l=defaultdict(list); wg=defaultdict(set)
    for yr in [2022,2023,2024]:
        for rec in read(root/f'{yr}-recordings.csv'):
            n=rec['recording']; assert n not in all_rec
            wk=dateweek(n); wg[wk].add(yr); all_rec[n]=(yr,wk,int(rec['seconds']))
        for b in read(root/f'{yr}-bouts.csv'):
            all_b[b['recording']].append((cent(b['begin']),cent(b['end']),deciang(b['bearing']),int(b['clicks']),Decimal(b['scatter'])))
        for l in read(root/f'{yr}-listeners.csv'):
            if l['who']=='listener':all_l[l['recording']].append((deciang(l['bearing']),[int(v,36) for v in l['clicks_in_5s']]))
    db=sqlite3.connect(':memory:')
    db.create_function('dist',2,circle)
    db.create_function('ham',2,lambda a,b:sum(c!=d for c,d in zip(a,b)))
    db.execute('create table tracks (a integer, d integer, prefix integer, pattern text, active integer, total integer)')
    query="""select n.a,f.a from tracks n cross join tracks f
      where n.d>150 and n.d<=600 and f.d>=900 and dist(n.a,f.a)>=300
      and f.d-n.d>=? and n.prefix>=30 and f.prefix>=30
      and n.active>=1 and f.active>=1 and abs(n.active-f.active)<=1
      and substr(n.pattern,6,1)=substr(f.pattern,6,1) and ham(n.pattern,f.pattern)<=2
      order by ham(n.pattern,f.pattern),abs(n.total-f.total),n.d-f.d,n.a,f.a limit 1"""
    for mode in ('primary','late'):
        cases=[]; ceiling=defaultdict(lambda:defaultdict(set)); coverage=Counter()
        for rec,raw in sorted(all_b.items()):
            yr,wk,length=all_rec[rec]
            if len(wg[wk])>1:continue
            tr=all_l[rec]
            if len({a for a,_ in tr})!=len(tr):continue
            seq=sorted(raw); done=False
            for j,(b,e,a,n,s) in enumerate(seq):
                old=seq[j-1][0] if j else -10**12
                if b<6000 or b>(length-60)*100 or b-old<=9000:continue
                o=b//500
                i=(e+(3500 if mode=='late' else 1000))//500+1
                if o<12 or i-6<o or i+6>length//5:continue
                if mode=='late' and (n<7 or s>=Decimal('.05') or (i-6)*500<=e+50):continue
                if any(c<i*500 and d>=(o-12)*500 for k,(c,d,*_) in enumerate(seq) if k!=j):continue
                if any(c<(i+6)*500 and d>=i*500 for k,(c,d,*_) in enumerate(seq) if k!=j):future=True
                else:future=False
                db.execute('delete from tracks')
                valid={bearing:x for bearing,x in tr if len(x)>=i+6}
                for bearing,x in valid.items():
                    p=x[i-6:i]; flags=''.join('1' if z>=2 else '0' for z in p)
                    db.execute('insert into tracks values (?,?,?,?,?,?)',(bearing,circle(a,bearing),sum(x[:o]),flags,flags.count('1'),sum(p)))
                angular='n.d>150 and n.d<=600 and f.d>=900 and dist(n.a,f.a)>=300 and f.d-n.d>=?'
                gap=450 if mode=='late' else 0
                # Post-score geometry-only ceilings: allow every qualifying bout,
                # count unique recordings, ignore outcome histories and future exclusion.
                ceiling[yr]['timing'].add(rec)
                if db.execute('select 1 from tracks n,tracks f where '+angular+' limit 1',(gap,)).fetchone():
                    ceiling[yr]['angular'].add(rec)
                if db.execute('select 1 from tracks n,tracks f where '+angular+' and n.prefix>=30 and f.prefix>=30 limit 1',(gap,)).fetchone():
                    ceiling[yr]['angular_prefix'].add(rec)
                row=db.execute(query,(gap,)).fetchone()
                if row and not done:
                    done=True; coverage[yr]+=1
                    if future:continue
                    u,v=row; x,y=valid[u],valid[v]
                    def contrast(k):return diff(endpoints(x[k:k+6]),endpoints(y[k:k+6]))
                    X=diff(contrast(i),contrast(i-6)); L=diff(contrast(o-6),contrast(o-12))
                    cases.append(((yr,wk,rec,j,u,v,o,i),X,L))
        original=result['runs'][mode]
        assert hashlib.sha256(json.dumps([r[0] for r in cases],separators=(',',':')).encode()).hexdigest()==original['case_sha256']
        for yy in (2022,2023,2024,None):
            subset=[(k,X,L) for k,X,L in cases if (k[0]!=2023 if yy is None else k[0]==yy)]
            g=defaultdict(list)
            for k,X,L in subset:g[k[1]].append((X,L))
            dest=original['test'] if yy is None else original['seasons'][str(yy)]
            assert len(subset)==dest['pairs'] and len(g)==dest['weeks']
            if yy is None and (len(subset) < 50 or len(g) < 12):
                if original['verdict'] != ['INCONCLUSIVE_COVERAGE'] * 5:
                    raise ValueError(f"{mode}: verdict contradicts the coverage rule")
            if g:
                reported = sorted((w['week'], w['n']) for w in dest['weekly'])
                if reported != sorted((week, len(rows)) for week, rows in g.items()):
                    raise ValueError(f"{mode} {yy}: weekly counts do not match cases")
                wx=[avg(X for X,L in v) for v in g.values()]; wl=[avg(L for X,L in v) for v in g.values()]
                assert close(avg(wx),dest['effect']) and close(avg(wl),dest['lead'])
                for w in dest['weekly']:
                    assert close(avg(X for X,L in g[w['week']]),w['effect'])
                    assert close(avg(L for X,L in g[w['week']]),w['lead'])
        for yr in (2022,2023,2024):assert coverage[yr]==original['coverage'][str(yr)].get('prospective_pair',0)
        print(mode,'independently rebuilt',len(cases),'pairs; all week metrics and prospective counts agree')
        for yr in sorted(ceiling):
            print(yr, 'post-score upper-bound distinct recordings', {k:len(ceiling[yr][k]) for k in ('timing','angular','angular_prefix')})
        print('primary seasons total angular+prefix ceiling',sum(len(ceiling[y]['angular_prefix']) for y in (2022,2024)))
if __name__=='__main__':main(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text()))
