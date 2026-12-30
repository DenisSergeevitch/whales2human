"""Loads the open Dominica tables. No score here.
own: calls of the tag wearer (not credited to two tags, tag still on). other: calls of any other whale on the same tag."""
import os,sys,warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__));R=H+'/../../../'
ENC={'sw061b':'0302','sw078':'0319','sw085a':'0326','sw090':'0331','sw091':'0401','sw097a':'0407','sw100':'0410','sw103a':'160412','sw106':'140416','sw114':'140424','sw115b':'160424','sw119':'140429','sw133a':'160512','sw134a':'160513'}
def enc(t):
    t='sw'+t[-4:];return ENC.get(t) or ENC.get(t[:-1])
def tables():
    import importlib.util as u;s=u.spec_from_file_location('ts',R+'coda-language/type-states/data.py');m=u.module_from_spec(s);s.loader.exec_module(m)
    d,b=m.load();g=d[[f'ICI{i}' for i in range(1,41)]].fillna(0).to_numpy(float);d['dur']=g.sum(1);d['g1']=g[:,0];d['five']=g[:,:4].sum(1);d['fast']=(d.nClicks>=5)&(d.five<.5);d['down']=d.vertical_ms>.2
    r=pd.read_csv(R+'one-detector-high/dl/indexes/ref_tables/dswp-2014-2016-retagged-maor-2025.csv',encoding='utf-8-sig',low_memory=False)
    f=r[r.Focal==1];o=r[r.Focal==0].copy();G=[f'ICI{i}' for i in range(1,41)];o['dur']=o[G].fillna(0).sum(axis=1);keep=[]
    F={t:x for t,x in f.groupby('Tag')}
    for i,x in o.iterrows():                    # one call listed twice: same clicks, every gap within 10 ms, within 2 s of a wearer call; or a start within 1 ms
        w=F.get(x.Tag);k=True
        if w is not None:
            a=(w.TsTo-x.TsTo).abs();q=w[(a<2)&(w.nClicks==x.nClicks)];k=not((a<.001).any() or (len(q) and (np.abs(q[G].fillna(0).to_numpy(float)-x[G].fillna(0).to_numpy(float)).max(1)<.01).any()))
        keep.append(k)
    n=len(o);o=o[keep].drop_duplicates(['Tag','TsTo']);o['tag']=o.Tag.map({t[-6:] if 0 else 'sw'+t[-4:]:t for t in d.tag.unique()})
    d['enc']=[enc(t) for t in d.tag];o['typ']=o.guy_coda_type
    al=r[r.Focal.notna()].copy();al['tag']=al.Tag.map({'sw'+t[-4:]:t for t in d.tag.unique()});al=al.sort_values(['tag','TsTo'])
    return d,o[['tag','TsTo','dur','typ','Whale']].dropna(subset=['tag']).sort_values(['tag','TsTo']).reset_index(drop=True),al[['tag','TsTo','Focal']],b,n
