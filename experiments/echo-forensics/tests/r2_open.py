import csv,re,numpy as np,json,real2 as r
W='experiments/adeon-coupling-files.csv'
H=[x for x in csv.DictReader(open(W)) if x['split']=='held'];F={x['path'].split('/')[-1] for x in H};D={(re.search(r'AMAR\d+',x['path'])[0],re.search(r'20\d{6}',x['path'].split('/')[-1])[0]) for x in H}
k=[z['n'] not in F and (re.search(r'AMAR\d+',z['n'])[0],z['day']) not in D for z in r.K];print('open tracks',sum(k),'of',len(k))
r.K=[z for z,o in zip(r.K,k) if o];r.A=np.array([z['a'] for z in r.K]);r.B=np.array([z['b'] for z in r.K]);r.days=np.array([z['day'] for z in r.K]);print({d:int((r.days==d).sum()) for d in np.unique(r.days)},{z['n'][:7] for z in r.K})
if __name__=='__main__':
    V,i=r.score('line -> click angle',r.A,17);V,i=r.score('line + click angle -> echo angle',r.B,19,ang=1);print({d:f'{i[r.days==d].sum()}/{(r.days==d).sum()}' for d in np.unique(r.days)})
