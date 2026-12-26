"""which of our 531 pairs are the 217 matched and the 314 others: the lines of round2.py (parts 5 and 12), run in a copy of its folder. writes lists.csv"""
import re,sys,os
sys.path.insert(0,os.path.join(os.getcwd(),'programs'))
src=open('programs/round2.py').read().split('\n')
from common import *
keep=[l for l in src if l.startswith(('inv={}','for (r,w),m in uni','j=M.assign','a=course.pairs(s.','K=lambda','for q in G[1:]','L=[G[0]'))]
src2='\n'.join(keep); exec(src2)
mine217=L[3]; back={(r,w):m for (r,w),m in uni.items()}
s217=set((r,)+tuple(sorted((back[(r,x)],back[(r,y)]))) for r,x,y in zip(mine217.recording,mine217.a,mine217.b))
P=PM1.copy(); P['matched']=[(r,min(x,y),max(x,y)) in s217 for r,x,y in zip(P.recording,P.a,P.b)]
P['group2']=[((r,x) in inv) and ((r,y) in inv) for r,x,y in zip(P.recording,P.a,P.b)]
print(len(P),P.matched.sum(),(~P.matched).sum(),'others %+.4f'%val(P[~P.matched]),'matched %+.4f'%val(P[P.matched]))
P[['recording','a','b','matched','group2','v']].to_csv(sys.argv[1],index=False)
