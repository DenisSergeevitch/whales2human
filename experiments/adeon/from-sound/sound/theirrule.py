"""after the first score, not in the plan: my whales under the author's entry rule (neighbours.py, sperm(): 60 clicks, middle interval over 0.4 s, 40% of the intervals within 12% of the running middle of seven). usage: theirrule.py stem [folder: also writes the column author_rule into its whales.csv]"""
import sys; import numpy as np,final,score
def steady(t):
    t=np.unique(t)
    if len(t)<60: return False
    i=np.diff(t); m=np.array([np.median(i[max(0,k-3):k+4]) for k in range(len(i))]); return np.median(i)>.4 and (np.abs(np.log(i/m))<.12).mean()>.4
D=final.load(sys.argv[1]); S=[[steady(t) for t in d['tracks']] for d in D]; print('whales that keep the rule',sum(map(sum,S)),'of',sum(map(len,S)))
E=[{**d,'apart':d['apart']&np.outer(s,s)} for d,s in zip(D,S)]; print('pairs',sum(int(np.triu(d['apart']).sum()) for d in E)); final.rank(E,'whales by their rule, ',(score.HOW[0],score.HOW[2]),parts=('real','beyond','less')); final.shared(E,'whales by their rule, ')
F=[{**d,'apart':d['apart']&~np.outer(s,s)} for d,s in zip(D,S)]; final.rank(F,'pairs with another whale, ',(score.HOW[0],score.HOW[2]),parts=('real','beyond','less')); final.shared(F,'pairs with another whale, ')
if len(sys.argv)>2:
    import pandas as pd; f=sys.argv[2]+'/whales.csv'; w=pd.read_csv(f,dtype=str,keep_default_na=False); k={(d['name'].split('.')[1],str(i)):int(x) for d,s in zip(D,S) for i,x in enumerate(s)}; w['author_rule']=[k[a,b] for a,b in zip(w.recording,w.whale)]; w.to_csv(f,index=False)
