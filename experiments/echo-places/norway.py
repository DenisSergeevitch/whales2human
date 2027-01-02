"""Known test sounds in Norway: impulse response from speaker to buoy (matched filter on the white noise), place from four buoys, place from one buoy's echoes."""
import numpy as np,h5py
from scipy.optimize import least_squares
FS=100000;O=__import__('os').environ.get('ECHO_DATA','data')+'/'
CH=['Tetra-A','Tetra-B','Tetra-C','Tetra-Top']
def response(y,s,a=6.0,z=9.0,lag=1.2,lo=2000,hi=22000):
    """|matched filter| envelope: rows of delay after emission start. s speaker, y received; loud noise a..z s."""
    n=int((z-a)*FS);i=int(a*FS);x=s[i:i+n-int(lag*FS)];m=y[i:i+n];N=2**20
    f=np.fft.fftfreq(N,1/FS);X=np.fft.fft(x-x.mean(),N);Y=np.fft.fft(m-m.mean(),N)
    H=np.where((f>lo)&(f<hi),np.sin(np.pi*np.clip((f-lo)/(hi-lo),0,1))**.5,0)
    r=np.fft.ifft(Y*np.conj(X)/(np.abs(X)+1e-9)*2*H);return r[:int(lag*FS)]
def load(site):
    B=np.load(O+f'buoys_{site}.npz');E=np.load(O+'emissions_small.npz');return B,E
def depth_map():
    f=h5py.File(O+'situation.hdf5','r')['bathymetry'];return f
def seabed(x,y,d=[None]):
    if d[0] is None:d[0]=h5py.File(O+'situation.hdf5','r')['bathymetry'][:]
    return -float(d[0][int(round((x+10000)/10)),int(round((y+30000)/10))])
def arrival(h,win=1.0):
    """first strong peak of an envelope averaged over the four phones: sample"""
    k=int(h.argmax());g=np.flatnonzero(h[:k+1]>max(.35*h[k],6*np.median(h)));return int(g[0]) if len(g) else k
def paths(r,z,zr,H,c=1475.):
    """direct, surface echo, seabed echo, in s; flat seabed."""
    return np.array([np.hypot(r,z-zr),np.hypot(r,z+zr),np.hypot(r,2*H-z-zr)])/c
def one_buoy(ds,db,zr,H,c=1475.,zmax=None):
    """distance and depth from the two echo delays (s). Exact: R direct; R*ds, R*db give z and r."""
    # (R+a)^2-R^2=4 z zr ; (R+b)^2-R^2=4(H-z)(H-zr) with a=c ds, b=c db
    a,b=c*ds,c*db
    # z=(2Ra+a^2)/(4zr) ; put in second: linear in R
    k=(H-zr)/zr;R=(4*H*(H-zr)-b*b-k*a*a)/(2*b+2*k*a);z=(2*R*a+a*a)/(4*zr);return np.sqrt(max(R*R-(z-zr)**2,0)),z
def four(t,P,c=1475.,z=None):
    """place from arrival times t (s) at buoys P (n x 3, z down). z known or None."""
    P=np.asarray(P);best=None
    for x0 in P.mean(0)[0]+np.array([-300,0,300]):
        for y0 in P.mean(0)[1]+np.array([-300,0,300]):
            f=lambda q:(np.hypot(np.hypot(P[:,0]-q[0],P[:,1]-q[1]),P[:,2]-(z if z is not None else q[3]))/c+q[2]-t)*c
            q=least_squares(f,[x0,y0,t.min()]+([] if z is not None else [20.]),x_scale=[100,100,.1]+([] if z is not None else [30]),loss='soft_l1',f_scale=3.)
            if best is None or q.cost<best.cost:best=q
    return best.x,best.cost
if __name__=='__main__':
    for r,z,zr,H in((300,4.65,19,280),(1000,300,19,300),(2500,250,15,330)):
        p=paths(r,z,zr,H);print((r,z),[round(v,1) for v in one_buoy(p[1]-p[0],p[2]-p[0],zr,H)],'delays ms',((p[1:]-p[0])*1e3).round(2),'if H 5 m wrong',[round(v) for v in one_buoy(p[1]-p[0],p[2]-p[0],zr,H+5)])
