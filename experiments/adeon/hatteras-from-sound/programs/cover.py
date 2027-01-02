"""cover of each track: min(last+30, duration) - max(first-30, 0); 573 tracks without the test day"""
import pandas as pd,numpy as np,collections
T=pd.read_csv('ready/evidence/tables/first-tracks.csv.gz'); T=T[T.station_day!='hat20180707']; g=T.groupby(['recording','whale']).second.agg(['min','max','size'])
dur={r:float(np.load(f'data/clk/{r}.npz')['dur']) for r in T.recording.unique()}; d=np.array([dur[r] for r,_ in g.index]); c=np.minimum(g['max']+30,d)-np.maximum(g['min']-30,0)
print('tracks',len(g),'| cover under 180 s:',int((c<180).sum()),'| of them under 179 s:',int((c<178.99).sum())); print(sorted(collections.Counter(np.round(c[c<180],2)).items()))
