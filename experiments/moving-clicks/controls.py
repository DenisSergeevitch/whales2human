"""Known solutions, invariances and independent edge checks."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fit


def compatible(a,b,tol=1e-8):
    return a[0] <= b[1]+tol and b[0] <= a[1]+tol


def exercise():
    # Three unit vectors equally spaced on a great circle of the sphere.
    triple = np.array([[[1,np.exp(2j*np.pi*k/3)]] for k in range(3)])
    static = np.zeros(1)
    whole = fit.fit(triple,static)
    assert whole[0] <= np.sqrt(.5) <= whole[1]
    for i,j in ((0,1),(1,2),(2,0)):
        e = fit.edge(triple[i],triple[j],static)
        assert e[0] <= .5 <= e[1] and e[1] < .6 < whole[0]
    print('one bin, every pair 0.5, joint sqrt(1/2), decision threshold 0.6')
    # A full allowance fits every line. Collinear and antipodal cases.
    full = fit.fit(triple,np.full(1,np.pi/2))
    assert full[0] == 0 and full[1]<1e-7
    same = np.repeat(triple[:1],3,axis=0)
    assert fit.fit(same,static)[1]<1e-6
    antipodes = np.array([[[1,0]],[[0,1]],[[1,0]]],complex)
    for d in (0,np.pi/6,np.pi/3,np.pi/2):
        band = np.array([d])
        out = fit.fit(antipodes,band)
        expected = np.sin((np.pi/2-d)/2)
        assert out[0] <= expected <= out[1] and out[1]-out[0]<1e-6
    print('shared, antipodal and unrestricted motion checked')
    rng = np.random.default_rng(4280)
    tested = 0
    worst = 0
    for n in (1,5,33):
        for k in range(15):
            dat = rng.normal(size=(3,n,2))+1j*rng.normal(size=(3,n,2))
            if k == 1 and n>1:
                dat[1,0] = 0
            phase = np.exp(2j*np.pi*rng.random((3,n,1)))
            amplitude = np.array([.1,2,7])[:,None,None]
            h = rng.uniform(0,.35,n)
            primary = fit.fit(dat,h)
            other = [fit.fit(d,h) for d in (dat[::-1],dat[...,::-1],dat*phase*amplitude)]
            assert all(compatible(primary,ref) for ref in other)
            lo = fit.fit(dat,np.minimum(2*h,np.pi/2))
            hi = fit.fit(dat,np.zeros(n))
            assert lo[0] <= primary[1] and primary[0] <= hi[1]
            for i,j in ((0,1),(1,2),(0,2)):
                v = fit.edge(dat[i],dat[j],h*(j-i))
                assert v[0] <= primary[1]
            worst = max(worst,primary[1]-primary[0])
            tested += 1
    print('random triples',tested,'independent edge fits',3*tested,
          'all primary widths below 1e-5',int(worst<1e-5))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    exercise()
