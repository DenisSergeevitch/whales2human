"""One constant-length offset curve for each magnetic variant, if found."""
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.interpolate import CubicSpline

HERE = Path(__file__).resolve().parent
magnetic = runpy.run_path(str(HERE/'magnetic.py'))


def directions():
    yield np.array([1.,0.,0.])
    for i in range(4096):
        z = (i+.5)/4096
        lon = i*np.pi*(3-np.sqrt(5))
        h = np.sqrt(1-z*z)
        yield np.array([h*np.cos(lon),h*np.sin(lon),z])


def find(v,gaps):
    t = np.r_[0,np.cumsum(gaps)]
    for index,u in enumerate(directions()):
        dot = v@u
        if max(abs(dot))>=1-1e-8:
            continue
        f = CubicSpline(t,np.arcsin(dot),bc_type='natural')
        assert max(abs(np.sin(f(t))-dot))<1e-10
        b,c,d,_ = f.c
        # The velocity quadratic has a stationary point at -c/(3b).
        k = np.clip(np.divide(-c,3*b,out=np.zeros_like(c),where=b!=0),0,np.diff(t))
        speed = np.maximum.reduce([abs(f(t[:-1],1)),abs(f(t[1:],1)),abs((3*b*k+2*c)*k+d)])
        accel = np.maximum(abs(f(t[:-1],2)),abs(f(t[1:],2)))
        s = 5*max(speed)
        a = 5*max(np.hypot(accel,speed**2))
        if s<10-1e-5 and a<4-1e-5:
            return index,*(round(x,8) for x in (*u,s,a))
    return ('inconclusive',)


if __name__ == '__main__':
    print('frame sampling index x y z bound_m_s bound_m_s2')
    for name,mode,v,gaps,_ in magnetic['variants'](Path(sys.argv[1])):
        print(name,mode,*find(v,gaps))
