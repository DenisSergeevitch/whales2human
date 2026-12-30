"""Independent exact checks and temporary recreation. Standard library only."""
import csv, math, sys, tempfile
from pathlib import Path
from itertools import product
from fractions import Fraction as Q
D=Path(__file__).resolve().parent
def read(n):
    with (D/(n+'.csv')).open(encoding='utf-8') as f:return list(csv.DictReader(f))

def close(a,b):
    if not math.isclose(float(a),float(b),rel_tol=2e-11,abs_tol=2e-11):
        raise AssertionError((a,b))

def clock_test():
    rows=read('clocks')
    keys=set()
    # Each step represents 5 microseconds at 200 kHz.
    for r in rows:
        key=tuple(r[k] for k in ('single_rms_ms','gap_ms','law','rule'))
        assert key not in keys
        keys.add(key)
        s,g,law,rule=key
        t=int(Q(s)*200)
        gap=int(g)*200
        margin=t if rule=='rms_as_hard_bound' else 0
        n=pos=neg=ma=mb=md=0
        for i in range(10000):
            a=t if i%2 else -t
            if law=='shared': b=a
            elif law=='independent': b=t if (i//2)%2 else -t
            elif law=='opposite': b=-a
            elif law=='rare_opposite':
                a=a*10 if i<100 else 0
                b=-a
            else:raise ValueError(law)
            t1=40000+a
            t2=40000+gap+b
            pos+=int(t1+margin<t2-margin)
            neg+=int(t2+margin<t1-margin)
            ma+=a*a
            mb+=b*b
            md+=(b-a)**2
            n+=1
        assert ma==mb==n*t*t and n==int(r['weight'])
        close(r['first_rms_ms'],s)
        close(r['second_rms_ms'],s)
        close(r['diff_rms_ms'],math.sqrt(md/n)/200)
        assert [int(r[k]) for k in ('decided','wrong','abstain')]==[pos+neg,neg,n-pos-neg]
        if pos+neg:close(r['risk'],Q(neg,pos+neg))
        else:assert r['risk']==''
    assert len(keys)==32

def geometry_test():
    rows=read('travel')
    keys=set()
    for r in rows:
        d,both,v=[int(r[k]) for k in ('range_m','position_sum_m','delta_speed_m_s')]
        keys.add((d,both,v))
        # Collinear shifts realize the triangle inequality at both extrema.
        amax=min(2,both)
        bmax=both-amax
        diffs=[]
        for x,y,z,j,k in product(range(-amax,amax+1),range(-bmax,bmax+1),
                range(-v,v+1),(-1,1),(-1,1)):
            path=abs((d+y)-x)
            actual=Q(path,1500+z)+Q(j,1000000)+Q(k,200000)
            diffs.append(1000*(actual-Q(d,1500)))
        close(r['predicted_ms'],Q(2*d,3))
        close(r['min_error_ms'],min(diffs))
        close(r['max_error_ms'],max(diffs))
        limit=max(map(abs,diffs))
        close(r['abs_limit_ms'],limit)
        assert int(r['below_1ms'])==(limit<1)
        assert int(r['below_20ms'])==(limit<20)
    assert keys==set(product((20,200,908),(0,2,4),(0,10,30))) and len(rows)==len(keys)

def exact():
    nmin=next(i for i in range(1,1000) if Q(19,20)**i<=Q(1,20))
    rows=read('zero')
    assert [int(r['hypothetical_n']) for r in rows]==[48,58,59,180,192]
    for r in rows:
        n=int(r['hypothetical_n'])
        a,b=0.,1.
        for _ in range(72):
            m=(a+b)/2
            if (1-m)**n>.05:a=m
            else:b=m
        close(r['upper_one_sided_95'],(a+b)/2)
        assert nmin==int(r['n_min'])==59 and int(r['passes'])==(n>=nmin)

def sensitivity_checks():
    if not __debug__:raise RuntimeError('Assertions required')
    clock_test()
    geometry_test()
    exact()
    sys.path.insert(0,str(D))
    from sensitivity import export
    with tempfile.TemporaryDirectory() as t:
        temp=Path(t)
        export(temp)
        for n in ('clocks.csv','travel.csv','zero.csv'):
            assert (D/n).read_bytes()==(temp/n).read_bytes()
    print('PASS 32 clock combinations, 27 propagation ranges, 5 zero-failure bounds, all 3 CSV replays')

MARGINS = (8, 48, 8)
INDEPENDENT = tuple(tuple(a*b//64 for b in MARGINS) for a in MARGINS)
LOW = ((4, 0, 4), (0, 48, 0), (4, 0, 4))
HIGH = ((0, 8, 0), (8, 32, 8), (0, 8, 0))
ASYMMETRIC = ((2, 2, 4), (6, 40, 2), (0, 6, 2))


def distributions():
    """Enumerate *integer* weights. The page also proves the real bounds."""
    small_rows = [(i, 8-i-k, k) for i in range(9) for k in range(9-i)]
    for first, last in product(small_rows, repeat=2):
        middle = tuple(total-i-j for total, i, j in zip(MARGINS, first, last))
        if min(middle) < 0:
            continue
        table = (first, middle, last)
        cross = sum((i-1)*(j-1)*table[i][j] for i,j in product(range(3), repeat=2))
        if cross == 0:
            yield table


def measure(table, s):
    """Expand masses into ticks, with A first and then with B first."""
    assert tuple(map(sum, table)) == tuple(map(sum, zip(*table))) == MARGINS
    ticks = (-2*s, 0, 2*s)
    pairs = [(ticks[i], ticks[j]) for i,j in product(range(3), repeat=2)
             for _ in range(table[i][j])]
    assert len(pairs) == 64
    for marks in zip(*pairs):
        assert sum(marks) == 0 and sum(x*x for x in marks) == 64*s*s
    diffs = [b-a for a,b in pairs]
    assert sum(e*e for e in diffs) == 128*s*s
    reversals = []
    for gap in (200, -200):
        measured = [(gap+b)-a for a,b in pairs]
        assert 0 not in measured
        reversals.append(sum(gap*d < 0 for d in measured))
    return tuple(reversals), sorted(map(abs, diffs))


def main_comparison():
    tables = list(distributions())
    assert len(tables) == len(set(tables))
    print('Integer tables with fixed margins and zero covariance:', len(tables))
    for s in (500, 1320):
        scores = {}
        for table in tables:
            (lower, upper), absolute = measure(table, s)
            (x, _, y), _, (z, _, w) = table
            t = x+w
            assert y+z == t and t <= 8
            assert (lower, upper) == (16-t-z, 16-t-y)
            assert measure(tuple(zip(*table)), s) == ((upper, lower), absolute)
            scores[table] = lower
        assert min(scores.values()) == scores[LOW] == 4
        assert max(scores.values()) == scores[HIGH] == 16
        assert scores[INDEPENDENT] == 13
        assert ASYMMETRIC in scores
        both, _ = measure(ASYMMETRIC, s)
        assert both == (12, 8)
        print(f's={s/200:.1f} ms, +1 ms, all 64 decided. '
              f'Low {scores[LOW]}, independent {scores[INDEPENDENT]}, high {scores[HIGH]}.')
        print('Same absolute differences, matrix vs transpose:', *both)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    main_comparison()
    sensitivity_checks()
    print('All checks passed.')
