"""Does the current buzz's peak rate improve the next-duration forecast?"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite, log, log1p
from pathlib import Path

import numpy as np

MANIFEST = 'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d'
OLD = 'dswp/buzz_events.csv'
NEW = 'ceti2024/buzz_features.csv'
SPEED = 'pitch_adaptive_speed_3d_m_s'


def table(root, name, digest):
    path = root/'data'/name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Checksum mismatch for {name}')
    with path.open(newline='', encoding='utf8') as f:
        yield from csv.DictReader(f)


def number(r, k):
    return float(r[k] or 'nan')


def events(stream, old):
    data, off_grid = {}, []
    for line, r in enumerate(stream, 2):
        key = (r['deployment_id' if old else 'unit_id'], r['dive_id'], int(r['buzz_order_in_dive']))
        if key in data or key[2] < 1:
            raise ValueError(key)
        r['line'] = line
        data[key] = r
        peak = number(r,'max_click_rate_hz')
        if abs(round(1.5*peak)/1.5-peak) > 1e-6:
            off_grid.append(line)
    print('DSWP' if old else 'CETI',len(data),'events, peaks off 2/3 Hz grid',len(off_grid))
    return data


def peak(t, grid, eps=0.):
    start = np.searchsorted(t, grid-.15-eps)
    stop = np.searchsorted(t, grid+.15+eps)
    # Nonnegative counts, so a full window attains the maximum.
    return np.convolve(stop-start,np.ones(5,dtype=int),'valid').max()/1.5


def rebuild(data, stream):
    times = defaultdict(list)
    for r in stream:
        t = times[r['event_id']]
        if len(t)+1 != int(r['click_index']):
            raise ValueError('Unexpected click order')
        t.append(float(r['click_time_from_buzz_start_s']))
    diff, drop, mismatches, sensitive = [], [], [], 0
    shortest = 0
    for r in data.values():
        key = r['event_id']
        t = np.array(times.pop(key))
        d = np.diff(t)
        if (len(t)!=int(r['n_clicks']) or t[0]!=0 or min(d)<0 or
                abs(t[-1]-number(r,'buzz_duration_s')) > 1e-6):
            raise ValueError(key)
        grid = np.arange(0,t[-1],.05)
        if len(grid)<5:
            raise ValueError(key)
        label = number(r,'max_click_rate_hz')
        shortest += int(min(d)>0 and abs(label-1/min(d))<=1e-6)
        r['rebuilt'] = p = peak(t,grid)
        r['deleted'] = q = peak(np.delete(t,1+d.argmin()),grid)
        lo,hi = peak(t,grid,-1e-9),peak(t,grid,1e-9)
        sensitive += int(hi>lo)
        if not lo-1e-6 <= label <= hi+1e-6:
            raise ValueError('Outside edge bounds')
        diff.append(abs(p-label))
        drop.append(p-q)
        if diff[-1]>1e-6:
            mismatches.append(key)
    if times or min(drop)<-1e-6 or max(drop)>10/3+1e-6:
        raise ValueError('Unmatched clicks or impossible drop')
    print('agree with reciprocal minimum gap',shortest)
    print('reconstructed disagreements',len(mismatches),'max',max(diff),'edge sensitive',sensitive)
    print(*mismatches)
    print('peaks reduced by deleting one click',sum(d>1e-6 for d in drop),'max',max(drop))


@dataclass
class Case:
    group: str
    dive: tuple
    k: int
    lines: tuple
    y: float
    last: float
    x: list
    earlier: float
    peak: float


def features(r,old,speed):
    d,n,m,p,h = (number(r,key) for key in ('buzz_duration_s','n_clicks','median_click_rate_hz',
                                            'max_click_rate_hz','ramp_up_duration_s'))
    if not (all(map(isfinite,(d,n,m,p,h))) and min(d,n,m,p)>0 and h>=0):
        return
    x = [log(d),log(n),log(m),log1p(h)]
    if speed:
        z = number(r,'avg_depth_m' if old else 'depth_mean_m')
        v = number(r,'pre_buzz_vertical_velocity_m_s' if old else 'pre_buzz_vertical_speed_mps')
        s = number(r,speed if old else 'speed_3d_mps')
        if not all(map(isfinite,(z,v,s))) or s<=0:
            return
        x.extend([z,v,abs(v),log(s)])
    return x


def triples(data,old,speed=SPEED,field='max_click_rate_hz'):
    x = {key:features(r,old,speed) for key,r in data.items()}
    reasons, rows = Counter(), []
    for (tag,dive,k), r in data.items():
        previous,following = (tag,dive,k-1),(tag,dive,k+1)
        if previous not in data:
            reasons['no predecessor'] += 1
        elif x[previous] is None or x[tag,dive,k] is None:
            reasons['incomplete history'] += 1
        elif following not in data:
            reasons['no successor'] += 1
        else:
            a,b = data[previous],data[following]
            y = number(b,'buzz_duration_s')
            if not isfinite(y) or y<=0:
                reasons['unknown duration'] += 1
                continue
            rows.append(Case(r['individual_id'] if old else tag,(tag,dive),k,
                             tuple(e['line'] for e in (a,r,b)),log(y),x[tag,dive,k][0],
                             [log1p(k),*x[previous],*x[tag,dive,k]],
                             log(number(a,'max_click_rate_hz')),log(number(r,field))))
    print('train' if old else 'test',len(rows),'groups, tags, dives',
          len({r.group for r in rows}),len({r.dive[0] for r in rows}),len({r.dive for r in rows}),
          dict(reasons))
    return rows


def array(rows, attr):
    return np.array([getattr(r,attr) for r in rows])


def weights(rows):
    n = Counter(r.group for r in rows)
    return np.array([1/(len(n)*n[r.group]) for r in rows])


def fit(train,test,cols):
    def design(rows):
        return np.column_stack([array(rows,attr) for attr in ['x',*cols]])
    w,y,x = weights(train),array(train,'y'),design(train)
    mu = w@x
    sd = np.sqrt(w@((x-mu)**2))
    z = (x-mu)/sd
    a = z.T*w
    beta = np.linalg.solve(a@z+.01*np.eye(len(mu)),a@(y-w@y))/sd
    return w@y+(design(test)-mu)@beta,beta[-1]


def rotation(test, pred, slope, score):
    w,y,v = weights(test),array(test,'y'),array(test,'peak')
    cells = defaultdict(list)
    for i,r in enumerate(test):
        cells[r.dive].append(i)
    rng = np.random.default_rng(20261221)
    null = np.zeros(9999)
    for key in sorted(cells):
        ix = sorted(cells[key],key=lambda i:test[i].k)
        costs = []
        for j in range(len(ix)):
            shifted = pred[ix]+slope*(np.roll(v[ix],j)-v[ix])
            costs.append(w[ix]@((shifted-y[ix])**2))
        null += np.array(costs)[rng.integers(len(ix),size=len(null))]
    print('rotation tail',1+sum(null<=score+1e-12),'of 10000, mean error',null.mean())


def audit(test,base,full,slope):
    y,w = array(test,'y'),weights(test)
    errors = np.array([(base-y)**2,(full-y)**2]).T
    gain = errors[:,0]-errors[:,1]
    groups = array(test,'group')
    gains = []
    for unit in sorted(set(groups)):
        mask = groups==unit
        gains.append(gain[mask].mean())
        print(unit,mask.sum(),'base, full, gain',*errors[mask].mean(0),gains[-1])
    gains = np.array(gains)
    drop = (gains.sum()-gains)/(len(gains)-1)
    boot = np.random.default_rng(590).choice(gains,(10000,len(gains))).mean(1)
    print('unit wins',sum(gains>0),'drop one',drop.min(),drop.max(),
          'bootstrap',np.quantile(boot,[.025,.975]))
    print('events helped, hurt, ties',sum(gain>0),sum(gain<0),sum(gain==0))
    for i in [np.argmax(w*gain),np.argmin(w*gain)]:
        r = test[i]
        print('case',r.dive,r.k,r.lines,'actual, base, full seconds',
              *np.exp([y[i],base[i],full[i]]),'weighted gain',w[i]*gain[i])
    rotation(test,full,slope,w@errors[:,1])


def score(name, train, test, writer):
    w,y = weights(test),array(test,'y')
    pred = {'constant':np.full(len(y),weights(train)@array(train,'y')), 'copy':array(test,'last')}
    for key,cols in [('base',()),('current',('peak',)),('previous',('earlier',)),
                     ('both',('earlier','peak'))]:
        if name!='primary' and key in ('previous','both'):
            continue
        pred[key],b = fit(train,test,cols)
        if key=='current':
            slope = b
    print(name,'log MSE, pooled MSE, seconds MAE, pooled MAE')
    loss = {}
    for key,z in pred.items():
        squared,absolute = (y-z)**2,abs(np.exp(y)-np.exp(z))
        loss[key] = w@squared
        print(key,loss[key],squared.mean(),w@absolute,absolute.mean())
    gain = loss['base']-loss['current']
    print('gain',gain,'relative',gain/loss['base'],'log peak slope',slope)
    if name=='primary':
        print('increment with previous peak',loss['previous']-loss['both'])
        audit(test,pred['base'],pred['current'],slope)
    if writer:
        for i,r in enumerate(test):
            for model,z in pred.items():
                writer.writerow([name,model,*r.dive,r.k,*r.lines,y[i],z[i],(y[i]-z[i])**2])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path,help='parent of data/')
    p.add_argument('--details',type=Path,help='new local TSV for every forecast, log seconds')
    args = p.parse_args()
    pins = {r['path']:r['sha256'] for r in table(args.root,'manifest.csv',MANIFEST)}
    def read(name):
        return table(args.root,name,pins['data/'+name])
    old,new = events(read(OLD),True),events(read(NEW),False)
    rebuild(old,read('dswp/buzz_clicks.csv'))
    handle = args.details.open('x',newline='') if args.details else None
    try:
        writer = csv.writer(handle,delimiter='\t',lineterminator='\n') if handle else None
        if writer:
            writer.writerow('variant model tag dive k previous_row current_row next_row actual fitted loss'.split())
        a,b = triples(old,True),triples(new,False)
        score('primary',a,b,writer)
        score('acoustic',triples(old,True,None),triples(new,False,None),writer)
        score('original-speed',triples(old,True,'avg_speed_3d_m_s'),b,writer)
        for mode in ('rebuilt','deleted'):
            score(mode,triples(old,True,field=mode),b,writer)
    finally:
        if handle:
            handle.close()


if __name__ == '__main__':
    main()
