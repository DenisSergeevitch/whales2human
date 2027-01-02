"""Propose cubic controls. Solver success is neither necessary nor sufficient."""
import json
from pathlib import Path
import runpy
import sys
import numpy as np
import casadi as ca

M=runpy.run_path(str(Path(__file__).with_name('inputs.py')))
CLOCK=M['CLOCK']


def col2(x):
    return ca.sum1(x*x)


def unit(v):
    return 5*v/ca.repmat(ca.sqrt(col2(v)),3,1)


def propose(root,sign,out,step=250,acc=1.82,seed=None,shift=0,budget=.25):
    p,sel,vectors=M['read'](root,shift)
    vectors[:,2]*=sign
    start,stop=M['bounds'](p,step)
    n=stop-start+1
    h=step/1000
    t=np.array([float(u)/1000 for u,i,k in sel])
    focus={i:j for j,(_,i,k) in enumerate(sel)}
    direct=json.loads((M['parent']/'direct.json').read_text())
    x,za,zb=np.array(direct['controls_um']).T/1e6
    prev=M['bounds'](p,250)[0]
    u=(start+np.arange(n)-1)*h
    x,za,zb=[np.interp(u,(prev+np.arange(len(y))-1)/4,y) for y in (x,za,zb)]
    ang=np.arctan2(vectors[:,1],vectors[:,0])
    yaw=np.full_like(u,np.median(ang))
    xy=np.array([x*np.cos(yaw),x*np.sin(yaw)])
    W=np.array([5*np.cos(yaw),5*np.sin(yaw),np.zeros_like(yaw)])
    init=np.vstack([-xy,za,xy,zb,W])
    if seed:
        init=np.array(json.loads(Path(seed).read_text())['um']).T/1e6
    # Control values for receiver A, receiver B, then raw offset V.
    raw=ca.SX.sym('controls',9,n)
    a,b,v=raw[:3,:],raw[3:6,:],raw[6:,:]
    worst=ca.SX.sym('w')
    gs,lo,hi=[],[],[]

    def constrain(y,l,r):
        gs.append(ca.vec(y))
        lo.extend([l]*y.numel())
        hi.extend([r]*y.numel())

    def evaluate(c,ms):
        rel=float(ms)/step-start
        k=int(rel)
        z=rel-k
        assert 0<=k<n-3
        weights=ca.DM([(1-z)**3,4-6*z*z+3*z**3,1+3*z+3*z*z-3*z**3,z**3])/6
        return c[:,k:k+4]@weights

    loss=worst+.000001*ca.sumsqr(raw-init)
    constrain(worst,.000001,budget**2 if seed else 60)
    for y,(k,depth),(t0,q) in zip((a,b),p.pressure,CLOCK):
        constrain(y[2,:],.015,100)
        for j,z in enumerate(depth,k):
            constrain(evaluate(y,t0+q*100*j)[2]-float(z)/1000,-.992,.992)
        vel=(y[:,1:]-y[:,:-1])/h
        acel=(vel[:,1:]-vel[:,:-1])/h
        constrain(col2(vel),-1,4.95**2)
        constrain(col2(acel),-1,1.97**2)
        loss+=.00001*ca.sumsqr(vel)+.00004*ca.sumsqr(acel)
    constrain(col2(b-a),4.08**2,19.98**2)
    constrain(col2(v),4.87**2,5.13**2)
    loss+=.0001*ca.sumsqr(col2(v)-25)
    # Smoothness of unnormalized V helps keep the normalized source feasible.
    vd=(v[:,1:]-v[:,:-1])/h
    loss+=.00012*ca.sumsqr((vd[:,1:]-vd[:,:-1])/h)
    # Chain rule at knots. The verifier also checks between these times.
    def kin(y):
        return ((y[:,:-2]+4*y[:,1:-1]+y[:,2:])/6,
                (y[:,2:]-y[:,:-2])/(2*h),
                (y[:,2:]-2*y[:,1:-1]+y[:,:-2])/h**2)
    x,xd,xdd=kin(a)
    w,wd,wdd=kin(v)
    scale=ca.repmat(col2(w),3,1)
    alpha=ca.repmat(ca.sum1(w*wd),3,1)/scale
    beta=ca.repmat(ca.sum1(w*wdd+wd*wd),3,1)/scale
    g=5/ca.sqrt(scale)
    s=x+g*w
    sd=xd+g*(wd-alpha*w)
    sdd=xdd+g*(wdd-2*alpha*wd+(3*alpha*alpha-beta)*w)
    constrain(s[2,:],.05,100)
    constrain(col2(sd),-1,4.90**2)
    constrain(col2(sdd),-1,acc**2)
    loss+=.00005*ca.sumsqr(sdd)
    B,Q=CLOCK[1]
    for i,(mark,other) in enumerate(p.marks):
        at=mark[0]
        bt=B+Q*other[0]
        if i in focus:
            te=float(at)-5/1.5
            offset=unit(evaluate(v,te))
            source=evaluate(a,te)+offset
            constrain(col2(offset-ca.DM(vectors[focus[i]]))-worst,-100,0)
            r=5+1.5*float(bt-at)
            constrain(col2(source-evaluate(b,bt)),max(0,r-(1.44 if seed else 1.487))**2,(r+(1.44 if seed else 1.487))**2)
        else:
            change=max(-.499,min(.499,float((at-bt)/(1+Q))))
            ra,rb=float(at)-change,float(bt)+float(Q)*change
            constrain(col2(evaluate(a,ra)-evaluate(b,rb)),(1.5*abs(rb-ra)+(.012 if seed else .0008))**2,1000)
    task={'x':ca.vertcat(ca.vec(raw),worst),'f':loss,'g':ca.vertcat(*gs)}
    options={'ipopt.max_iter':130,'ipopt.print_level':5,'ipopt.tol':2e-7,
             'ipopt.acceptable_tol':1e-5,'print_time':False,'ipopt.sb':'yes',
             'ipopt.hessian_approximation':'limited-memory','ipopt.mu_strategy':'adaptive','ipopt.mu_init':.001,'ipopt.bound_push':1e-6,'ipopt.bound_frac':1e-5}
    print('variables',9*n+1,'constraints',len(lo),flush=True)
    if seed:
        from scipy.sparse import eye
        from scipy.sparse.linalg import spsolve
        point=init.T.ravel()
        X=task['x']
        F=ca.Function('F',[X],[task['g'],ca.jacobian(task['g'],X)])
        for i in range(80):
            value,deriv=F(np.r_[point,budget**2])
            y=value.full().ravel()
            residual=y-np.clip(y,lo,hi)
            nz=np.abs(residual)>1.e-7
            if not nz.any():
                break
            J=deriv.sparse()[nz,:-1].tocsr()
            rhs=residual[nz]
            gram=(J@J.T+1e-6*eye(J.shape[0])).tocsc()
            update=J.T@spsolve(gram,rhs)
            fraction=min(1.,.03/max(1.e-12,np.max(abs(update))))
            point=point-fraction*update
        values=np.r_[point,budget**2]
        print('correction steps',i,'remaining',np.max(np.abs(residual)))
    else:
        solver=ca.nlpsol('axis','ipopt',task,options)
        result=solver(x0=np.r_[init.T.ravel(),25],lbg=lo,ubg=hi)
        values=result['x'].full().ravel()
        gap=result['g'].full().ravel()
        print(solver.stats()['return_status'],np.sqrt(max(0,values[-1])),
              max((gap-np.array(hi)).max(),(np.array(lo)-gap).max()))
    controls=np.rint(values[:-1].reshape(-1,9)*1e6).astype(int)
    Path(out).write_text(json.dumps({'sign':sign,'step':step,'shift':shift,'um':controls.tolist()},
                                    separators=(',',':'))+'\n')


if __name__=='__main__':
    propose(sys.argv[1],int(sys.argv[2]),sys.argv[3],
            *([int(sys.argv[4]),float(sys.argv[5])] if len(sys.argv)>4 else []),
            seed=sys.argv[6] if len(sys.argv)>6 else None,budget=float(sys.argv[7]) if len(sys.argv)>7 else .25)
