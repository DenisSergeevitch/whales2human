"""Four-point analytic certificate and refined acceleration bracket."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import PRIMARY, V, WIDE, positions, decide


def margin(x, radius, acc):
    p = (x[:,4] - x[:,0])/40
    q = (x[:,3] - x[:,1])/20
    d = ((x[:,0] + x[:,4]) - (x[:,1] + x[:,3]))/2
    norm = lambda t: np.linalg.norm(t,axis=1)
    a = radius[0] + radius[4]
    b = radius[1] + radius[3]
    size = norm(d)
    nz = np.where(size > 0,size,1.)
    n = d / nz[:,None]
    rq = q - 2*np.sum(n * q,axis=1)[:,None]*n
    cap = (a+b)/2 + 150*acc
    drift = 2*cap/nz * np.minimum(norm(p),norm(q))
    bound = 5*acc + a/40 + b/20 + drift
    return np.where(size > cap,norm(p-rq)-bound,np.nan)


def main():
    separate = positions('separate',PRIMARY)
    print('A     analytic exclusions / abstentions / minimum margin (m/s)')
    for a in (0.,0.01,0.02,0.05,0.1,0.2,0.5,1.):
        delta = margin(separate,PRIMARY,a)
        print(f'{a:.2f}',np.sum(delta>1e-7),np.isnan(delta).sum(),f'{np.nanmin(delta):+.6f}')
    controls = [
        (positions('side', PRIMARY), PRIMARY, 0),
        (positions('surface', PRIMARY), PRIMARY, 0),
        (positions('parallel', PRIMARY)[V[:,0]==0], PRIMARY, 0),
        (positions('side', PRIMARY, True), PRIMARY, 0.05),
    ]
    bumped = positions('side', PRIMARY)
    bumped[:,3,1] += 10
    bigger = PRIMARY.copy()
    bigger[3] += 10
    controls.append((bumped,bigger,0))
    scores = np.concatenate([margin(x,b,a) for x,b,a in controls])
    print('known mirrors / exclusions / abstentions',len(scores),np.sum(scores>1e-7),
          np.isnan(scores).sum())
    assert not np.any(scores>1e-7)
    candidates = separate[decide(separate,PRIMARY,0.05,WIDE)!='reject']
    assert len(candidates)==3
    print('A (0.001 m/s^2) / number excluded / unknown / number passing at changes')
    prior = None
    for i in range(20,51):
        states = decide(candidates,PRIMARY,i/1000,WIDE)
        counts = tuple(int((states==v).sum()) for v in ['reject','unknown','pass'])
        if counts!=prior:
            print(i,*counts)
            prior=counts

    # Exploratory after the declared bracket. Check both necessary
    # inequalities at a common acceleration using all 244 cases.
    print('post hoc A / analytic / triples / either / minimum velocity margin (m/s)')
    for i in (32,33,36,37,100,200):
        a = i/1000
        score = margin(separate,PRIMARY,a)
        fail = score > 1e-7
        states = decide(separate,PRIMARY,a,WIDE)
        assert not np.any(states=='unknown') and np.isfinite(score).all()
        no = states=='reject'
        print(f'{a:.3f}',fail.sum(),no.sum(),(fail|no).sum(),f'{score.min():+.6f}')


if __name__=='__main__':
    main()
