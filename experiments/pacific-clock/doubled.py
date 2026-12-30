"""Which table is right on the days with doubled gaps, S02 or S20? Asked and first answered by @sergey-nechaev in the review of #4403; this is our own count.
uv run --no-project --with pandas --with openpyxl python -I doubled.py ETP.xlsx times.csv"""
import sys,numpy as np,pandas as pd
x=pd.read_excel(sys.argv[1]);x.columns=[str(c).strip() for c in x.columns]
t=pd.read_csv(sys.argv[2]);print(t.gaps.value_counts(dropna=False).to_dict())
IC=[c for c in x.columns if c.upper().startswith('ICI')]
x['t']=x.FullDateTime.map(lambda v:pd.to_datetime(v,format="%m/%d/%Y %H:%M:%S") if isinstance(v,str) else pd.Timestamp(v));x['d']=x.t.dt.strftime('%Y-%m-%d')
G=x[IC].apply(pd.to_numeric,errors='coerce').fillna(0);x['len']=G.sum(axis=1);x['n']=(G>0).sum(axis=1)+1
dd=set(t[t.gaps=='doubled'].time.str[:10]);same=set(t[t.gaps=='same'].time.str[:10]);print('days doubled',len(dd),'days with both',len(dd&same))
num=next(c for c in x.columns if 'coda' in c.lower() and 'num' in c.lower()) if any('coda' in c.lower() and 'num' in c.lower() for c in x.columns) else None
k=set(zip(t[t.gaps=='doubled'].coda_number.astype(str).str.replace('.0','',regex=False),t[t.gaps=='doubled'].time))
key=list(zip(x[num].astype(str).str.replace('.0','',regex=False),x.t.dt.strftime('%Y-%m-%d %H:%M:%S')));x['dbl']=[a in k for a in key];print('doubled rows found',x.dbl.sum())
unit=1 if x.len.median()<20 else 1000
o=x[~x.d.isin(dd)];b=x[x.dbl]
for n in range(3,9):
    A=b[b.n==n].len;B=o[o.n==n].len
    m=A.median();print(n,'clicks: doubled',len(A),'median',round(m/unit,2),'other',len(B),round(B.median()/unit,2),'ratio',round(m/B.median(),2),'| share of other calls as long: as in S20',round((B>=m).mean(),3),'halved',round((B>=m/2).mean(),3))
c=["ClanName"]
if c:
    R=[]
    for (cl,n),g in x[x.n.between(3,8)].groupby([c[0],'n']):
        f=lambda q:(lambda s:s[s['size']>=5]['median'])(q.groupby('d').len.agg(['size','median']))
        A=f(g[g.dbl]);B=f(g[~g.d.isin(dd)])
        if len(A)>=3 and len(B)>=3:R.append(A.median()/B.median());print(cl,n,len(A),len(B),round(A.median()/unit,2),round(B.median()/unit,2),round(R[-1],2))
    print('middle',round(np.median(R),2),len(R))
