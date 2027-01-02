"""Classify row multiplicity on published seven-mark features."""
import csv
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

E = Path(__file__).absolute().parents[1]
FEATURES = ['spectrum','level','distance','gap','agree']


def read(name, digest):
    f = E / ('id-'+name+'-decisions.csv')
    if sha256(f.read_bytes()).hexdigest()!=digest:
        raise ValueError(f.name)
    with f.open() as s:
        return list(csv.DictReader(s))


def model(train, target, keys):
    def values(rows):
        return np.array([[float(r[k]) for k in keys] for r in rows])
    x = values(train)
    mu, sd = x.mean(0), x.std(0)
    sd[sd==0] = 1
    z = np.column_stack([np.ones(len(x)),(x-mu)/sd])
    y = np.array([int(r['tracks'])>=2 for r in train],int)
    w = len(x)/(2*np.bincount(y)[y])

    def loss(b):
        a = z@b
        penalty = b.copy()
        penalty[0] = 0
        value = w@(np.logaddexp(0,a)-y*a)+penalty@penalty/2
        return value, z.T@(w*(expit(a)-y))+penalty

    fit = minimize(loss,np.zeros(z.shape[1]),method='BFGS',jac=True,tol=1e-8)
    if np.max(np.abs(fit.jac))>=1e-5:
        raise ArithmeticError(fit.message)
    return (values(target)-mu)/sd @ fit.x[1:] + fit.x[0] >= 0


def summarize(t,p):
    one = t==1
    multi = t>=2
    if not one.any() or not multi.any():
        return 'undefined'
    return '%.4f'%(100*(1-p[one].mean()+p[multi].mean())/2)


def evaluate(src, train, name, rows):
    mono = name=='2005'
    issued = src+'_issue' if mono else 'issued'
    guesses = [model(train,rows,x) for x in [FEATURES,['spectrum'],['level']]]
    guesses.append(np.array([bool(int(r[issued])) for r in rows]))
    blocks = np.array([r['day' if mono else 'block'] for r in rows])
    for key in (['rows','names'] if mono else ['tracks']):
        t = np.array([int(r[key]) for r in rows])
        assert min(t)>=1
        print(src,'to',name,key,'n',len(rows),'one two many',
              sum(t==1),sum(t==2),sum(t>=3))
        for title,p in zip(['count','spectrum','level','issued'],guesses):
            print(title,'false splits, missed, double hits, 3+ hits, BA%',
                  sum(p&(t==1)),sum(~p&(t>1)),sum(p&(t==2)),sum(p&(t>=3)),summarize(t,p))
            if mono:
                print('errors',*[r['component'] for r,e in zip(rows,p!=(t>=2)) if e])
        for block in sorted(set(blocks))+(['undated'] if name=='Remote' else []):
            keep = blocks!=block if block!='undated' else ~np.char.startswith(blocks,'CETI')
            print('omit',block,sum(keep),'false splits',sum(keep&guesses[0]&(t==1)),
                  'of',sum(keep&(t==1)),'BA%',*[summarize(t[keep],p[keep]) for p in guesses])


if __name__=='__main__':
    source = read('partitionrisk','b0d8bbde39c0e98d58d412550f45586ab0ccf979ae8b1d7b567ab6b4db7aaf53')
    mono = read('riskmono','63906f6fda8dba25186f5ffede66919f9240d930907f525323495d9e66074c51')
    sets = {p:[r for r in source if r['panel']==p and int(r['clipped'])==0]
            for p in ['S04','Remote']}
    for src,opp in [('S04','Remote'),('Remote','S04')]:
        evaluate(src,sets[src],'2005',mono)
        evaluate(src,sets[src],opp,sets[opp])
