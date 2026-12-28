"""Recheck the primary field and control decisions via an explicit dual SOCP."""
from collections import Counter
from itertools import product
from math import ceil
import os
from pathlib import Path
import sys
from types import SimpleNamespace
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'

import clarabel
import numpy as np
from scipy import sparse
sys.path.insert(0,str(Path(__file__).resolve().parent))
import inputs


F = 33
TURNS = np.arange(3,36)*np.pi*.0025
PHASE = np.outer(np.arange(3,36),np.arange(120))
WINDOW = np.sin(np.pi*np.arange(120)/119)**2
DIRECT = np.exp(-2j*np.pi*PHASE/120)*WINDOW


def reconstruct(entry,raw,calls):
    spectra = []
    times = sorted(t for i in entry.lines for t in calls[i].times[:3])
    if len(entry.lines)==2:
        left,right = [calls[i].times[1] for i in entry.lines]
        assert int(left>right) == entry.truth
    for (i,c),key,reference,t in zip(entry.windows,entry.keys,entry.cuts,times):
        w = raw[i][c-360:c+361].astype(np.int64)
        z = 721*w-w.sum(axis=0)
        peak = int(np.argmax(np.sum(np.abs(z[120:601]),axis=-1)))+120
        assert key == w[peak-32:peak+32].astype('<i2').tobytes()
        segment = z[peak-60:peak+60]/721
        assert np.max(abs(segment-reference))<1e-10
        spectrum = DIRECT@segment
        other = np.fft.rfft(reference*np.hanning(120)[:,None],axis=0)[3:36]
        assert np.linalg.norm(spectrum-other) < 1e-10*np.linalg.norm(other)
        spectra.append(spectrum)
    return spectra


def solve(triple):
    """Minimize a sum of support functions, independently of the primal solver."""
    data = np.array([t/np.linalg.norm(t) for t in triple])
    power = (abs(data)**2).sum(axis=-1)
    # Coordinates (z,x,y). The first two inputs here are the endpoints.
    order = [0,2,1]
    amp = power[order]/2
    a,b = data[order,:,0],data[order,:,1]
    cross = b*a.conj()
    q = np.stack((abs(a)**2-abs(b)**2,2*cross.real,2*cross.imag),axis=-1)
    q /= np.where(power[order]>0,power[order],1)[...,None]
    # alpha[3], nu[2,F], support[3,F] with the central cone first in each bin.
    nv = 3+5*F
    nc = 3+2*F
    rows = 1+nc+10*F
    eq = np.zeros((rows,nv))
    eq[0,:3] = 1
    eq[1:1+nc,:nc] = -np.eye(nc)
    rhs = np.zeros(rows)
    rhs[0] = 1
    obj = np.zeros(nv)
    obj[nc:] = 1
    cones = [clarabel.ZeroConeT(1),clarabel.NonnegativeConeT(nc)]
    for j in range(F):
        k = 1+nc+10*j
        eq[k,nc+3*j] = -1
        eq[k+1:k+4,2] = -amp[2,j]*q[2,j]
        cones.append(clarabel.SecondOrderConeT(4))
        for i in (0,1):
            t = k+4+3*i
            b = 3+F*i+j
            eq[k+1:k+4,b] = -q[i,j]
            eq[t,nc+3*j+1+i] = -1
            eq[t+1,b] = 1
            eq[t+1,i] = -amp[i,j]*np.cos(2*TURNS[j])
            eq[t+2,i] = -amp[i,j]*np.sin(2*TURNS[j])
            cones.append(clarabel.SecondOrderConeT(3))
    cfg = clarabel.DefaultSettings()
    cfg.verbose = False
    cfg.max_threads = 1
    cfg.tol_feas = cfg.tol_gap_abs = cfg.tol_gap_rel = 1e-11
    sol = clarabel.DefaultSolver(sparse.csc_matrix((nv,nv)),obj,sparse.csc_matrix(eq),
                                 rhs,cones,cfg).solve()
    # Re-evaluate the lower bound with feasible nonnegative weights.
    weighted = np.maximum(0,np.asarray(sol.x[:nc]))
    weighted /= weighted[:3].sum()
    weights = weighted[:3,None]*amp
    nu = weighted[3:].reshape(2,F)
    support = np.sum(abs(weights[:2]*np.exp(2j*TURNS)-nu))
    vec = np.sum(q*np.vstack((nu,weights[2]))[...,None],axis=0)
    lower = np.sqrt(max(0,.5-support-sum(np.linalg.norm(vec,axis=-1))-1e-13))
    # Read a feasible center from the multipliers of the central support cones.
    z = np.array(sol.z[1+nc:]).reshape(F,10)
    m = -z[:,1:4]
    m /= np.linalg.norm(m,axis=1,keepdims=True)
    sigma = np.zeros((F,2,2),complex)
    sigma[:,0,0],sigma[:,1,1] = m[:,0],-m[:,0]
    sigma[:,1,0] = m[:,1]+1j*m[:,2]
    sigma[:,0,1] = sigma[:,1,0].conj()
    axis = np.linalg.eigh(sigma)[1][:,:,1]
    dot = abs((data*axis.conj()).sum(-1))
    cross = abs(data[...,1]*axis[:,0]-data[...,0]*axis[:,1])
    angle = np.arctan2(cross,dot)
    angle[[0,2]] -= TURNS
    upper = np.sqrt((power*np.sin(np.maximum(0,angle))**2).sum(axis=1).max())
    assert lower <= upper+1e-9
    return (max(0,lower-1e-9),upper+1e-9)


def compare(cases,training):
    outcome = Counter()
    for entry,waves,listed in cases:
        candidates = [v for g,v in training if g != entry.group]
        k = ceil(.9*len(candidates))-1
        top = sorted(v[1] for v in candidates)[k]
        bottom = sorted(v[0] for v in candidates)[k]
        options = [False,False]
        for j,k in product(range(2),repeat=2):
            costs = [solve([waves[i],waves[2+(i^j)],waves[4+(i^k)]]) for i in range(2)]
            good = max(x[1] for x in costs)+1e-6<bottom
            bad = max(x[0] for x in costs)>top+1e-6
            assert good or bad
            if good:
                options[j^listed] = True
        outcome[tuple(options)] += 1
    return [outcome[p] for p in ((True,False),(False,True),(True,True),(False,False))]


def main():
    args = inputs.arguments()
    references,controls,actual,pivot = inputs.prepare(args)
    reader,_ = inputs.readers(args)
    rows,raw = reader.read(SimpleNamespace(root=args.stereo_root or args.root,data=args.data))
    calls = {x.line:x for x in rows}
    spectra = {x.lines:reconstruct(x,raw,calls) for x in references+actual}
    print('direct Fourier spectra',sum(map(len,spectra.values())))
    training = [(x.group,solve(spectra[x.lines])) for x in references]
    pseudo = [(a,[p for xy in zip(spectra[a.lines],spectra[b.lines]) for p in xy],0)
              for a,b in controls]
    field = [(x,spectra[x.lines],x.truth) for x in actual]
    results = compare(pseudo,training),compare(field,training)
    print('dual controls listed exchanged both neither',*results[0])
    print('dual openings listed exchanged both neither',*results[1])
    assert results == ([19,0,10,4],[6,1,1,7])
    assert compare([p for p in field if p[0].lines==pivot],training) == [0,0,0,1]
    print('pivot neither')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
