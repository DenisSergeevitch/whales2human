"""Rational stress tests of the selection bound and the clock example."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from random import Random


def gain(cells, group):
    bins = defaultdict(lambda: [0,0])
    total = sum(cells.values())
    for (h,x,y), mass in cells.items():
        slot = bins[group(h,x)]
        slot[0] += mass
        slot[1] += mass*y
    return sum(F(m*m,n) for n,m in bins.values() if n)/total


def improvement(cells):
    return gain(cells, lambda h,x:(h,x))-gain(cells, lambda h,x:h)


def cap(s):
    return min(F(1,4), (1-s)/(4*s))


def verify(raw, chosen):
    assert sum(raw.values()) == 1 and improvement(raw)==0
    s = sum(chosen.values())
    if not s:
        return
    groups = {h for h,x,y in raw}
    weighted = F(0)
    for h in groups:
        before = sum(v for (hh,x,y),v in raw.items() if h==hh)
        after = sum(v for (hh,x,y),v in chosen.items() if h==hh)
        weighted += min(after, before-after)/(4*s)
    g = improvement(chosen)
    assert 0 <= g <= weighted <= cap(s)
    return s,g


def arbitrary():
    rng = Random(197)
    for _ in range(500):
        raw, chosen = {}, {}
        ph = rng.randrange(1,11)
        for h in range(2):
            px, py = rng.randrange(1,11), rng.randrange(1,11)
            for x,y in product(range(2),repeat=2):
                p = (ph if h else 11-ph)*(px if x else 11-px)*(py if y else 11-py)
                raw[h,x,y] = F(p,11**3)
                chosen[h,x,y] = raw[h,x,y]*F(rng.randrange(12),11)
        verify(raw,chosen)
    print('500 rational conditional null laws with varying H, X and selection checked')


def check_history(times, other):
    indices = [i for i,t in enumerate(times) if all(abs(t-u)>15 for u in other)]
    raw = [b-a for a,b in zip(times,times[1:])]
    joined = [times[j]-times[i] for i,j in zip(indices, indices[1:])]
    intact = [raw[i] for i,j in zip(indices, indices[1:]) if j==i+1]
    return len(indices)>=8 and all(sum(25<=d<=250 for d in seq)>=6
                                   for seq in (raw,joined,intact))


def width_key(t):
    # The quartiles lie on plateaus in all of these sequences.
    d = sorted(b-a for a,b in zip(t,t[1:]) if 25<=b-a<=250)
    assert len(t)>=8 and min(t)>=0 and max(t)<3000 and len(d)>=6
    def pick(j):
        i, rem = divmod((len(d)-1)*j,4)
        assert not rem or d[i]==d[i+1]
        return d[i]
    return F(pick(3),pick(1))


def records(mode, y, da, db):
    # Units of 0.01 s. Each clock carries one independent offset.
    b = [100*i+25+50*y+db for i in range(30)]
    phase = ([25],[69,81],[47,53],[25,75])[mode]
    if mode==3:
        a = [100*i+p+da for i in range(30) for p in phase]
    else:
        a = [100*i+phase[i%len(phase)]+da for i in range(30)]
    future = [25+db]
    for d in ([25]*3+[250]*4 if y else [100]*7):
        future.append(future[-1]+d)
    assert future[0] >= 15 and width_key(future) == 10**y
    assert width_key(b)==1 and len(b)==30
    keep = check_history(a,b) and check_history(b,a)
    assert keep == (mode==2 or (mode<2 and mode!=y))
    if keep:
        assert all(abs(t-u)>15 for t in a for u in b)
    return keep, width_key(a)


def sharp():
    samples = [(m,y,*records(m,y,da,db)) for m,y,da,db in
               product(range(4),range(2),(-2,2),(-2,2))]
    assert len({x for m,y,keep,x in samples if keep})==3
    for i in range(1,101):
        s = F(i,100)
        u = min(s,1-s)
        modes = (u, u, s-u, 1-s-u)
        raw, selected = defaultdict(F), defaultdict(F)
        for mode,y,keep,x in samples:
            p = modes[mode]/8
            raw[0,x,y] += p
            if keep:
                selected[0,x,y] += p
        assert verify(raw,selected)==(s,cap(s))
    print('100 retention rates, both clock offsets per role, exact equality')
    print('s = 1/2, gain = 1/4, no deletion in any selected history')


def weights():
    # A and B have independent fair bits. Within a B bit there are four
    # equiprobable blocks of A for each cue value. Match 3 if bits agree,
    # 1 otherwise. All cells have positive support.
    raw = {(0,x,y):F(1,4) for x,y in product(range(2),repeat=2)}
    acceptance = {k:F(3 if k[1]==k[2] else 1,4) for k in raw}
    kept = {k:v*acceptance[k] for k,v in raw.items()}
    assert verify(raw,kept) == (F(1,2),F(1,16))
    assert improvement({k:2*v for k,v in kept.items()}) == F(1,16)
    assert improvement({k:v/acceptance[k] for k,v in kept.items()}) == 0
    print('positive cells, G before and after coarse weighting = 1/16, full weighting = 0')


if __name__ == '__main__':
    arbitrary()
    sharp()
    weights()
