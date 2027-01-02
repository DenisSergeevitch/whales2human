"""Replay the published synthetic echo experiment from ordinary NumPy seeds."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from math import floor
from pathlib import Path
import numpy as np


HASH = {
    'pieces':'a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74',
    'trials':'4d76374effacab53130f3bc12150f9845ed89cf53a328a6888487cf2c8e8dae4',
    'finds':'b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366',
}
SEA = {'gulf':(1,197368),'pacific':(2,200000)}
METHODS = ('first','ground','both')


def load(name):
    raw = Path('experiments/coda-catalogue/finder-test',name+'.csv').read_bytes()
    if sha256(raw).hexdigest()!=HASH[name]:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode().splitlines()))


def seed(place,kind,i):
    return [4,SEA[place][0],i]+([77] if kind=='far' else [])


def plant(g):
    n = int(g.integers(3,11))
    g.integers(2)  # rhythm donor
    g.integers(2)  # click donor
    g.uniform()    # position
    return n,f'{g.uniform(18,38):.3f}'


def proposals():
    # Two histories with the same generator state need only one continuation.
    for sea in SEA:
        for kind in ('near','far'):
            for i in range(120):
                g = np.random.default_rng(seed(sea,kind,i))
                frontier = [((),g.bit_generator.state)]
                for _ in range(12):
                    states = {}
                    for history,s in frontier:
                        for optional in ([False] if kind=='far' else [False,True]):
                            g.bit_generator.state = s
                            g.integers(2)       # host
                            if optional:
                                g.integers(2)   # known call
                            g.uniform()         # offset
                            state = g.bit_generator.state
                            path = history+(optional,)
                            states[str(state)] = (path,state)
                    frontier = list(states.values())
                    for path,state in frontier:
                        g.bit_generator.state = state
                        key = plant(g)
                        yield (sea,kind,key), (i,path,g.bit_generator.state)


def advance(g,n,fs,take):
    g.normal(0,1.5,n)
    if take:
        g.integers(2)  # start within the donor clicks
    draw = (g.uniform(.0025,.013),g.uniform(8,18),g.uniform(.03,.45),g.uniform(3,16))
    g.normal(0,.3e-3)
    g.normal(size=n*int(.03*fs))
    return draw


def extend(fs,state,keys):
    g = np.random.default_rng(0)
    paths = [(state,[])]
    for (n,_),next_key in zip(keys,keys[1:]):
        new = []
        for state,settings in paths:
            for take in (True,False):
                g.bit_generator.state = state
                draw = advance(g,n,fs,take)
                if plant(g)==next_key:
                    new.append((g.bit_generator.state,settings+[draw]))
        paths = new
        if not paths:
            break
    return [q for _,q in paths]


def independent(sea,kind,i,history,keys):
    # Second replay. Move the optional near integer after the uniform,
    # use a bound of 16 for nonessential integer choices, split the noise
    # by click and always consume the choice of starting click.
    g = np.random.Generator(np.random.PCG64(seed(sea,kind,i)))
    for extra in history:
        g.integers(16)
        g.random()
        if extra:
            g.integers(16)
    answers = []
    for j,k in enumerate(keys):
        n = int(g.integers(3,11))
        g.integers(16,size=2,dtype=np.int64)
        g.random()
        level = 18+20*g.random()
        assert k==(n,f'{level:.3f}')
        if j==13:
            break
        g.standard_normal(n)
        g.integers(16)
        u,v,w,x = g.random(4)
        answers.append((.0025+(.013-.0025)*u,8+10*v,.03+(.45-.03)*w,3+13*x))
        g.standard_normal()
        for _ in range(n):
            g.standard_normal(size=floor(.03*SEA[sea][1]))
    return answers


def recover(pieces,keys):
    options = defaultdict(list)
    for sig,p in proposals():
        options[sig].append(p)
    used,coverage,draws = set(),Counter(),{}
    paths = Counter()
    for k,p in pieces.items():
        seq = keys[k]
        assert len(seq)==14
        sea,kind = p['sea'],p['kind']
        possibilities = []
        for i,history,state in options[sea,kind,seq[0]]:
            for answers in extend(SEA[sea][1],state,seq):
                possibilities.append((i,history,answers))
        identities = {i for i,_,_ in possibilities}
        if len(identities)!=1:
            raise ValueError(f'Unresolved piece {k}')
        i = identities.pop()
        assert (sea,kind,i) not in used
        used.add((sea,kind,i))
        agree = independent(sea,kind,i,possibilities[0][1],seq)
        paths[len(possibilities)] += 1
        for j in range(13):
            settings = {x[j] for _,_,x in possibilities}
            if len(settings)>1:
                coverage[sea,'ambiguous'] += 1
                continue
            result = settings.pop()
            assert np.allclose(result,agree[j],rtol=0,atol=1e-12)
            coverage[sea,'assigned'] += 1
            draws[k,j] = result
    print('Pieces, all logged count/level pairs, paths',len(used),sum(map(len,keys.values())),dict(paths))
    print('First 13 slots',sorted(coverage.items()),'total assigned',len(draws))
    return draws


def calibrate(pieces,trials,draws):
    finds = load('finds')
    cuts,subsets = {},{}
    for rnd in ('1','2'):
        group = {k for k,p in pieces.items() if p['round']==rnd}
        h = sum(float(p['seconds']) for k,p in pieces.items()
                if k in group and p['hunting']=='1')/3600
        for way in METHODS:
            scores = sorted([float(t['score']) for t in finds if t['piece'] in group and t['method']==way],
                            reverse=True)
            cuts[rnd,way] = scores[floor(10*h)]
        eligible = [(k,j,t) for k in trials if k in group for j,t in enumerate(trials[k])
                    if float(t['level_db'])>=22]
        counted = Counter()
        for k,j,t in eligible:
            scores = {m:int(bool(t[m]) and float(t[m])>cuts[rnd,m]) for m in METHODS}
            counted.update(scores)
            if (k,j) in draws:
                subsets[k,j] = (float(t['level_db']),scores,draws[k,j])
        rates = [round(100*counted[k]/len(eligible),1) for k in METHODS]
        print('Round, calibrated cuts at ten/h',rnd,*(cuts[rnd,m] for m in METHODS))
        print('All eligible, first/ground/both hits and percentages',len(eligible),dict(counted),rates)
        assert rates==([26.8,31.6,45.0] if rnd=='1' else [20.7,25.8,42.9])
    return subsets


def compare(pieces,sub,rnd,way='ground',late=False,only=None):
    pooled = defaultdict(Counter)
    group = defaultdict(lambda:defaultdict(list))
    for (k,j),(level,score,draw) in sub.items():
        p = pieces[k]
        if p['round']!=rnd or (only in SEA and p['sea']!=only):
            continue
        if (only=='low' and level>=30) or (only=='high' and level<30):
            continue
        strong = draw[3]<=9.5 if late else draw[1]<=13
        group[k][strong].append((score['first'],score[way]))
        pooled[strong].update({'n':1,'first':score['first'],way:score[way]})
    byfile = defaultdict(list)
    count = 0
    for k,arms in sorted(group.items()):
        if len(arms)<2:
            continue
        p = pieces[k]
        key = p['sea'],p['recorder'],p['recording']
        byfile[key].append([np.mean(arms[t],axis=0) for t in [False,True]])
        count += sum(len(a) for a in arms.values())
    a = np.array([np.mean(byfile[k],axis=0) for k in sorted(byfile)])
    rates = a.mean(axis=0)
    delta = (a[:,1,1]-a[:,1,0])-(a[:,0,1]-a[:,0,0])
    assert abs(delta.mean() - (rates[1,1]-rates[1,0]-rates[0,1]+rates[0,0]))<1e-12
    rng = np.random.Generator(np.random.PCG64(5722))
    lo,hi = np.quantile(rng.choice(delta,(10000,len(delta))).mean(axis=1),[.025,.975])
    leave = (delta.sum()-delta)/(len(delta)-1)
    print('Round',rnd,way,'early' if not late else 'late',only or 'all')
    print('Pooled before within-piece gate, weak then strong',dict(pooled[False]),dict(pooled[True]))
    print('Matched pieces, placements, files',sum(map(len,byfile.values())),count,len(delta))
    print('Rates for first and comparison in weak then strong',np.round(rates,6).tolist())
    print(f'Difference {delta.mean():+.6f} 95% [{lo:+.6f},{hi:+.6f}] omit [{min(leave):+.6f},{max(leave):+.6f}]')
    return len(delta),delta.mean(),lo,hi


if __name__=='__main__':
    pieces = {p['piece']:p for p in load('pieces')}
    assert not any(p['recorder']=='dep04_s9' and p['recording'][:8]>='20200402' for p in pieces.values())
    trials = defaultdict(list)
    for r in load('trials'):
        if r['what']=='hidden':
            trials[r['piece']].append(r)
    keys = {k:[(int(x['clicks']),x['level_db']) for x in q] for k,q in trials.items()}
    assert set(pieces)==set(keys)
    draws = recover(pieces,keys)
    subset = calibrate(pieces,trials,draws)
    main = [compare(pieces,subset,rnd) for rnd in ('1','2')]
    ok = all(n>=30 and d>=.05 and lo>0 for n,d,lo,hi in main)
    fail = any(n>=30 and hi<.05 for n,d,lo,hi in main)
    print('Decision','support' if ok else 'opposes' if fail else 'unresolved')
    for rnd in ('1','2'):
        compare(pieces,subset,rnd,way='both')
        compare(pieces,subset,rnd,late=True)
        for kind in ('gulf','pacific','low','high'):
            compare(pieces,subset,rnd,only=kind)
    # Additional checks after the primary. Calibration stays fixed.
    complete = {k for k in pieces if all((k,j) in draws for j in range(13))}
    print('Exposed check, all 13 early slots identifiable',len(complete))
    for rnd in ('1','2'):
        compare(pieces,{q:v for q,v in subset.items() if q[0] in complete},rnd)
