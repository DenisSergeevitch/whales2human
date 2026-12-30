"""Strict count: is the 25 m square of the four-buoy place itself in the 90% area? (post.region also accepts its eight neighbours.)
strict3.py NAME: the same picks, sound and weight as the score; also keeps the echo sums each pick is made of."""
import whale3 as W3,post,numpy as np,sys,pickle
from scipy.special import logsumexp
def strict(L,xy,p=.9):
    P=np.exp(logsumexp(L-logsumexp(L),axis=2));o=np.sort(P.ravel())[::-1];n=int(np.searchsorted(np.cumsum(o),p))+1
    f=lambda v,g:int(np.rint((v-g[0])/25));i,j=f(xy[0],post.GX),f(xy[1],post.GY);ok=0<=i<len(post.GX) and 0<=j<len(post.GY)
    return bool(ok and P[i,j]>=o[n-1])
old=post.region
def both(L,xy,p=.9):
    a=old(L,xy,p);return (a[0],strict(L,xy,p),a[2],a[3])
if __name__=='__main__':
    nm=sys.argv[1];W3.region=both;O=[]
    keep=W3.pickle.dump
    class D:                                   # do not overwrite the score's files
        load=staticmethod(pickle.load);dump=staticmethod(lambda o,f:O.append(o) or f.close())
    W3.pickle=D;ro=open;W3.open=lambda f,m='r':ro('/dev/null',m) if 'w' in m else ro(f,m)
    sys.argv=['x','score',nm,'.3','fwd','back'];W3.main();o=O[0];k=np.array([q[2:] for q in o if q[1]=='fwd'],float);b=np.array([q[2:] for q in o if q[1]=='back'],float);T=np.unique(k[:,0])
    m=lambda q,c:np.mean([q[q[:,0]==t][:,c].mean() for t in T]);print('strict, tracks equal: alone %.2f control %.2f echoes %.2f | picks %d of %d'%(m(k,5),m(b,9),m(k,9),k[:,9].sum(),len(k)),'| per track',[round(k[k[:,0]==t][:,9].mean(),2) for t in T])
    pickle.dump(o,open(post.CD+nm+'_strict.pkl','wb')) if hasattr(post,'CD') else pickle.dump(o,open(W3.CD+nm+'_strict.pkl','wb'))
