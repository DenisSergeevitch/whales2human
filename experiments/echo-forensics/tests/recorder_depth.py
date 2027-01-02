"""recorder_depth.py: echo depth of the S07 clips against the depth of the TAG at the same second, and who the table names as caller.
S19A (call times, Focal, gaps) joined to the clips by their gaps; tag depth between the wearer's calls by cubic steps (depth and vertical speed known at each)"""
import pandas as pd,numpy as np
from scipy.interpolate import CubicHermiteSpline
S=pd.read_csv('../one-detector-high/dl/indexes/ref_tables/dswp-2014-2016-retagged-maor-2025.csv');S.columns=[c.strip() for c in S.columns]
tag=[c for c in S.columns if S[c].astype(str).str.contains('sw061b').any()][0];S=S[S[tag].astype(str).str.contains('sw061b')].reset_index(drop=True)
ic=[c for c in S.columns if c.upper().startswith('ICI')];G=S[ic].apply(pd.to_numeric,errors='coerce').fillna(0).values;G=G*(1 if np.nanmedian(G[G>0])>5 else 1e3)
if __name__=='__main__':print(list(S.columns)[:14],len(S));print(S.iloc[0,:12].to_dict())
d=pd.read_csv('../coda-language/dive-labels/all_calls.csv',low_memory=False);d=d[(d.source=='tag tables')&(d.file=='sw061b')&d.depth_m.notna()].drop_duplicates('start_s').sort_values('start_s');T=d.start_s.values;Z=d.depth_m.values;V=d.down_m_per_s.values
def depth(t):
    j=np.searchsorted(T,t)
    if j==0 or j==len(T):return np.nan,np.nan
    return float(CubicHermiteSpline(T[j-1:j+1],Z[j-1:j+1],V[j-1:j+1])(t)),T[j]-T[j-1]
def match(t):
    g=np.diff(t)*1e3;k=np.array([ (np.abs(G[i][:len(g)]-g).max() if (G[i]>0).sum()==len(g) else 1e9) for i in range(len(G))]);o=np.sort(k);return k.argmin(),o[0],o[1]
if __name__=='__main__':
    A=pd.read_pickle('../cache/count/all_calls_echo_full.pkl');e=A[(A.has_echo|A.own_click|A.edge)&A.file.str.startswith('s07_')].copy();O=[]
    tc=[c for c in S.columns if c.lower() in('tsto','ts','time')][0];fc=[c for c in S.columns if 'focal' in c.lower()][0];wc=[c for c in S.columns if 'whale' in c.lower()][0]
    for r in e.itertuples():
        i,a,b=match(np.array(r.t));t=float(S[tc][i]);z,gap=depth(t);O.append((r.file,r.col[:14],len(r.t),round(a,2),round(b,1),round(t,1),S[fc][i],S[wc][i],r.delay,round(r.m,1),round(z,1),round(gap,1),round(r.m/z,3),'fixed' if r.echo else 'second','edge' if r.edge else 'own' if r.own_click else ''))
    O=pd.DataFrame(O,columns='clip col n miss_ms next_ms t focal whale delay echo_m tag_m gap_s ratio rule drop'.split()).sort_values('t');O.to_csv('recorder_depth.csv',index=False);pd.set_option('display.width',220);print(O.to_string(index=False))
