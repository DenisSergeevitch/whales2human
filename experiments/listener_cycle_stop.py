"""Generous bound on power when the first event ends each fixed risk interval."""
from fractions import Fraction
from math import ceil

from bisect import bisect_right
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np


source = Path(__file__).with_name('listener_cycle.py')
digest = 'b3ab601da08136cbd0405ed74a8dc684dc67f43024e127afb9d06eff305b682f'
if not __debug__ or source.is_symlink() or sha256(source.read_bytes()).hexdigest()!=digest:
    raise ValueError('Check flags and script version')
api = runpy.run_path(str(source))
S, STEP, TEST, OTHER, Clock = (api[k] for k in ('S','STEP','TEST','OTHER','Clock'))
inputs, read_sensor, measure, fit_pitch = (api[k] for k in ('inputs','read_sensor','measure','fit_pitch'))


def adaptive_upper(blocks, multiplier, J=50, K=500):
    """Stop each block on the first event. Permit any adaptive change of
    conditional log odds within ±abs(d)*log(multiplier). Return an upper
    bound on power at size .05, given the supplied list of contrasts.
    """
    assert all(type(u) is int for u in (multiplier,J,K))
    assert multiplier in (2, 4, 10) and 2 <= J <= 1000 and 2 <= K <= 1000
    N, V = 10**7, 10**8
    # K*N*V <= 10**18 fits signed 64 bit.
    i = np.arange(K + 1, dtype=np.int64)
    F = (np.maximum(K - 2*i, 0)*V + K - 1)//K
    cost = Fraction()
    used = 0

    def branch(f, a, b):
        # a, b are conditional probabilities in units of 1/N.
        # At null prior i/K, w is K*N times the branch mass.
        # k + rem/w is K times its posterior probability of the null.
        w = i*a + (K - i)*b
        k, rem = np.divmod(K*i*a, w)
        return (w - rem)*f[k] + rem*f[np.minimum(k + 1, K)]

    for block in reversed(blocks):
        event = F.copy()
        for d in reversed(block):
            assert abs(d) <= 2
            if d == 0:
                continue
            # Increase |d| to 0.001 units. Certify the square root L/D
            # of the enlarged odds multiplier by integer powers.
            n = ceil(1000*abs(Fraction(float(d))))
            D = 100000
            L = ceil(D*multiplier**(n/2000))
            while L**2000 < multiplier**n * D**2000:
                L += 1
            assert L > D and L**2000 >= multiplier**n * D**2000
            cost += Fraction(L - D, (L + D)*J*J)
            used += 1
            j = range(1, J)
            # Equal steps in [1 + (r-1)p]^(-1/2), r = (L/D)^2.
            a = [u*(2*J*L - u*(L - D)) for u in j]
            pn = [N*b*D**2//((L + D)*((J - u)*L + u*D)**2) for u, b in zip(j, a)]
            qn = [N*b//((L + D)*J**2) for b in a]
            p, q = np.array([pn, qn], dtype=np.int64)[:, :, None]
            assert ((0 < p) & (p < N) & (0 < q) & (q < N)).all()
            pos = branch(event, p, q) + branch(F, N-p, N-q)
            neg = branch(F, p, q) + branch(event, N-p, N-q)
            top = np.maximum(pos, neg).max(axis=0)
            # Include p=0 and p=1 explicitly and round the value up.
            F = np.maximum(np.maximum(F, event), (top + K*N - 1)//(K*N))
            assert np.all((0 <= F) & (F <= V))
    ans = min(Fraction(1), cost + min(
        (Fraction(int(F[z]), V) + Fraction(used, N) + Fraction(z, 20*K))*K/(K-z)
        for z in range(K)))
    return ceil(ans*10**5)/10**5


def next_start_profiles(calls, tag, trace):
    """Fixed prospective cue windows nested inside wearer-start intervals.

    Counterfactual ticks use pitch and the known cue only. Preserve an
    additional, more speculative schedule through age 8 regardless of resets.
    """
    assert tag in TEST or tag in OTHER
    own = sorted(t for t, _, wearer, _ in calls if wearer)
    external = sorted(t for t, _, wearer, _ in calls if not wearer)
    assert len(own) == len(set(own))
    groups = []
    anchors = set()
    for i, b in enumerate(own):
        start = b + S + (-(b + S)) % STEP
        end = own[i + 1] if i + 1 < len(own) else 10**14
        if start >= end:
            continue
        ticks = range(start, b + 8*S + 1, STEP)
        groups.append((b, end, ticks))
        anchors.add(b)
        anchors.update(ticks)
    fits = fit_pitch(tag, trace, anchors, 1)
    repeated, extended = [], []
    windows = observed = hits = 0
    for b, end, ticks in groups:
        until = -1
        block, all_ticks = [], []
        for t in ticks:
            k = bisect_right(external, t - STEP) - 1
            if k < 0 or t >= external[k] + 4*STEP:
                continue
            if t not in fits or b not in fits:
                continue
            tick = Clock(0, t, b, [], True, False, False, 0)
            _, g, h, *_ = measure(tick, fits)
            all_ticks.append(g - h)
            if t < end:
                observed += 1
                hits += int(end <= t + STEP)
                if t >= until:
                    # No later cue extends this window. Enroll again only
                    # after expiry, while this wearer start is still current.
                    windows += 1
                    until = external[k] + 4*STEP
                    first = t
            if t < until:
                assert t <= first + 2*STEP and t - S < first
                block.append(g - h)
        if block:
            repeated.append(block)
        if all_ticks:
            extended.append(all_ticks)
    return repeated, extended, (windows, observed, hits)


def next_start_bounds(root,clean):
    calls, bad, sensors = inputs(root)
    print('exclude disputed credits',clean)
    if clean:
        calls = {tag:[r for r in rows if r[1] not in bad] for tag,rows in calls.items()}
    for tags in (TEST, OTHER):
        locked, extended = [], []
        counts = np.zeros(3, dtype=int)
        for tag in tags:
            a, b, x = next_start_profiles(calls[tag], tag, read_sensor(*sensors[tag]))
            locked.extend(a)
            extended.extend(b)
            counts += x
        print('tags, windows, observed flags, hits', tags, counts)
        for name, profiles in [('reserved', locked), ('extended', extended)]:
            print(name, 'intervals, possible flags', len(profiles), sum(map(len, profiles)))
            for m in ((2, 4, 10) if name == 'reserved' else (2,)):
                print('odds multiplier, upper power at .05', m, adaptive_upper(profiles, m))


def validate_power():
    # One binary trial with unrestricted hazard achieves q(.05).
    for m in (2,4,10):
        for d in (0., .001, .2, .5, 1., 1.7, 2.):
            r=m**d
            exact=r/(19+r)
            cap=adaptive_upper([[d]],m)
            assert cap>=exact-1e-12
            assert cap-exact < .003
            assert adaptive_upper([[-d]],m)==cap
    assert adaptive_upper([[0.,0.],[]],4)==.05
    # Compare arbitrary adaptive policies by enumeration.
    rng=np.random.default_rng(20261222)
    for it in range(24):
        blocks=[[float(v) for v in rng.uniform(-2,2,k)] for k in (3,1,2)]
        m=(2,4,10)[it%3]
        cap=adaptive_upper(blocks,m,J=20,K=50)
        def walk(i,k,a,b):
            if i>=len(blocks):
                yield a,b
                return
            if k>=len(blocks[i]):
                yield from walk(i+1,0,a,b)
                return
            p=rng.random()
            r=m**(blocks[i][k]*rng.uniform(-1,1))
            q=r*p/(1-p+r*p)
            yield from walk(i+1,0,a*p,b*q)
            yield from walk(i,k+1,a*(1-p),b*(1-q))
        for _ in range(20):
            pairs=sorted(walk(0,0,1.,1.),key=lambda x:-x[1]/x[0])
            assert len(pairs)==4*2*3
            assert all(abs(sum(v)-1)<1e-12 for v in zip(*pairs))
            power=0.
            left=.05
            for p,q in pairs:
                fraction=min(1.,left/p)
                power+=q*fraction
                left-=p*fraction
                if left<=0:break
            assert power<=cap+1e-10
    print('one-step formulas and 480 randomized stopped trees checked')


if __name__=='__main__':
    validate_power()
    for clean in (True,False):
        next_start_bounds(Path(sys.argv[1]),clean)
