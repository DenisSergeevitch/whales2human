"""The deepest whales, after a question by @solucas1 on #3034. Written after the score, exploratory. No sound needed: python3 deep.py > outputs/deep.txt
misfit = height of the echo less the height its delay asks for, in degrees (`echo_misfit` in tables/*/whales.csv); 868 m is the floor at the lander."""
import os,numpy as np,pandas as pd; os.chdir(os.path.dirname(os.path.abspath(__file__))); import score,final
def whales(D): return pd.DataFrame([(n,i,d['name'].split('.')[1],float(np.nanmedian(v[:,4])),float(np.nanmedian(v[:,3])),q['misfit']) for n,d in enumerate(D) for i,(v,q) in enumerate(zip(d['W'],d['info']))],columns='rec whale recording depth range misfit'.split())
D=final.load('tables/base'); K=whales(D); deep=K[K.depth>800].sort_values('depth',ascending=False); low=K[K.depth>868]
print(len(K),'whales; misfit: middle half %.1f to %.1f, 95%% below %.1f'%tuple(K.misfit.quantile([.25,.75,.95]))); print(deep.drop(columns='rec').round(1).to_string(index=False))
print('middle misfit by depth:',' | '.join(f'{a} to {b} m {K.misfit[(K.depth>a)&(K.depth<=b)].median():+.1f} ({((K.depth>a)&(K.depth<=b)).sum()} whales)' for a,b in ((0,200),(200,400),(400,600),(600,800),(800,868),(868,2000))))
M=whales(final.load('tables/mis3')); print('tables/mis3, echo height within 3 degrees:',len(M),'whales,',(M.depth>800).sum(),'beyond 800 m,',(M.depth>868).sum(),'beyond 868 m')
def without(q,label):
    """pairs with these whales are not scored; strangers and usual depths still come from all whales"""
    S=set(zip(q.rec,q.whale)); X=[]
    for n,d in enumerate(D): a=np.array(d['apart'],bool).copy(); s=[i for r,i in S if r==n]; a[s,:]=False; a[:,s]=False; X.append({**d,'apart':a})
    final.shared(X,label+', ')
without(K[:0],'all'); without(low,f'without the {len(low)} deeper than 868 m'); without(deep,f'without the {len(deep)} deeper than 800 m')
