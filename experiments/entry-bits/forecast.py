"""Competing starts from the observed prefix. See plan.md."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

T = 1000000
TAGS = '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split()
GROUP = {t: {'091':'090','100':'097','134':'133'}.get(t[:3], t[:3]) for t in TAGS}


@dataclass
class Issue:
    tag: str
    rec: str
    line: int
    tick: int
    time: int
    interior: bool
    label: int
    inputs: list


def micros(v):
    return int(round(Decimal(v)*T))


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Unexpected file version: {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def issues(path):
    bounds = {}
    deploy = Path(__file__).resolve().parents[1]/'behaviour-labels/deployments.csv'
    for r in checked(deploy,'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'):
        tag = r['tag'][5:]
        bounds[tag] = micros(r['on_whale_s']), micros(r['off_whale_s']) if tag != '091a' else 6431*T
    table = defaultdict(list)
    for i,r in enumerate(checked(path,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),2):
        tag = r['Tag'][2:]
        if tag in TAGS:
            t = micros(r['TsTo'])
            if bounds[tag][0] <= t <= bounds[tag][1]:
                role = float(r['Focal'])
                assert role in (0,1)
                table[tag].append((t,i,int(role),r))
    for tag in TAGS:
        lo,hi = bounds[tag]
        rows = sorted(table[tag])
        starts = [x[0] for x in rows]
        last = {r['REC']:s for s,_,_,r in rows}
        for j,(s,line,role,r) in enumerate(rows):
            if not role or not r['REC'].strip() or s-lo < 10*T:
                continue
            t, z = s, []
            for k in range(2,7):
                field = r['ICI'+str(k-1)]
                if not field or field.lower() == 'nan':
                    break
                g = micros(field)
                if not 15000 <= g <= 600000:
                    break
                t += g
                z.append(log(g/T))
                if t+2*T>hi or bisect_right(starts,t)-bisect_left(starts,s-2000)!=1:
                    break
                if k < 4:
                    continue
                prev = rows[bisect_left(starts,s-10*T):j]
                x = [int(k==5),int(k==6),log((t-s)/T)] + sorted(z) + [0.]*(5-len(z))
                for v in (0,1):
                    history = [a for a,_,f,_ in prev if f==v]
                    x.extend([len(history),log((t-(history[-1] if history else s-10*T))/T)])
                x.append(abs(z[-1]-sum(z[:-1])/(len(z)-1)))
                label = rows[j+1][2] if j+1<len(rows) and rows[j+1][0]<=t+2*T else 2
                yield Issue(tag,r['REC'],line,k,t,last[r['REC']]>=t+2*T,label,x)


def weights(rows):
    sizes = Counter(q.line for q in rows)
    per_tag = Counter(dict((q.line,q.tag) for q in rows).values())
    return np.array([1/(len(per_tag)*per_tag[q.tag]*sizes[q.line]) for q in rows])


def model(train, test, extra):
    x = np.array([r.inputs for r in train])[:, :12+extra]
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd<1e-10] = 1.
    def design(a):
        return np.column_stack((np.ones(len(a)), (a-mu)/sd))
    a = design(x)
    w = weights(train)
    y = np.eye(3)[[q.label for q in train]]
    def objective(flat):
        co = flat.reshape(-1,3)
        lp = log_softmax(a@co, axis=1)
        loss = -np.sum(w[:,None]*y*lp)+.005*np.sum(co[1:]**2)
        grad = a.T@(w[:,None]*(np.exp(lp)-y))
        grad[1:] += .01*co[1:]
        return loss, grad.ravel()
    result = minimize(objective,np.zeros(3*a.shape[1]),method='L-BFGS-B',jac=True,
                      options=dict(ftol=1e-13,gtol=1e-9,maxiter=1000))
    if not result.success:
        raise ValueError(result.message)
    co = result.x.reshape(-1,3)
    held = np.array([q.inputs for q in test])[:,:12+extra]
    def losses(values):
        lp = log_softmax(design(values)@co,axis=1)
        truth = np.array([q.label for q in test])
        binary = np.where(truth==0,lp[:,0],np.logaddexp(lp[:,1],lp[:,2]))
        return -np.column_stack((lp[np.arange(len(test)),truth],binary))/np.log(2)
    raw = losses(held)
    if not extra:
        return raw
    strata = defaultdict(list)
    for i,q in enumerate(test):
        strata[q.tag,q.rec,q.tick].append(i)
    for ids in strata.values():
        ids.sort(key=lambda i:(test[i].time,test[i].line))
    shifted = []
    for step in range(1,6):
        moved = held.copy()
        for ids in strata.values():
            moved[ids,-1] = np.roll(held[ids,-1],step)
        shifted.append(losses(moved))
    return raw,np.mean(shifted,axis=0),sum(len(ii) for ii in strata.values() if len(ii)>1)


def main(path):
    rows = list(issues(path))
    active = sum({0,1} <= {q.label for q in rows if q.tag==tag} for tag in TAGS)
    print('issues rows active_dates',len(rows),len({q.line for q in rows}),active)
    if active < 5 or len({q.line for q in rows}) < 100:
        return
    groups = sorted(set(GROUP.values()))
    observed, values, movable = [], [], 0
    for fold in groups:
        held = [q for q in rows if GROUP[q.tag]==fold]
        if not held:
            continue
        train = [q for q in rows if GROUP[q.tag]!=fold]
        base = model(train,held,0)
        full,null,n = model(train,held,1)
        movable += n
        observed.extend(held)
        values.extend(np.column_stack((base,base-full,base-null, null-full)))
    arr = np.array(values)
    print('movable',movable,'of',len(rows))
    print('subset issues rows other own none base3 base2 gain3 gain2 shifted_gain3 shifted_gain2 over_shift3 over_shift2')
    def summarize(name, select, report=True):
        indices = [i for i,q in enumerate(observed) if select(q)]
        sub = [observed[i] for i in indices]
        if not sub:
            print(name,'empty')
            return
        stats = weights(sub)@arr[indices]
        if report:
            labels = Counter(q.label for q in sub)
            print(name,len(sub),len({q.line for q in sub}),*(labels[i] for i in range(3)),
                  *(f'{x:+.7f}' for x in stats))
        return stats
    all_stats = summarize('all',lambda q:True)
    for tag in TAGS:
        summarize(tag,lambda q:q.tag==tag)
    for k in (4,5,6):
        summarize('click'+str(k),lambda q:q.tick==k)
    summarize('interior',lambda q:q.interior)
    omit = np.array([summarize(g,lambda q:GROUP[q.tag]!=g,False)[2:4] for g in groups])
    for g,v in zip(groups,omit):
        print('omit',g,*(f'{x:+.7f}' for x in v))
    print('range',*(f'{x:+.7f}' for x in [*omit.min(axis=0),*omit.max(axis=0)]))
    print('pass',bool(min(all_stats[2:4])>=.01 and omit.min()>0 and min(all_stats[-2:])>0))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
