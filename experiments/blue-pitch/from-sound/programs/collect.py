"""Readers' answers from the workflow journal to data/readers.json and the public tables. usage: collect.py JOURNAL"""
import json,sys,pandas as pd,re
J=[json.loads(l) for l in open(sys.argv[1])];lab={q['agentId']:q['label'] for q in J if q['type']=='started'}
R=[]
for q in J:
    if q['type']=='result':
        r,p=map(int,re.findall(r'\d+',lab[q['agentId']]));R.append({'reader':r,'part':p,'answers':(q.get('result') or q.get('value'))['answers']})
json.dump(R,open('data/readers.json','w'));L=pd.DataFrame([dict(reader=p['reader'],**a) for p in R for a in p['answers']]);assert not L.duplicated(['reader','id']).any();print(L.groupby('reader').size().to_dict())
W=L.pivot(index='id',columns='reader',values='what');W.columns=[f'reader{c}' for c in W.columns]
def join(K,cols):
    L2=L[L.what=='here'].merge(K[['id','shift']],on='id');L2['hz']=L2.pitch-L2['shift'];g=L2.groupby('id');K=K.merge(W,left_on='id',right_index=True).merge(g.hz.median().round(2).rename('read_hz'),left_on='id',right_index=True,how='left').merge(g.start_s.median().rename('read_start_s'),left_on='id',right_index=True,how='left');return K[cols+list(W.columns)+['read_hz','read_start_s']]
K=pd.read_csv('data/moments.csv');K['year']=K.date.str[:4];K['second_of_day']=K.t.round(1);K['table_hz']=K.own.fillna(K.true_1s).round(2);K['score']=K.score.round(2)
join(K,['id','source','year','date','second_of_day','score','table_hz']).to_csv('work/public/readers.csv',index=False)
C=pd.read_csv('data/calls33.csv');D=pd.read_csv('repo/experiments/blue-pitch/sample_calls.csv');C['source_file']=D.source_file.values[C.row];C['start_s']=D.start_s.values[C.row]
join(C,['id','row','year','source_file','start_s','author_score','author_pitch','my_score','dt','my_start','my_middle','sha256']).sort_values('row').drop(columns=['id']).to_csv('work/public/calls33.csv',index=False)
