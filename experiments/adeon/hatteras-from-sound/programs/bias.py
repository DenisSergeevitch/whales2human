"""why do unrelated whales close together score above 0? The same pairs from the true bearings (with 0.8 degrees of slow error) and from the tracks. usage: bias.py dir kinds"""
import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,track
from chain import turn
d=sys.argv[1]; rows=[]; rng=np.random.default_rng(0)
for kind in sys.argv[2].split(','):
    for i,f in enumerate(sorted(glob.glob(f'{d}/{kind}-*.npz'))):
        z=dict(np.load(f)); rec=f'{kind}{i:03d}'; q=pd.DataFrame(z['truth'],columns='whale second bearing n'.split()); q=q[q.n>=12]; q['bearing']+=rng.normal(0,.6,len(q)); q['recording']=rec; q['station_day']=rec; A=chain.pairs(q); S,up,_=chain.array([z]); R,c=chain.whales(z,S,up); m=pd.DataFrame([(rec,rec,*x) for x in R],columns='recording station_day whale second bearing n'.split()); B=chain.pairs(m); A['src'],B['src']='truth','tracks'
        # which made-up whale is each track? the turn of the recording from all windows
        mm=q.merge(m,on='second',suffixes=('','_m')); 
        if len(mm) and len(B):
            rots=np.arange(-180,180.); r0=rots[int(np.argmax([np.clip(1-np.abs(turn(mm.bearing-mm.bearing_m-r))/6,0,1).sum() for r in rots]))]; mm['e']=np.abs(turn(mm.bearing-mm.bearing_m-r0)); g=mm[mm.e<4].groupby(['whale_m','whale']).size().reset_index(name='k').sort_values('k').drop_duplicates('whale_m',keep='last').set_index('whale_m').whale; B['wa'],B['wb']=B.a.map(g),B.b.map(g)
        rows+=[A,B]
P=pd.concat(rows); P['ap']=pd.cut(P.apart.abs(),[12,16,20,25,30,45,90,180])
s=lambda g:pd.Series(dict(score=g.v.sum()/g.v.abs().sum(),pairs=len(g),same_sign=np.mean(g.v>0),se=(lambda q:q.std())(np.array([(lambda h:h.sum()/np.abs(h).sum())(np.random.default_rng(k).choice(g.v.values,len(g))) for k in range(200)]))))
print(P.groupby(['src','ap'],observed=True).apply(s,include_groups=False).round(2).to_string()); B=P[P.src=='tracks']; b=B.apart.abs()<20; print('tracks, 12 to 20: two tracks of one made-up whale',(B[b].wa==B[b].wb).sum(),'; one without a made-up whale',(B[b].wa.isna()|B[b].wb.isna()).sum(),'; two whales',((B[b].wa!=B[b].wb)&B[b].wa.notna()&B[b].wb.notna()).sum())
for n,m in (('one whale twice',B.wa==B.wb),('one unknown',B.wa.isna()|B.wb.isna()),('two whales',(B.wa!=B.wb)&B.wa.notna()&B.wb.notna())): x=B[b&m]; print('  ',n,len(x),round(x.v.sum()/max(x.v.abs().sum(),1e-9),2))
x=B[b&(B.wa!=B.wb)&B.wa.notna()&B.wb.notna()]; print('   common time (s) and relative drift: tracks',x.eval('hi-lo').median(),(x.ka-x.kb).abs().median(),' truth',P[(P.src=='truth')&(P.apart.abs()<20)].eval('hi-lo').median(),(P.ka-P.kb).abs()[(P.src=='truth')&(P.apart.abs()<20)].median())
