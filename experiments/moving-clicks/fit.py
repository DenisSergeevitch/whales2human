"""Joint fit of a moving complex line to three normalized stereo spectra."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key] = '1'

import clarabel
import numpy as np
from scipy import sparse
from scipy.optimize import minimize_scalar


GUARD = 1e-9
FREQUENCY = np.arange(3,36)*1000.0


def spectrum(cut):
    return np.fft.rfft(cut*np.hanning(len(cut))[:,None],axis=0)[3:36]


def normalize(data):
    data = np.asarray(data,complex)
    energy = np.linalg.norm(data,axis=(-2,-1),keepdims=True)
    if np.any(energy == 0):
        raise ValueError('Zero energy in analyzed band')
    return data/energy


def measured(data):
    power = np.sum(abs(data)**2,axis=-1)
    v = data / np.sqrt(np.where(power>0,power,1))[...,None]
    v[power==0] = (1,0)
    a,b = v[...,0],v[...,1]
    q = np.stack((2*(a.conj()*b).real,2*(a.conj()*b).imag,abs(a)**2-abs(b)**2),axis=-1)
    return power,v,q


def program(a,q,angle):
    """Minimize the largest squared error. The middle has no angular slack."""
    n = len(angle)
    active = bool(np.any(angle))
    endpoints = (0,2) if active else ()
    # Variables are the 3-vectors m, endpoint pairs (w,y), and squared error.
    cols = 3*n+2*n*len(endpoints)+1
    linear = 3+n*len(endpoints)
    rows = linear+4*n+3*n*len(endpoints)
    matrix = np.zeros((rows,cols))
    rhs = np.zeros(rows)
    cones = [clarabel.NonnegativeConeT(linear)]
    matrix[:3,-1] = -1
    rhs[:3] = -a.sum(axis=1)/2
    for i in range(3):
        if i not in endpoints:
            matrix[i,:3*n] = (-q[i]*a[i,:,None]/2).ravel()
    j = linear
    for f in range(n):
        rhs[j] = 1
        matrix[j+1:j+4,3*f:3*f+3] = -np.eye(3)
        cones.append(clarabel.SecondOrderConeT(4))
        j += 4
    c,s = np.cos(2*angle),np.sin(2*angle)
    for k,i in enumerate(endpoints):
        for f in range(n):
            col = 3*n+2*(k*n+f)
            matrix[i,col:col+2] = -a[i,f]*np.array([c[f],s[f]])/2
            # w <= q_i dot m
            row = 3+k*n+f
            matrix[row,col] = 1
            matrix[row,3*f:3*f+3] = -q[i,f]
            rhs[j] = 1
            matrix[j+1,col] = matrix[j+2,col+1] = -1
            cones.append(clarabel.SecondOrderConeT(3))
            j += 3
    assert j == rows
    config = clarabel.DefaultSettings()
    config.verbose = False
    config.max_threads = 1
    config.tol_gap_abs = config.tol_gap_rel = config.tol_feas = 1e-11
    cost = np.zeros(cols)
    cost[-1] = 1
    result = clarabel.DefaultSolver(sparse.csc_matrix((cols,cols)),cost,
                                    sparse.csc_matrix(matrix),rhs,cones,config).solve()
    center = np.array(result.x[:3*n]).reshape(n,3)
    multipliers = np.maximum(0,np.asarray(result.z[:linear]))
    total = sum(multipliers[:3])
    if not (total > 0 and np.isfinite(multipliers).all() and np.isfinite(center).all()):
        raise ArithmeticError('No numerical solution proposal')
    multipliers /= total
    beta = multipliers[:3,None]*a/2
    nu = beta.copy()
    if active:
        nu[[0,2]] = multipliers[3:].reshape(2,n)
    return center,beta,nu


def lift(center,q):
    """Go to a hemisphere boundary in a direction nonnegative on three vectors."""
    normals = np.cross(q,np.roll(q,-1,axis=0))
    j = np.argmax(np.linalg.norm(normals,axis=-1),axis=0)
    h = normals[j,np.arange(len(j))]
    for f in np.flatnonzero(np.linalg.norm(h,axis=-1)<1e-10):
        target = q[0,f]
        h[f] = np.cross(target,np.eye(3)[np.argmin(abs(target))])
    sign = np.where(np.sum(h*q.sum(axis=0),axis=-1)>=0,1,-1)
    h *= (sign/np.linalg.norm(h,axis=-1))[:,None]
    m = center/np.maximum(np.linalg.norm(center,axis=-1,keepdims=True),1)
    dot = (h*m).sum(axis=-1)
    t = np.sqrt(np.maximum(0,dot**2+1-(m*m).sum(axis=-1)))-dot
    m = m+t[:,None]*h
    return m/np.linalg.norm(m,axis=-1,keepdims=True)


def line(m):
    """Return one normalized complex representative of each unit three-vector."""
    x,y,z = m.T
    result = np.zeros((len(z),2),complex)
    upper = z>=0
    result[upper,0] = np.sqrt((1+z[upper])/2)
    result[upper,1] = (x[upper]+1j*y[upper])/(2*result[upper,0])
    result[~upper,1] = np.sqrt((1-z[~upper])/2)
    result[~upper,0] = (x[~upper]-1j*y[~upper])/(2*result[~upper,1])
    return result/np.linalg.norm(result,axis=-1,keepdims=True)


def primal(data,m,delta):
    u = line(m)
    dot = np.abs(np.sum(data*u.conj(),axis=-1))
    det = np.abs(data[...,0]*u[:,1]-data[...,1]*u[:,0])
    r = np.maximum(0,det*np.cos(delta)-dot*np.sin(delta))
    return np.linalg.norm(r,axis=1).max()


def dual(beta,nu,q,delta):
    """All nonnegative proposals give valid lower bounds in exact arithmetic."""
    central = (nu[...,None]*q).sum(axis=0)
    support = np.hypot(beta*np.cos(2*delta)-nu,beta*np.sin(2*delta))
    return beta.sum()-np.linalg.norm(central,axis=1).sum()-support.sum()


def independent(data,v,m,beta,nu,delta):
    """Use explicit projections and complex Hermitian matrices instead."""
    a = line(m)
    b = np.column_stack((-a[:,1].conj(),a[:,0].conj()))
    x = (data*a.conj()).sum(-1)
    y = (data*b.conj()).sum(-1)
    turn = np.minimum(np.arctan2(abs(y),abs(x)),delta)
    w = (np.cos(turn)*np.exp(1j*np.angle(x)))[...,None]*a
    w += (np.sin(turn)*np.exp(1j*np.angle(y)))[...,None]*b
    assert np.max(abs(np.linalg.norm(w,axis=-1)-1)) < 1e-12
    assert np.min(abs((a.conj()*w).sum(axis=-1))-np.cos(delta)) > -1e-12
    residual = data-w*(w.conj()*data).sum(-1,keepdims=True)
    upper = np.linalg.norm(residual,axis=(-1,-2)).max()
    matrix = np.einsum('if,ifk,ifl->fkl',nu,v,v.conj())
    eig = np.linalg.eigvalsh(matrix)
    support = abs(beta*np.exp(2j*delta)-nu).sum()
    lower = .5-(eig[:,1]-eig[:,0]).sum()-support
    return lower,upper


def fit(triple,angle):
    """Return a guarded numerical bracket of the relative error, not its square."""
    data = normalize(triple)
    n = data.shape[1]
    assert data.shape == (3,n,2) and angle.shape == (n,)
    assert 0 <= np.min(angle) <= np.max(angle) <= np.pi/2
    power,v,q = measured(data)
    center,beta,nu = program(power,q,angle)
    delta = np.stack((angle,np.zeros(n),angle))
    m = lift(center,q)
    ub = primal(data,m,delta)
    # Exact fits can be numerically delicate near zero squared loss.
    # The unmodified middle is always a permitted central trajectory.
    direct = primal(data,q[1],delta)
    if direct < ub:
        m,ub = q[1],direct
    lb2 = dual(beta,nu,q,delta)
    alt,check = independent(data,v,m,beta,nu,delta)
    assert abs(lb2-alt) < 1e-11 and abs(ub-check) < 1e-11
    lower = np.sqrt(max(0,min(lb2,alt)-1e-13))
    assert lower <= ub+GUARD
    return np.array([max(0,lower-GUARD),min(1,max(ub,check)+GUARD)])


def pair_reference(x,y,angle):
    """Independent two-line minimax by a scalar weighted dual."""
    x,y = normalize([x,y])
    a,b = (np.sum(abs(z)**2,axis=1) for z in (x,y))
    alpha = np.arctan2(abs(x[:,0]*y[:,1]-x[:,1]*y[:,0]),abs((x.conj()*y).sum(-1)))
    remaining = np.maximum(0,alpha-angle)
    dot = np.cos(remaining)**2
    det = np.sin(remaining)**2
    def objective(weight):
        u,v = weight*a,(1-weight)*b
        gap = np.sqrt((u-v)**2+4*u*v*dot)
        d = u+v+gap
        return -np.divide(2*u*v*det,d,out=np.zeros_like(d),where=d>0).sum()
    opt = minimize_scalar(objective,bounds=(0,1),method='bounded',options={'xatol':1e-12})
    return np.sqrt(max(0,-opt.fun))


def edge(x,y,angle):
    result = fit([x,y,y],angle)
    check = pair_reference(x,y,angle)
    assert result[0]-1e-8 <= check <= result[1]+1e-8
    return result
