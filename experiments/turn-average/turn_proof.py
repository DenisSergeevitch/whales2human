"""Numerical challenges to the two-vector and two-sample constructions."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from turn_geometry import midpoint, joint, spreads


def verify(F,X,record):
    a,b,center,c=record
    for rotation in a,b,center:
        assert np.max(abs(rotation.T@rotation-np.eye(3)))<1e-8
        assert abs(np.linalg.det(rotation)-1)<1e-8
    for end in a,b:
        assert abs((np.trace(center.T@end)-1)/2-c)<1e-8
    assert np.max(abs((a+b)@F/2-X))<1e-8
    # Whiten by a symmetric decomposition instead of a triangular one.
    lam,U=np.linalg.eigh(F.T@F)
    B=X@U@np.diag(lam**(-.5))
    assert abs(np.linalg.svd(B,compute_uv=False).min()-c)<1e-8
    return c


def verify_pair(X,Y,expected=None):
    F,a,b,q=joint(X,Y)
    c=min(verify(F,X,a),verify(F,Y,b))
    assert abs(c-q)<1e-8
    if expected is not None:
        assert abs(q-expected)<1e-8
    xx=np.stack((X,Y))
    angle=spreads(xx[:,:,0],xx[:,:,1])[0][0]
    assert abs(np.cos(np.deg2rad(angle))-q)<1e-8
    return q


def main():
    E=np.eye(3)[:,:2]
    for i in range(11):
        for j in range(i+1):
            X=E@np.diag([i*.1,j*.1])
            assert abs(verify(E,X,midpoint(E,X))-j*.1)<1e-8
            verify_pair(E,X,j*.1)
    print('66 singular value pairs including zeros and repeats passed')
    X=E@np.array([[1.,1.],[0.,0.]])
    for Y in (1.001*E,X):
        try:
            midpoint(E,Y)
        except ValueError:
            continue
        raise AssertionError('expansion was accepted')
    verify_pair(X,X,0.)
    verify_pair(E,np.zeros_like(E),0.)
    verify_pair(np.zeros_like(E),np.zeros_like(E),0.)
    verify_pair(E,E,1.)
    # The same fields can produce the expansion X with asynchronous channels.
    turn=np.array([[0,1,0],[-1,0,0],[0,0,1]])
    assert np.linalg.det(turn)==1 and np.array_equal(turn.T@turn,np.eye(3))
    assert np.array_equal(X,np.column_stack((E[:,0],turn@E[:,1])))
    # Rank-one hidden fields reduce to one direction, even with a zero column.
    for row in ([1.,0.],[0.,1.],[1.,1.],[1.,-2.]):
        F=np.outer(E[:,0],row)
        assert np.allclose((turn+turn.T)@F,0.)
        assert np.array_equal((np.eye(3)+np.eye(3))@F/2,F)
    print('coincident, singular and asynchronous examples passed')
    rng=np.random.default_rng(4225)
    for _ in range(500):
        X,Y=rng.standard_normal((2,3,2))
        q=verify_pair(X,Y)
        # A third route. X Y^+ maps Yu to Xu and kills the normal to Y.
        scales=[np.linalg.norm(A@np.linalg.pinv(B),2) for A,B in ((X,Y),(Y,X))]
        assert abs(1/max(scales)-q)<1e-8
    print('500 full two-sample reconstructions passed at 1e-8 tolerance')


if __name__=='__main__':
    main()
