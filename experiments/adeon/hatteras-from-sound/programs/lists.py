"""which recordings to read. Uses only the names of the recordings and the number of whales the page's table lists there (columns recording, station_day, whale). usage: lists.py"""
import pandas as pd
W=pd.read_csv('data/list/whale-count.csv'); F=pd.read_csv('data/list/far-first-files.csv').set_index('recording'); H=pd.read_csv('data/list/far-first-sha256.csv'); H['channel']=H.file.str.extract(r'\.(\d)/audio')[0].astype(int)
n=W.groupby(['recording','station_day']).size().rename('whales').reset_index(); n['dep']=n.recording.str[:7]; print(n.groupby([n.station_day.str[:3],'dep']).agg(rec=('recording','size'),two=('whales',lambda x:(x>1).sum()),days=('station_day','nunique')))
h=n[n.station_day.str.startswith('hat')]; two=set(h[h.whales>1].station_day); print('HAT days with a recording of two whales or more',len(two),sorted(two)); sc=set(H.recording); print('recordings with SHA-256 in the table',len(sc),pd.Series(sorted(sc)).str[:7].value_counts().to_dict())
hd=sorted(set(h[h.recording.isin(sc)].station_day)); print('HAT days with a pinned recording',len(hd),hd)
h=h.assign(set_=[('A' if w>1 else 'B') if d in two else 'C' for w,d in zip(h.whales,h.station_day)],pinned=h.recording.isin(sc)); print(h.groupby(['set_','pinned']).size())
R=[]
for r in h.itertuples():
    dep,ts=r.recording.split('.')
    for c in range(1,5): R.append((r.recording,r.station_day,r.set_,r.whales,c,f'adeon/audio/hat/adeon_hat_{dep.lower()}.{c}/audio/{dep}.{c}.{ts}.flac',F.loc[r.recording,f'md5_{c}']))
R=pd.DataFrame(R,columns='recording station_day set whales channel file md5'.split()).merge(H[['file','bytes','sha256']],on='file',how='left'); R.to_csv('data/list/hat-files.csv',index=False); print(len(R),'files',R.recording.nunique(),'recordings; total GB',F.loc[R.recording.unique()].bytes.sum()/1e9,' with sha',R.sha256.notna().sum()); print(F.loc[h[h.set_=="A"].recording].bytes.sum()/1e9,F.loc[h[h.set_=="B"].recording].bytes.sum()/1e9)
print(h[h.set_=='C'].groupby('station_day').agg(n=('recording','size'),w=('whales','sum'),dep=('dep','first')).to_string())
