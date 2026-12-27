"""Small public tables from the big private ones."""
import sys;sys.path.insert(0,'work');sys.argv=sys.argv[:1];import json,glob,numpy as np,pandas as pd
from compare import author
H=pd.read_csv('data/my_hours.csv');C=pd.read_csv('data/my_calls.csv');A=author(2.);k=['date','hour']
o=H.rename(columns={'sha256_of_bytes':'sha256'})[k+['used','zero_share','sha256','backwards12']]
r={}                                                       # finds in the same sound played backwards, looser cutoff
for f in glob.glob('data/finds/*.json'):
    j=json.load(open(f));r[j['file']]=sum(j['seconds']-j['pad']-3600<=q[1]<j['seconds']-j['pad'] for q in j['rev']) if j['zeros']<=.1*j['n'] else 0
o.insert(5,'backwards9',[r[f'{d}_{h:02d}'] for d,h in zip(o.date,o.hour)])
def put(D,n,cols):
    global o;g=D.groupby(k);t=g.size().rename(n+'_calls').to_frame()
    for c,m in cols.items():t[f'{n}_{m}']=g[c].mean().round(4)
    o=o.merge(t.reset_index(),on=k,how='left');o[n+'_calls']=o[n+'_calls'].fillna(0).astype(int)
put(C,'mine9',{'chirp_hz':'start','mid_hz':'middle'});put(C[C.score>=12],'mine12',{'chirp_hz':'start','mid_hz':'middle'});put(A,'author2',{'start_pitch_hz':'pitch'});put(A[A.match_score>=3],'author3',{'start_pitch_hz':'pitch'})
m=pd.read_csv('data/matched_9_2.csv');put(m,'both',{});o.to_csv('work/public/hours.csv',index=False)
F=np.arange(1025)*250/2048;q=(F>=9)&(F<=62);S={}
M={}
for f in sorted(glob.glob('data/finds/*.json')):
    z=json.load(open(f))
    if z['zeros']<=.1*z['n']:S.setdefault(z['file'][:4],[]).append(z['up90']);M.setdefault(z['file'][:4],[]).append(z['med'])
pd.DataFrame({'hz':F[q].round(4),**{y:np.mean(v,0)[q].round(3) for y,v in S.items()}}).to_csv('work/public/spectrum.csv',index=False)
P=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('work/plant_s?.csv'))]);P[['file','kind','level_in','true_1s','true_mid','found','score','chirp_hz','mid_hz']].rename(columns={'file':'hour','true_1s':'true_start','true_mid':'true_middle','chirp_hz':'read_start','mid_hz':'read_middle'}).round(3).to_csv('work/public/planted.csv',index=False)
# one row a call that is on both lists; and yearly means inside four equal classes of level
m[['date','day_s','score','chirp_hz','mid_hz','start_pitch_hz','match_score']].rename(columns={'day_s':'second_of_day','score':'my_score','chirp_hz':'my_start','mid_hz':'my_middle','start_pitch_hz':'author_pitch','match_score':'author_score'}).round(2).to_csv('work/public/matched.csv',index=False)
C['year']=C.date.str[:4];o=[]
for cut in (9,12):
    q=C[C.score>=cut].copy();q['level_class']=pd.qcut(q.level_db,4,labels=False)+1;g=q.groupby(['year','level_class']).agg(calls=('mid_hz','size'),start=('chirp_hz','mean'),middle=('mid_hz','mean')).round(4).reset_index();g.insert(0,'cutoff',cut);o.append(g)
pd.concat(o).to_csv('work/public/levels.csv',index=False)
