"""T-1025. Identify the recorded order among two boundary-preserving versions."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import rankdata

KEYS = ['order-'+rep+'-'+f for rep in ('seconds','log','share','rank')
        for f in ('level','step','bend','sum')]+['order-signs']
REVERSE = [0,4,3,2,1,5]
FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
}
def read(key,path,exact):
    fmt,pin = FILES[key]
    assert sha256(path.read_bytes()).hexdigest()==pin
    rows,days,omit,tally = [],set(),set(),Counter()
    with path.open(encoding='utf-8-sig',newline='') as stream:
        for line,r in enumerate(csv.DictReader(stream),2):
            tally['total']+=1
            try:
                s = r['Date'].replace('-','/') if key=='S01' else r['date']
                day = datetime.strptime(s.strip(),fmt).date().isoformat()
            except ValueError:
                tally['invalid']+=1
                continue
            days.add(day)
            if key=='S02' and r['loc'].strip() in ('','GAL'):
                omit.add(day)
            n = int(r['nClicks' if key=='S01' else 'nclicks'])
            if exact and n>7:
                tally["long"]+=1
                continue
            if n<7:
                tally['short']+=1
                continue
            try:
                g = tuple(Fraction(r[f'ICI{i}']) for i in range(1,7))
                if min(g)<=0:
                    raise ValueError
            except (ValueError,ZeroDivisionError):
                tally['bad']+=1
                continue
            rows.append((day,line,g))
    return rows,days,omit,tally


def data(paths,exact):
    raw = {k:read(k,p,exact) for k,p in zip(FILES,paths,strict=True)}
    blocked = raw['S01'][1]&raw['S02'][1]
    print('shared',sorted(blocked))
    table = {}
    for name in ('S01','S02','noGAL'):
        rows,_,omit,tally = raw['S02' if name=='noGAL' else name]
        t = tally.copy()
        seen,eligible = set(),[]
        for day,line,g in rows:
            if day in blocked or (name=='noGAL' and day in omit):
                t['excluded']+=1
            elif (day,g) in seen:
                t['copy']+=1
            else:
                seen.add((day,g))
                eligible.append((day,line,g))
        freq = Counter(day for day,_,_ in eligible)
        keep = [row for row in eligible if freq[row[0]]>=2]
        t['singleton'] = len(eligible)-len(keep)
        d,i,g = zip(*keep)
        print("panel",exact,name,dict(t),len(keep),len(set(d)))
        assert len(keep)>=30 and len(set(d))>=5
        table[name] = np.array(d),np.array(i),np.asarray(g,float)
    return table


def features(g,key):
    if key=='join':
        return np.diff(np.log(g))[:,[0,4]]
    if key=='order-signs':
        i,j = np.triu_indices(6,1)
        return np.sign(g[:,i]-g[:,j])
    _,rep,f = key.split('-')
    if rep=='log':
        v = np.log(g)
    elif rep=='share':
        v = g/g.sum(1,keepdims=True)
    elif rep=='rank':
        v = rankdata(g,axis=1)
    else:
        assert rep=='seconds'
        v = g
    if f=='sum':
        return (v-v.mean(1,keepdims=True)).cumsum(1)
    return np.diff(v,n={'level':0,'step':1,'bend':2}[f])


def compare(a,b):
    # Smaller is closer. Treat numerical ties in distance as abstentions.
    return np.where(np.isclose(a,b,atol=1e-14,rtol=1e-12),0,np.sign(b-a))


def recover(train,g,key):
    days,_,v = train
    ref = features(v,key)
    views = features(np.vstack([g,g[:,REVERSE]]),key)
    votes = np.zeros(len(g))
    for day in np.unique(days):
        d = cdist(views,ref[days==day]).min(1)
        votes += compare(*np.split(d,2))
    return .5+.5*np.sign(votes)


def smooth(g):
    def rough(x):
        return abs(np.diff(np.log(x))).sum(1)
    return .5+.5*compare(rough(g),rough(g[:,REVERSE]))


def decide(train,test):
    g = test[2]
    scores = np.column_stack([recover(train,g,k) for k in KEYS])
    rivals = np.c_[np.full(len(g),.5),smooth(g),recover(train,g,'join')]
    return scores,rivals


def evaluate(src,dst,train,test,detail):
    days,lines,g = test
    d = np.unique(days)
    print('transfer',src,dst,len(days),len(d),'palindromes',np.all(g==g[:,REVERSE],1).sum())
    choices,control = decide(train,test)
    degree = [(int(np.sum(choices[:,i]!=choices[:,j])),KEYS[i],KEYS[j])
              for i,j in combinations(range(len(KEYS)),2)]
    print('fewest different choices',src,dst,min(degree))
    all_scores = np.column_stack([choices,control])
    per = np.stack([all_scores[days==day].mean(0) for day in d])
    gain = per[:,:-3,None]-per[:,None,-3:]
    mean = gain.mean(0)
    omit = ((gain.sum(0)-gain)/(len(d)-1)).min(0)
    rng = np.random.default_rng(4921)
    draws = rng.integers(len(d),size=(19999,len(d)))
    weights = np.asarray([np.bincount(r,minlength=len(d)) for r in draws])
    lower = np.quantile((weights@gain.reshape(len(d),-1))/len(d),.05/102,axis=0)
    lower = lower.reshape(mean.shape)
    for j,key in enumerate(KEYS):
        print('test',src,dst,key,*np.round(np.r_[per[:,j].mean(),per[:,-3:].mean(0),
              mean[j],omit[j],lower[j]],9),'ties',int(np.sum(choices[:,j]==.5)))
        lost = np.flatnonzero((choices[:,j]==0)&(control[:,2]==1))
        if len(lost):
            i = lost[0]
            print('miss',src,dst,key,days[i],lines[i])
        if detail:
            for day,line in zip(d,per):
                print('date',src,dst,key,day,*np.round(np.r_[line[j],line[-3:]],9))
    return mean,omit,lower


def arguments():
    p = argparse.ArgumentParser()
    p.add_argument('paths',nargs=2,type=Path)
    p.add_argument('--dates',action='store_true')
    return p.parse_args()


DIRECTIONS = [('S01','S02'),('S02','S01'),('S01','noGAL'),('noGAL','S01')]


if __name__=='__main__':
    args = arguments()
    results = []
    for exact in (False,True):
        table = data(args.paths,exact)
        for a,b in DIRECTIONS[:2 if exact else 4]:
            suffix = '-seven' if exact else ''
            results.append(evaluate(a+suffix,b+suffix,table[a],table[b],args.dates))
    r = np.stack(results)
    for j,key in enumerate(KEYS):
        if r[:2,0,j].min()<=0:
            verdict = 'fail'
        elif min(r[:2,:,j].min(),r[2:,0,j].min())>0:
            verdict = 'candidate'
        else:
            verdict = 'open'
        print('status',key,verdict)
