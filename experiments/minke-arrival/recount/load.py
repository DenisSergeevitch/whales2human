import os, numpy as np, csv, datetime as dt
D=os.environ['BOINGS']
def load():
    r=list(csv.reader(open(D)))[1:]
    t=np.array([np.datetime64(x[1].strip().replace('Z','').replace(' ','T'),'us') for x in r]).astype('int64')/1e6
    la=np.array([float(x[2]) for x in r]); lo=np.array([float(x[3]) for x in r])
    d=np.diff(t); tr=np.r_[0,np.cumsum((d<0)|(d>2400))]
    x=(lo-lo.mean())*111.32*np.cos(np.radians(la.mean())); y=(la-la.mean())*110.95
    return t,x,y,tr
