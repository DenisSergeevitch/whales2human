"""Second calculation. No import of the scoring, rendering or upstream code."""
from collections import Counter
import csv
from decimal import Decimal as D, getcontext
from hashlib import sha256
from math import hypot, sqrt
from pathlib import Path
import sys
from random import Random

import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter

getcontext().prec = 42
EPS = D('.000001')
C = D(1500)
K = D('1.5')


def read(path):
    assert sha256(path.read_bytes()).hexdigest() == 'c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46'
    with path.open() as file:
        data = csv.reader(file,delimiter='\t')
        fields = next(data)
        for n, values in enumerate(data,2):
            r = dict(zip(fields,values,strict=True))
            views = [r[k+'_ipi_ms'] for k in ('d1','d2','e1','e2')]
            q = [D(r[k+'_q'] or 0) if views[j] else 0
                 for j,k in enumerate(('d1','d2','e1','e2'))]
            side = int(min(q[1:3]) > min(q[::3]))
            if min(q[side],q[3-side]) >= 2:
                if abs(D(views[side])-D(views[3-side])) <= D('.15'):
                    yield n,r,side,views,q


def bound(r, side, views, q, stress):
    H,h,T,S,W = [D(r[k]) for k in ('z_h_m','h_bot_m','dur_s','dt_med_ms','dt_drift_ms')]
    V = 20 if stress else 10
    tol = D('.50') if stress else D('.25')
    budget = V*C*(T+(D('2.01') if stress else D('.01')))/(C-V)
    U = H+h
    def gradient(lag,depth):
        x = lag*K/(2*depth)
        return x/(1-x*x).sqrt()
    P = gradient(S-1,H)
    Q = gradient(max(0,S-W-1),H)
    def geometry(i,j):
        a,b = D(views[i])-tol,D(views[j])+tol
        A,B = gradient(a,h),gradient(b,h)
        near = U/(A+Q)
        far = (U-K*b/2)/(B-Q) if B>Q else D('Infinity')
        # Test existence of a nonnegative radius satisfying both half-planes.
        def empty(L):
            upper = (U+L*(1+A*A).sqrt())/(P+A)
            lo = U-K*b/2-L*(1+B*B).sqrt()
            return lo-max(D(0),B-P)*upper > EPS
        return empty(budget),empty(0),max(D(0),far-near)
    med,stat,need = geometry(side,3-side)
    both = med or need > budget+EPS
    same = sum(geometry(i,i+2)[2] for i in range(2) if min(q[i],q[i+2]) >= 2)
    return stat or need>EPS,med,both,both or same>budget+EPS


def invert(H,h,w,pulse,direct):
    # Solve for absolute path length by subtracting squared ranges.
    if not 0<w<2*H or not 0<pulse<2*h:
        return None
    den = 2*(H*pulse+(h*w if direct else -h*w))
    if den <= 0:
        return None
    path = (4*h*H*(H+h)-H*pulse**2-h*w*w)/den
    D0 = path if direct else path-w
    z = w*(2*D0+w)/(4*H)
    if D0<=0 or not 0<=z<=H or D0<H-z:
        return None
    return sqrt(D0*D0-(H-z)**2),z,D0


def construct(r,side,views,sign):
    H,h,T,lag,span = [float(r[k]) for k in ('z_h_m','h_bot_m','dur_s','dt_med_ms','dt_drift_ms')]
    n = int(r['n_pairs'])
    w0,w1 = [1.5*(lag+j*sign*span/2) for j in [-1,1]]
    pts = [invert(H,h,w,1.5*float(views[(2*side if k==0 else 3-2*side)]),k==side)
           for k,w in enumerate((w0,w1))]
    if None in pts:
        return None
    a,b = pts
    R,s = max(a[0],b[0]),max(w0,w1)
    den = sqrt(4*H*H-s*s)
    if s*hypot(.5,R/den)>H:
        return None
    t = T+(a[2]-b[2])/1500
    dr,dw = abs(a[0]-b[0]),abs(w0-w1)
    dz = s*dr/den + dw*(.5+R*(2*H)**2/den**3)
    m = n//4
    speed = hypot(dr,dz)*(n-1)/(t*(n-1-2*m))
    if speed <= 0 or speed >= 20:
        return None
    return speed,sign,a[0],b[0],w0,w1,H,h,t,n


def acoustic_paths(candidate, fixed=False):
    v,_,x,y,u,w,H,h,T,n = candidate
    i = np.arange(n)
    t = T*i/(n-1)
    fraction = np.clip((i-n//4)/(n-1-2*(n//4)),0,1)
    if fixed:
        fraction[:] = 0
    r = (1-fraction)*x + fraction*y
    s = (1-fraction)*u + fraction*w
    z = s*.5*np.sqrt(1+r*r/(H*H-s*s/4))
    assert max(np.hypot(np.diff(r),np.diff(z))/np.diff(t)) <= v+1e-7
    return t,np.array([np.hypot(r,d) for d in (H-z,H+z,H+2*h-z,H+2*h+z)])


def opposing(r,side,values,q,cert):
    _,_,r0,r1,w0,w1,H,h,T,n = cert
    def z(s,x):
        return s*hypot(.5,x/sqrt(4*H*H-s*s))
    out = []
    for k in (0,1):
        idx = k + (2 if k==side else 0)
        if q[idx] < 2:
            continue
        a = 0 if k==0 else n//2
        b = n//2-1 if k==0 else n-1
        def part(j):
            f = max(0,min(1,(j-n//4)/(n-2*(n//4)-1)))
            return r0+f*(r1-r0), w0+f*(w1-w0)
        radii,delays = zip(part(a),part(b))
        low,high = z(min(delays),min(radii)),z(max(delays),max(radii))
        # A bottom lag increases with vertical separation and falls with range.
        def extra(dist,depth):
            return (hypot(dist,depth+2*h)-hypot(dist,depth))/1.5
        y1,y2 = (H+low,H+high) if idx>=2 else (H-high,H-low)
        target = float(values[idx])
        out.append(extra(max(radii),y1)-.25 <= target <= extra(min(radii),y2)+.25)
    return out


def spectrum(candidate,kind,arrays=None):
    """Analytic interference spectrum of two separated Ricker pulses per cut."""
    emit,L = acoustic_paths(candidate,kind=='fixed') if arrays is None else arrays
    loc = np.rint(200000*(emit+L/1500)).astype(int)
    # Validate the analytic simplification. The simulated cuts isolate both
    # complete pulses, with no other arrival and both in the untapered part.
    sorted_marks = np.sort(loc.flatten())
    assert min(np.diff(sorted_marks)) > 200
    for root in loc[:2]:
        count = np.searchsorted(sorted_marks,root+4500)-np.searchsorted(sorted_marks,root-500)
        assert np.all(count == 2)
    assert (loc[2:]-loc[:2]).max() < 3999
    frequencies = np.arange(99,820)*(200000/16384)
    assert 1200 < frequencies[0] < 1213 and 9987 < frequencies[-1] < 10000
    arg = 2*np.pi*frequencies
    j = np.arange(0,101)
    p = j*6000*np.pi/200000
    x = (1-2*p*p)*np.exp(-p*p)
    shape = (2*np.cos(np.outer(arg,j/200000))@x-x[0])**2
    lag = 1+np.arange(976)*.02
    win = np.sin(np.pi*np.arange(721)/720)**2
    mat = win[:,None]*np.exp(1j*np.outer(arg,lag/1000))
    readings = []
    for j in [0,1]:
        tau = (loc[j+2]-loc[j])/200000
        rho = L[j]/(2*L[j+2])
        if kind=='single':
            rho *= 0
        if kind=='internal':
            tau[:] = .006
            rho[:] = .5
        h = 1 + rho[:,None]**2 + 2*rho[:,None]*np.cos(np.outer(tau,arg))
        y = np.log(h*shape[None,:]*(1000/L[j,None].T)**2 + 1e-18)
        curve = (y-y.mean(axis=1)[:,None])@mat
        curve /= np.maximum(np.linalg.norm(curve,axis=1)[:,None]/sqrt(len(lag)),abs(curve)*.5)
        for half in np.split(curve,[len(emit)//2]):
            e = abs(sum(half))**2/len(half)
            g = gaussian_filter1d(e/np.clip(median_filter(e,size=201),1,None),4)
            # The reference grid is generated by arange, whose 10.00 is
            # just above 10. Keep 2.20 through 9.98 ms inclusively.
            f = np.arange(60,450)
            peak = f[g[f].argmax()]
            rivals = f[(abs(f-peak)>=18)&(abs((f+50)-2*(peak+50))>=23)
                       &(abs((f+50)-3*(peak+50))>=28)]
            readings.append((round(lag[peak],3),round(g[peak]/max(3,max(g[rivals])),3)))
    quality = [q for _,q in readings]
    j = int(min(quality[1:3])>min(quality[::3]))
    ok = min(quality[j],quality[3-j])>=2 and abs(readings[j][0]-readings[3-j][0])<=.15
    return j, bool(ok), readings


def planted():
    # Numerical guard only. Every path is known to be below the speed
    # limit. Use its full delay range, never the smoothed one here.
    rng = Random(3794)
    for line in range(400):
        H = rng.uniform(800,1400)
        sec = rng.uniform(35,140)
        time = np.linspace(0.,sec,65)
        x = rng.uniform(2200,6500)+rng.uniform(-4,4)*time
        z = rng.uniform(130,240)+rng.uniform(-.75,.75)*time
        d,e = np.hypot(x,H-z),np.hypot(x,H+z)
        surf = (e-d)/1.5
        a,b = (np.hypot(x,H+40-z)-d)/1.5,(np.hypot(x,H+40+z)-e)/1.5
        r = dict(z_h_m=str(H),h_bot_m='20',dur_s=str(sec+(d[-1]-d[0])/1500),
                 dt_med_ms=str(np.median(surf)),dt_drift_ms=str(np.ptp(surf)))
        marks = [str(y+rng.uniform(-.25,.25)) for y in (a[2],a[40],b[25],b[62])]
        for side in (0,1):
            assert not any(bound(r,side,marks,[3]*4,False)[1:])
    print('400 moving ray controls, two orientations each, no false exclusions')


def main(path):
    tally = Counter()
    for line,r,k,lag,q in read(path):
        ocean = r['ocean']
        for stress in (False,True):
            for i, reject in enumerate(bound(r,k,lag,q,stress)):
                tally[ocean,int(stress),i] += reject
        options = [sol for s in [-1,1] if (sol:=construct(r,k,lag,s))]
        if not options:
            continue
        w = min(options)
        tally[ocean,1,4] += 1
        if w[0] > 10-1e-6:
            continue
        tally[ocean,0,4] += 1
        other = opposing(r,k,lag,q,w)
        assert not any(other)
        print(line, 'speed %.6f'%w[0], 'other failures',len(other))
        for kind in ('moving','fixed','single','internal'):
            direction,ok,pairs = spectrum(w,kind)
            print(' ',kind,int(ok),direction,*(f'{v:.3f}' for p in pairs for v in p))
            assert ok == (kind=='internal' or (kind=='moving' and line!=50))
            if kind=='moving' and ok:
                assert direction==k
                assert all(abs(pairs[i][0]-float(lag[i]))<=.25 for i in (k,3-k))
    for ocean in ['Atlantic','Pacific']:
        for i in (0,1):
            print(ocean,i,'static median range union witnesses',*(tally[ocean,i,j] for j in range(5)))


if __name__ == '__main__':
    planted()
    main(Path(sys.argv[1]))
