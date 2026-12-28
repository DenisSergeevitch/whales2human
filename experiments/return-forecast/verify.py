"""Independent selection from pinned cells and ridge via augmented least squares."""
from collections import Counter, defaultdict, namedtuple
from decimal import Decimal
from datetime import datetime, timedelta
from pathlib import Path
import math
import csv
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import files, table, book

Row=namedtuple('Row','id t x y')
Record=namedtuple('Record','block features jumps y')
metrics='repeat_mae copy_mae baseline_mae sign_mae gain_ms'.split()


def time(value):
    try:
        return int((Decimal(value)*10**6).to_integral_value())
    except (ArithmeticError,ValueError,TypeError):
        return -1


def direction(a):
    return int(a.x>a.y)-int(a.x<a.y)


def half(a):
    return (a.x+a.y)/2000


def valid(a):
    return 2000<a.x<=1000000 and 2000<a.y<=1000000


def extract(source,dialogue):
    tags=defaultdict(lambda:[[],[]])
    for i,r in enumerate(source):
        tag=r['REC'][:6] if dialogue else r.get('Tag','')
        t=time(r.get('TsTo'))
        if not tag or t<0 or len(tag)!=6 or not tag.startswith('sw'):
            continue
        if dialogue:
            w=time(r.get('Whale'))
            if w<=0 or w%1000000:
                continue
            b=w==1000000
        else:
            w=time(r.get('Focal'))
            if w not in (0,1000000):
                continue
            b=bool(w)
        n=time(r.get('nClicks'))
        gaps=[time(r.get('ICI'+j)) for j in ('1','2')] if n>=3000000 and not n%1000000 else [-1,-1]
        tags[tag][b].append(Row(i,t,*gaps))
    observed=defaultdict(Counter)
    ids=defaultdict(set)
    cases=[]
    for tag,(aa,bb) in tags.items():
        day=int(tag[2:5])
        year=2014 if day in (106,114,119) else 2016 if day in (103,115,133,134) else 2015
        block=(datetime(year,1,1)+timedelta(days=(90 if day==91 else day)-1)).strftime('%Y%m%d')
        cues=sorted((sum(a[1:]),a) for a in aa if 25000<=a.x<=500000 and 25000<=a.y<=500000)
        for k,(now,a) in enumerate(cues):
            past=[p for p in bb if a.t-60000000<=p.t<=now]
            last=max((p.t for p in past),default=None)
            prior=[p for p in past if p.t==last]
            ready=(len(prior)==1 and last<a.t and valid(prior[0]) and sum(prior[0][1:])<=a.t)
            first=min((q.t for q in bb if now<q.t<=now+1000000),default=None)
            target=[q for q in bb if q.t==first]
            labels=['all',str(direction(a))]
            for label in labels:
                c=observed[label]
                c['issued']+=1
                c['ready']+=int(ready)
                c['returns']+=int(len(target)==1)
            if not ready or len(target)!=1 or not valid(target[0]):
                continue
            p=prior[0]
            y=(target[0].x+target[0].y-p.x-p.y)/2000
            for label in labels:
                observed[label]['scored']+=1
                observed[label]['small']+=int(abs(y)<=2)
                ids[label].add(target[0].id)
            counts=[sum(now-10000000<q.t<=now and q.id!=a.id for q in rows) for rows in (bb,aa)]
            x=[half(p),direction(p),math.log(1+(a.t-p.t)/1e6),half(a),*counts]
            jumps={j:direction(cues[(k+j)%len(cues)][1]) for j in range(-1,101)}
            cases.append(Record(block,x,jumps,y))
    for label in ('all','1','-1','0'):
        observed[label]['distinct']=len(ids[label])
    return cases,observed


def evaluate(records,offset=0,skip='',chronological=False):
    data=[c for c in records if c.block!=skip]
    dates=np.array([c.block for c in data])
    values=np.array([c.y for c in data])
    x=np.array([c.features+[c.jumps[offset]] for c in data])
    errors={}
    slopes={}
    for day in sorted(set(dates)):
        train=dates<day if chronological else dates!=day
        test=dates==day
        freq=Counter(dates[train])
        if len(freq)<2:
            continue
        w=np.array([freq[d]**(-0.5) for d in dates[train]])
        preds=[np.zeros(test.sum()),x[test,3]-x[test,0]]
        for k in (6,7):
            u=x[train,:k]
            mean=(w*w)@u/len(freq)
            sd=np.linalg.norm(w[:,None]*(u-mean),axis=0)/math.sqrt(len(freq))
            sd[u.min(0)==u.max(0)]=np.inf
            design=np.column_stack([np.ones(len(data)),(x[:,:k]-mean)/sd])
            augmented=np.vstack((design[train]*w[:,None],np.eye(k+1)[1:]))
            rhs=np.r_[values[train]*w,np.zeros(k)]
            beta=np.linalg.lstsq(augmented,rhs,rcond=None)[0]
            preds.append(design[test]@beta)
        slopes[day]=beta[-1]
        errors[day]=(int(test.sum()),np.abs(np.array(preds)-values[test]).mean(axis=1))
    errors['all']=(sum(n for n,v in errors.values()),np.mean([v for n,v in errors.values()],axis=0))
    return errors,slopes


def compare(row,errors):
    key=row.get('held','all')
    n,loss=errors[key]
    assert n==int(row['cases'])
    assert int(row['blocks'])==(len(errors)-1 if key=='all' else 1)
    np.testing.assert_allclose([float(row[m]) for m in metrics],np.r_[loss,loss[2]-loss[3]],rtol=0,atol=1e-7)


def main(cache,out):
    def read(name):
        with (out/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    for name,p in zip(('S19A','S01','S82R'),files(cache)):
        records,counts=extract(book(p) if name=='S82R' else table(p),name=='S01')
        for row in read('flow'):
            if row['release']==name:
                for key in 'issued ready returns scored small distinct'.split():
                    assert counts[row['sign']][key]==int(row[key]),(name,row['sign'],key)
        errors,slopes=evaluate(records)
        for row in read('folds'):
            if row['release']==name and int(row['cases']):
                compare(row,errors)
                assert abs(float(row['sign_slope_ms'])-slopes[row['held']])<1e-7
        compare(next(r for r in read('scores') if r['release']==name and r['sample']=='all'),errors)
        if name=='S19A':
            cal,_=evaluate(records,chronological=True)
            for row in read('calendar'):
                compare(row,cal)
            for row in read('deletions'):
                compare(row,evaluate(records,skip=row['omitted'])[0])
            for row in read('shifts'):
                j=int(row['shift'])
                assert int(row['unchanged'])==sum(c.jumps[j]==c.jumps[0] for c in records)
                compare(row,evaluate(records,offset=j)[0])
    print('Independent event selection, weighted least squares, calendar, omissions and shifts agree.')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
