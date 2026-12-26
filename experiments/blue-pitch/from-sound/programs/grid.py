"""What the author's 0.5 Hz grid does to the yearly mean. Uses the matched calls. usage: grid.py data/matched_12_2.csv"""
import sys;sys.path.insert(0,'work');TAB=sys.argv[1];CUT=float(sys.argv[2]);sys.argv=sys.argv[:1];import numpy as np,pandas as pd
from line_fit import ols,s
from compare import author
A=author(2.);S=A[A.date.str[5:7].isin(['09','10'])];v=S.start_pitch_hz.round(3).value_counts().sort_index();print('values in the author\'s table, Sept and Oct:',v.to_dict());print('at the edges',int(S.start_pitch_hz.isin([39.5,47.5]).sum()))
P=S.groupby('year').start_pitch_hz.value_counts(normalize=True).unstack(0).fillna(0);print((100*P).round(1).to_string())
M=pd.read_csv(TAB);far=(M.start_pitch_hz-M.chirp_hz).abs()>=2
for name,m in(('all shared calls',M),(f'without the {far.sum()} calls whose two pitches lie 2 Hz or more apart',M[~far])):
    print(name+':',len(m),'of',len(M));m=m.copy()
    for k in('chirp_hz','mid_hz'):
        c=(m.start_pitch_hz-m[k]).mean();m['e']=m.start_pitch_hz-m[k]-c;m['ph']=(((m[k]+c)%.5).round(1)%.5).round(1);h=m.groupby('ph').e.agg(['mean','size']);assert h['size'].sum()==len(m)
        print(' ',k,'error of the grid by place between two steps',h['mean'].round(3).to_dict(),'calls',h['size'].to_dict());b=pd.cut(m[k],np.arange(np.floor(m[k].min()),np.ceil(m[k].max())+1));h=m.groupby(b,observed=True).e.agg(['mean','size']);assert h['size'].sum()==len(m);print('   by pitch',h.round(2).T.to_string())
# sampling one: rounding of my own pitch to the same grid, by year
C=pd.read_csv('data/my_calls.csv');C=C[C.score>=CUT];C['year']=C.date.str[:4].astype(int);y=C.groupby('year').chirp_hz.mean();z=((C.chirp_hz*2).round()/2).groupby(C.year).mean();print('my pitch rounded to 0.5 Hz steps: slope',s(ols(z.index,z)),'unrounded',s(ols(y.index,y)),'largest yearly change %.3f'%(z-y).abs().max())
for n,o in(('as plan v1 says, on our own scale',0),('changed afterwards: our start moved to the published scale by +0.52',.52)):
    x=(C.chirp_hz+o>47.25)|(C.chirp_hz+o<39.75);k=C[~x].groupby('year').chirp_hz.mean();print('my calls beyond the ends of the list, start pitch over 47.25 or under 39.75,',n+':',int(x.sum()),'of',len(C),'| by year',x.groupby(C.year).sum().to_dict(),'| share',x.groupby(C.year).mean().round(3).to_dict(),'| all calls pooled without them',s(ols(k.index,k)))
