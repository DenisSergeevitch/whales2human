"""water.py LAT LON [MONTH 0=year] > profile: depth m, speed of sound m/s. World Ocean Atlas 2023 (NOAA), one cell, Mackenzie 1981"""
import urllib.request,re,sys,numpy as np
U='https://www.ncei.noaa.gov/thredds-ocean/dodsC/woa23/DATA/{v}/netcdf/decav91C0/1.00/woa23_decav91C0_{a}{m:02d}_01.nc.ascii?{a}_an[0:1:0][0:1:{n}][{i}:1:{i}][{j}:1:{j}]'
ZS=np.r_[0:101:5,125:501:25,550:2001:50,2100:5501:100].astype(float)
def get(v,a,m,i,j):
    n=101 if m==0 else 56;s=urllib.request.urlopen(U.format(v=v,a=a,m=m,n=n,i=i,j=j).replace('[','%5B').replace(']','%5D'),timeout=60).read().decode();s=s[s.index('---'):];x=np.array([float(q) for q in re.findall(r'^\[0\]\[\d+\]\[0\], (\S+)$',s,re.M)]);x[x>1e10]=np.nan;return x
def profile(la,lo,month=0):
    i0,j0=int(np.floor(la+90)),int(np.floor(lo+180))
    for d in((0,0),(0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)):
        i,j=i0+d[0],(j0+d[1])%360;T,S=get('temperature','t',0,i,j),get('salinity','s',0,i,j)
        if np.isfinite(T[:57]).all():break
    if month:
        t,s=get('temperature','t',month,i,j),get('salinity','s',month,i,j);n=len(t);k=np.isfinite(t);T[:n][k]=t[k];S[:n][np.isfinite(s)]=s[np.isfinite(s)]
    z=ZS[:len(T)];k=np.isfinite(T+S);z,T,S=z[k],T[k],S[k]
    c=1448.96+4.591*T-5.304e-2*T**2+2.374e-4*T**3+1.34*(S-35)+1.63e-2*z+1.675e-7*z**2-1.025e-2*T*(S-35)-7.139e-13*T*z**3
    return z,c
if __name__=='__main__':
    z,c=profile(float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 0);print('\n'.join(f'{a:.0f} {b:.1f}' for a,b in zip(z,c)))
