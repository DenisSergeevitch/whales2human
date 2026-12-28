import pandas as pd
D=pd.read_csv('data/list/hat-files.csv'); w=D.drop_duplicates('recording'); a=w[w.set=='A']; pin=set(D[D.sha256.notna()].station_day)
print(a[~a.station_day.isin(pin)].groupby('station_day').agg(n=('recording','size'),whales=('whales','sum'),dep=('recording',lambda x:x.iloc[0][:7])).join(w[w.set=='B'].groupby('station_day').size().rename('single')).to_string())
dev=['hat20180707']; D['o']=[0 if d in dev else 1 if d in pin and s=='A' else 2 if s=='A' else 3 if s=='B' else 4 for d,s in zip(D.station_day,D.set)]; D=D.sort_values(['o','recording','channel'],kind='stable'); D.drop(columns='o').to_csv('data/list/hat-order.csv',index=False); print(D.drop_duplicates('recording').o.value_counts().sort_index())
