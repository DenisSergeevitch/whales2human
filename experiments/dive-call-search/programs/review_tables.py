"""Tables asked for in the review of whales2human #2847: dolphins by campaign and true date, both halves by setting, rate and source, selection of the tag calls. Nothing is scored anew."""
import sys
import collections;from soundtest import *
O=Path(sys.argv[2]) if len(sys.argv)>2 else H
Z=[z for f in glob.glob('sea/*.pkl') for z in pickle.load(open(f,'rb'))];Z=list({z['path']:z for z in Z}.values());bn=os.path.basename
D=pd.read_pickle('sea_hits.pkl');D=D[D.best>=.55]
# known fault: S9 from 2 April 2020 holds S7 sound of 2018
bad=lambda b:bool(re.search(r'_s0?9_?',b)) and re.search(r'(20\d{6})',b)[1]>='20200402'
g=[z for z in Z if z['kind']=='gulf'];k=[z for z in g if bad(bn(z['path']))];q=D[D.kind=='gulf'];m=q.path.map(lambda p:bad(bn(p)));print('S9 block: files',len(k),'hours',round(sum(z.get('s',0) for z in k)/3600,1),'wins',int(q[m].won.sum()),'decoys',int((~q[m].won).sum()),'| rest',int(q[~m].won.sum()),int((~q[~m].won).sum()))
def camp(b):
    x=re.match(r'(.*?)[-_](\d{6})[-_]\d{6}',b)
    if x:return x[1],f'20{x[2][:2]}-{x[2][2:4]}-{x[2][4:]}'
    x=re.search(r'(\d\d)apr2007',b);return 'Tt-B, April 2007',f'2007-04-{x[1]}'
A=collections.defaultdict(lambda:[0,0.,0,0])
for z in Z:
    if z['kind']=='dolphins':a=A[(*camp(bn(z['path'])),z['path'].split('/')[-2])];a[0]+=1;a[1]+=z['s']/3600
for r in D[D.kind=='dolphins'].itertuples():A[(*camp(bn(r.path)),r.path.split('/')[-2])][2 if r.won else 3]+=1
pd.DataFrame([(*k,a[0],round(a[1],5),a[2],a[3]) for k,a in sorted(A.items())],columns='campaign,date,species_folder,files,hours,diving_call_wins,decoy_wins'.split(',')).to_csv(O/'dolphins.csv',index=False)
d=pd.read_csv(O/'days.csv',dtype=str);d[d.place!='dolphins'].to_csv(O/'days.csv',index=False)
S={'chosen: 0.48 s, 200 bits, scaled, rhythm and sound':(.48,'click',200,True,'both'),'full scan: 0.8 s, 200 bits, not scaled, rhythm and sound':(.8,'click',200,False,'both'),'rhythm only: 0.8 s':(.8,'click',200,False,'rhythm')}
T=np.array([t['gaps'] for t in json.load(open('templates.json'))]);src=lambda b:'CETI remote' if 'CETI' in b else 'May 2018 boats' if b.startswith('sw') else 'short clips';L=[]
for h in(0,1):
    by={}
    for f,r,t in marks():
        if half(r)==h:by.setdefault(bn(f),[]).append(t)
    o=[z for p in sorted(glob.glob('sound_[0-9].pkl')) for z in pickle.load(open(p,'rb'))] if h==0 else [(z[0],bn(z[1]),z[3],{k:(v if z[0]=='call' else [x for x,_ in v]) for k,v in z[4].items()}) for z in pickle.load(open('final.pkl','rb'))]
    H0={k:sum(z[2] for z in o if z[0]==k) for k in('reef','dolphins')}
    for nm,k in S.items():
        r,do=[np.sort(np.concatenate([z[3][k] for z in o if z[0]==n and k in z[3]] or [[]]))[::-1] for n in('reef','dolphins')]
        for rate in(1,7,10):
            th=r[int(rate*H0['reef']/100)];c=collections.defaultdict(lambda:[0,0])
            for z in o:
                if z[0]!='call' or k not in z[3]:continue
                for t,v in zip(by[z[1]],z[3][k]):
                    if np.abs(T-np.diff(t)*1000).max(1).min()<.5:continue   # a call the patterns came from
                    c[src(z[1])][0]+=1;c[src(z[1])][1]+=v>th
            for s,(n,y) in sorted(c.items()):L.append((['first (setting chosen here)','second (last test)'][h],nm,rate,s,n,y,round((do>th).sum()/H0['dolphins'],1) if h else ''))
pd.DataFrame(L,columns='half,setting,false_per_100h,source,marked,found,dolphin_matches_per_hour'.split(',')).to_csv(O/'halves.csv',index=False)
