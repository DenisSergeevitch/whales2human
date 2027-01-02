"""Fit two measured vectors by applying the same average of 3D rotations."""
from math import sqrt
import numpy as np


def cross_matrix(x):
    a,b,c=x
    return np.array([[0,-c,b],[c,0,-a],[-b,a,0]])


def complete(pair):
    """Complete an orthonormal two-frame with the right-handed normal."""
    return np.column_stack((pair,np.cross(pair[:,0],pair[:,1])))


def midpoint(F,X):
    """For rank-two F, return two proper rotations and cos(optimal radius)."""
    G=F.T@F
    upper=np.linalg.cholesky(G).T
    E=np.linalg.solve(upper.T,F.T).T
    target=np.linalg.solve(upper.T,X.T).T
    U,s,Vt=np.linalg.svd(target,full_matrices=False)
    if s[0]>1+1e-10:
        raise ValueError('incompatible with common rotation averaging')
    s1,c=np.minimum(s,1.)
    a,b=(E@Vt.T).T
    t=sqrt(max(0,(s1*s1-c*c)/(1-c*c))) if c<1 else 0.
    n=t*a+sqrt(max(0,1-t*t))*np.cross(a,b)
    H=c*np.eye(3)+(1-c)*np.outer(n,n)
    S=sqrt(max(0,1-c*c))*cross_matrix(n)
    # H sends a,b to orthogonal vectors with lengths s1,c.
    # At zero length the completion can use any compatible direction.
    first=H@a/s1 if s1>1e-12 else a
    Q=complete(U)@complete(np.column_stack((first,b))).T
    return Q@(H+S),Q@(H-S),Q,c


def joint(X,Y):
    """Unknown fixed fields, two samples. Construct an optimal field pair."""
    H=X.T@X
    K=Y.T@Y
    if min(np.linalg.matrix_rank(X),np.linalg.matrix_rank(Y))<2:
        G=H+K+np.eye(2)
        q=0.
    else:
        L=np.linalg.cholesky(H)
        W=np.linalg.inv(L)
        lam,U=np.linalg.eigh(W@K@W.T)
        G=L@U@np.diag(np.maximum(lam,1))@U.T@L.T
        q=sqrt(max(0,min(lam[0],1/lam[1])))
    F=np.vstack((np.linalg.cholesky(G).T,np.zeros(2)))
    return F,midpoint(F,X),midpoint(F,Y),q


def dot(u,v):
    return np.einsum('ij,ij->i',u,v)


def ratios(power):
    lo=np.minimum(power[:-1],power[1:])
    hi=np.maximum(power[:-1],power[1:])
    return np.divide(lo,hi,out=np.ones_like(lo),where=hi>0)


def from_cos(q):
    return np.degrees(np.arccos(np.clip(q,0.,1.)))


def spreads(a,m):
    """Joint radius, one-channel floor and two uncertain-data lower bounds."""
    aa,mm,am=dot(a,a),dot(m,m),dot(a,m)
    det=aa*mm-am*am
    mixed=aa[:-1]*mm[1:]+aa[1:]*mm[:-1]-2*am[:-1]*am[1:]
    first,second=det[:-1],det[1:]
    # det(H-tK) = det(H) - mixed*t + det(K)*t*t.
    root=np.sqrt(np.maximum(0,mixed*mixed-4*first*second))
    denom=mixed+root
    valid=(first>0)&(second>0)&(denom>0)
    q=np.sqrt(np.divide(2*np.minimum(first,second),denom,
                        out=np.zeros_like(denom),where=valid))
    D=from_cos(np.sqrt(np.minimum(ratios(aa),ratios(mm))))
    cosine=np.divide(abs(am),np.sqrt(aa*mm),out=np.ones_like(am),where=aa*mm>0)
    scale=np.sqrt(np.divide(2,1-cosine,out=np.full_like(am,np.inf),where=cosine<1))
    answers=[from_cos(q),D]
    for noise in (.001,.005):
        eta=noise*np.maximum(scale[:-1],scale[1:])
        allowance=np.ones_like(q)
        ok=valid&(eta<1)
        allowance[ok]=q[ok]*(1+eta[ok])/(1-eta[ok])
        answers.append(from_cos(allowance))
    return answers
