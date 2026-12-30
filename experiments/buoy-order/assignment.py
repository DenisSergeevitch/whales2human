"""Follow-up. Keep only the stations that force a two-emission order."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as Q
from itertools import permutations, product
from directions import Scenario, SETTINGS, evaluate
from reading import distance2, verify
from independent import verify as check, measurements
from artificial import RECEIVERS,simulate


COMBINED = Scenario(14500,15000,5000,3000,True)
ALL = (0,1,2,3)


def screen(stations,motion,arrivals,setting,keep=ALL,verify_claim=True):
    assert setting.surface
    ordered = list(zip(*(sorted(pair) for pair in zip(*arrivals))))
    strong = []
    limit = (setting.high*(setting.pick+1)+9999)//10000
    for i in keep:
        observed = ordered[1][i]-ordered[0][i]
        error = motion[i]+1+setting.position+limit
        if observed*setting.low//10000>2*(error+stations[i][2]):
            strong.append(i)
    if verify_claim:
        independent = measurements(stations,motion,setting)
        assert strong==[i for i in keep if independent(ordered[1][i]-ordered[0][i],i,i)[0]>0]
    if len(strong)<2:
        return 'open',len(strong)
    result,strict = evaluate(stations,motion,ordered,setting,strong)
    assert strict
    if verify_claim:
        check(stations,motion,ordered,setting,strong,result,strict)
    return result[0].split('-')[0],len(strong)


def alternative(pair,mm,arrivals):
    """Try a causal direct pair after sorting differently at each station."""
    from rays import search_direct
    flip = [b<a for a,b in zip(*arrivals)]
    stamps = [tuple(arrivals[k^int(f)][j] for j,f in enumerate(flip)) for k in (0,1)]
    samples = [mm[4*(k^int(f))+j] for k in (0,1) for j,f in enumerate(flip)]
    times = tuple(dict(zip('ABCD',row)) for row in stamps)

    def proposals(k):
        loc = {s:tuple(Q(x,1000) for x in samples[4*k+j]) for j,s in enumerate('ABCD')}
        direct = replace(pair,positions=loc,arrivals_us=times)
        return search_direct(direct,k)

    second = list(proposals(1))
    if not second:
        return False
    for x,t in proposals(0):
        for y,u in second:
            if u<=t:
                continue
            r = distance2(x,y)
            if r*10**6>100*(u-t)**2 and r*10000**2<=(14691*(u-t))**2:
                assert verify((x,t,y,u),samples,stamps)==(True,False)
                return True
    return False


def concentration(data,ids):
    days = Counter(data[i][0].group[2] for i in ids)
    groups = Counter((data[i][0].group,tuple(sorted(data[i][0].tracks))) for i in ids)
    dates = {p.group[2] for p,*_ in data}
    remaining = [len(ids)-days[d] for d in dates]
    return len(days),len(groups),max(groups.values(),default=0),min(remaining),max(remaining)


def control():
    # The second source emits at exactly the earliest causal instant.
    first,second,delay = (0,0,100000),(146910,0,100000),100000
    direct = simulate(first,second,delay)
    surface = simulate(first,second,delay,255)
    paths = direct+surface
    options = list(permutations(range(4),2))
    setting = SETTINGS['surface']
    trials = 0
    for shift in range(len(options)):
        choice = [options[(shift+i)%len(options)] for i in ALL]
        columns = list(zip(*[[paths[k][i] for k in p] for i,p in enumerate(choice)]))
        assert screen(RECEIVERS,[0]*4,columns,setting,verify_claim=False)[0]=='open'
        trials += 1
    for pattern in product((0,1),repeat=4):
        rows = [[direct[k^v][i] for i,v in enumerate(pattern)] for k in (0,1)]
        assert screen(RECEIVERS,[0]*4,rows,setting,verify_claim=False)[0]=='open'
        trials += 1
    swapped = [row[:] for row in direct]
    swapped[0][2],swapped[1][2] = swapped[1][2],swapped[0][2]
    local = measurements(RECEIVERS,[0]*4,SETTINGS['direct'])
    lags = [local(v-u,j,j) for j,(u,v) in enumerate(zip(*swapped))]
    assert any(lo>0 for lo,_ in lags) and any(hi<0 for _,hi in lags)
    assert screen(RECEIVERS,[0]*4,swapped,setting)[0]=='open'
    print('Artificial mixtures and permutations retained',trials)


def followup(data,primary):
    control()
    reversals = set()
    for i,(_,stations,motion,arrivals,fit,_) in enumerate(data):
        if fit is None:
            continue
        limits = measurements(stations,motion,SETTINGS['direct'])
        observed = [limits(v-u,j,j) for j,(u,v) in enumerate(zip(*arrivals))]
        if any(lo>0 for lo,_ in observed) and any(hi<0 for _,hi in observed):
            reversals.add(i)
    rescue = {i for i in reversals if alternative(data[i][0],data[i][-1],data[i][3])}
    print('Original opposite orders with direct fits and verified causal reassignment',
          len(reversals),len(rescue))
    print('Reassignment dates, groups, largest group, deletion range',*concentration(data,rescue))
    for label,setting in (('surface',SETTINGS['surface']),('combined',COMBINED)):
        counts = Counter()
        guaranteed,stable = set(),set()
        for i,(_,stations,motion,arrivals,fit,_) in enumerate(data):
            mode,n = screen(stations,motion,arrivals,setting)
            counts['stations_'+str(n)] += 1
            counts[mode] += 1
            if mode=='open' or fit is None:
                continue
            assert not any(fit) and i not in rescue
            counts['fitted_'+mode] += 1
            guaranteed.add(i)
            dropped = [screen(stations,motion,arrivals,setting,
                              [j for j in ALL if j!=h])[0] for h in ALL]
            if 'open' not in dropped:
                stable.add(i)
        print(label,'arbitrary associations',dict(sorted(counts.items())))
        print('  with baseline fits',len(guaranteed),'primary retained',len(guaranteed & primary),
              'opposite retained',len(guaranteed & reversals))
        print('  dates, groups, largest group, deletion range',*concentration(data,guaranteed))
        print('  any receiver lost',len(stable),'among primary',len(stable & primary),
              'among opposite',len(stable & reversals))
        print('  remaining dates, groups, largest group, deletion range',*concentration(data,stable))
