"""which_click.py DIR prefix,... : which later click does score.py count, when does the echo come, and what is the score with the next click alone?
Added after the vote, asked at review. Same clicks, same delays, same curve and same draws over tags as score.py."""
import sys,glob,os,numpy as np
from collections import Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from score import load,dip,S,W,Z
C=1510.
def tag(t,z):
    g=np.diff(t); n=Counter(); out=np.zeros((3,len(S))); first=None
    for q,s in enumerate(S):
        e=t+2*z/C*(1+s); j=np.searchsorted(t,e); i=np.where((j>0)&(j<len(t))&(z>Z))[0]; j=j[i]
        G=t[j]-t[j-1]; own=g[np.minimum(i,len(g)-1)]; m=(G>.35)&(G<2.5)&(own>.35)&(own<2.5); i,j,G,own,ee=i[m],j[m],G[m],own[m],e[i[m]]
        # expected: as in score.py from every gap, and (second way) only from the two gaps that touch the next click, W long on its side of each
        out[0,q]=(np.abs(ee-t[i+1])<W).sum(); out[1,q]=np.minimum(1,2*W/G).sum(); out[2,q]=np.minimum(.5,W/G)[j<=i+2].sum()
        if s==0:
            left=ee-t[j-1]; right=t[j]-ee; hit=np.minimum(left,right)<W; k=np.where(left<right,j-1,j)-i; n.update(k[hit].tolist())
            first=np.c_[own,ee-t[i]]
    return n,out,first
F=[f for f in sorted(glob.glob(sys.argv[1]+'/*.npy')) if os.path.basename(f).startswith(tuple(sys.argv[2].split(',')))]
R=[tag(t,z) for t,z in map(load,F) if (z>Z).sum()>=500]
n=sum((r[0] for r in R),Counter()); T=sum(n.values()); A=np.concatenate([r[2] for r in R]); late=A[:,1]-A[:,0]
print(len(R),'tags.',T,'meetings counted by score.py at the true delay. With the next click %d (%.0f%%), the second %d (%.0f%%), a later one %d (%.0f%%)'%(n[1],100*n[1]/T,n[2],100*n[2]/T,T-n[1]-n[2],100*(T-n[1]-n[2])/T))
print(len(A),'usable clicks. Median gap to the next click %.2f s, median delay of the echo %.2f s. The echo comes more than 15 ms after the next click in %.1f%%, more than 15 ms before it in %.1f%%, within 15 ms in %.1f%%'%(*np.median(A,0),100*(late>W).mean(),100*(late<-W).mean(),100*(abs(late)<=W).mean()))
print('middle 80%% of the clicks: gap %.2f to %.2f s, echo %.2f to %.2f s'%(*np.quantile(A[:,0],[.1,.9]),*np.quantile(A[:,1],[.1,.9])))
Y=np.array([r[1] for r in R])
for name,X in (('expected as in score.py',Y[:,[0,1]]),('expected from the two gaps at the next click',Y[:,[0,2]])):
    rng=np.random.default_rng(150); o=dip(X.sum(0)); B=[dip(X[rng.integers(0,len(X),len(X))].sum(0))[1] for _ in range(1000)]
    print('next click alone, %d meetings, %s: at the true delay %+.2f%% (95%% over tags %+.2f to %+.2f)'%(X[:,0,10].sum(),name,100*o[1],*(100*np.quantile(B,[.025,.975]))))
