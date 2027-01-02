"""the numbers of the text, a million draws of weeks, two seeds. usage: final.py mine.csv lists.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import split as Z
from split import *
Z.q=lambda x:'%+.4f to %+.4f'%tuple(np.nanpercentile(x,[2.5,97.5]))
M=pd.read_csv(sys.argv[1]); M['day']=M.deployment+M.recording.str.extract(r'\.(\d{8})')[0]; L=pd.read_csv(sys.argv[2])
P=pairs(M[M.recording.isin(set(L.recording))]).merge(L,on=['recording','a','b']); X,Y=P[P.matched],P[~P.matched]; S=lambda k:k[k.low>=2]; s=int(sys.argv[3]); B=1000000
lm=groups(X,'matched 217',{},B=B,seed=s); groups(Y,'others 314',{'matched':lm},B=B,seed=s)
whole(X,Y,'wsign','mon',B,s,"all pairs, author's weight"); whole(X,Y,'wscore','mon',B,s,'all pairs, posted weight'); whole(S(X),S(Y),'wsign','mon',B,s,'both 2 or more')
for w in (2789,2793): f=lambda k:k[k.mon!=w]; whole(f(X),f(Y),'wscore','mon',B,s,f'posted weight without week {w}'); whole(f(S(X)),f(S(Y)),'wsign','mon',B,s,f'both 2 or more without week {w}')
