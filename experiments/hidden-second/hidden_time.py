"""T-1008. Reconstruct the fractional time of a deliberately hidden mark."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

FILES = {
    "S01": ("%d/%m/%Y", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S02": ("%Y-%m-%d", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
}
KEYS = [f'split-{j}-{name}' for j in range(2,7) for name in
        ('gap','all','shares')]+['split-2-ratio','split-6-ratio']


def read(key,path):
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
            if int(r['nClicks' if key=='S01' else 'nclicks'])<7:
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


def data(paths):
    raw = {k:read(k,p) for k,p in zip(FILES,paths,strict=True)}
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
        print('panel',name,dict(t),len(keep),len(set(d)))
        assert len(keep)>=30 and len(set(d))>=5
        table[name] = np.array(d),np.array(i),g
    return table


def visible(gaps,j):
    joined = [g[j]+g[j+1] for g in gaps]
    d = np.array(joined,float)
    y = np.array([float(g[j]/x) for g,x in zip(gaps,joined)])
    v = [g[:j]+(x,)+g[j+2:] for g,x in zip(gaps,joined)]
    return y,d,np.array(v,float)


def features(v,j,rule):
    if rule=='gap':
        return np.log(v[:,j:j+1])
    if rule=='all':
        return np.log(v)
    if rule=='shares':
        return np.log(v/v.sum(1,keepdims=True))
    assert rule=='ratio' and j in (0,4)
    return np.log(v[:,j:j+1]/v[:,1:2] if j==0 else v[:,4:5]/v[:,3:4])


def predict(train,test,key):
    _,slot,rule = key.split('-')
    j = int(slot)-2
    day,_,g = train
    y,_,v = visible(g,j)
    truth,d,u = visible(test[2],j)
    x,z = features(v,j,rule),features(u,j,rule)
    votes,decoys,priors = [],[],[]
    for k in sorted(set(day)):
        group = np.flatnonzero(day==k)
        loss = np.zeros((len(z),len(group)))
        for col in range(x.shape[1]):
            loss += (z[:,col,None]-x[group,col])**2
        # Compare at double-precision resolution before file-order ties.
        best = loss.min(1,keepdims=True)
        pick = (loss<=best+1e-14*np.maximum(np.sqrt(best),1e-12)).argmax(1)
        votes.append(y[group[pick]])
        decoys.append(np.roll(y[group],1)[pick])
        priors.append(np.median(y[group]))
    ans = np.c_[np.median(votes,axis=0),np.full(len(z),.5),
                np.full(len(z),np.median(priors)),np.median(decoys,axis=0)]
    return ans,truth,d


def evaluate(src,dst,train,test,key,details,comparisons=102):
    pred,t,duration = predict(train,test,key)
    err = abs(pred-t[:,None])
    days,lines,_ = test
    labels = sorted(set(days))
    scores = np.array([err[days==day].mean(0) for day in labels])
    ms = np.mean([(err[days==day]*duration[days==day,None]).mean(0)
                  for day in labels],0)*1000
    diff = scores[:,1:]-scores[:,:1]
    omit = (diff.sum(0)-diff)/(len(labels)-1)
    idx = np.random.default_rng(4821).integers(len(labels),size=(19999,len(labels)))
    lower = np.quantile(diff[idx].mean(1),.05/comparisons,axis=0)
    print('test',src,dst,key,*np.round(np.r_[scores.mean(0),diff.mean(0),
          omit.min(0),lower,ms],9))
    n = (err[:,0]-err[:,1]).argmax()
    print('miss',src,dst,key,days[n],lines[n],round(t[n],9),*np.round(pred[n],9))
    if details:
        for label,row in zip(labels,scores):
            print('date',src,dst,key,label,*np.round(row,9))
    return diff.mean(0),omit.min(0),lower


def arguments():
    p = argparse.ArgumentParser()
    p.add_argument('paths',nargs=2,type=Path)
    p.add_argument('--dates',action='store_true')
    return p.parse_args()


DIRECTIONS = [('S01','S02'),('S02','S01'),('S01','noGAL'),('noGAL','S01')]


if __name__=='__main__':
    args = arguments()
    table = data(args.paths)
    for key in KEYS:
        scores = np.array([evaluate(a,b,table[a],table[b],key,args.dates) for a,b in DIRECTIONS])
        status = 'open'
        if np.min(scores[:2,0])<=0:
            status = 'fail'
        elif min(np.min(scores[:2]),np.min(scores[2:,0]))>0:
            status = 'candidate'
        print('status',key,status)
