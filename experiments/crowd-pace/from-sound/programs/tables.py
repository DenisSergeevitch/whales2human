"""tables.py FOLDER : the raw results as plain tables (mixes.csv.gz, tracks.csv.gz, whales.csv), so that the score can be repeated without the sound"""
import csv,gzip,io,pickle,sys,os
O=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__))+'/box/'
def out(name,head,rows):
    p=os.path.join(O,name); f=io.TextIOWrapper(gzip.GzipFile(p,'wb',mtime=0),newline='') if name.endswith('.gz') else open(p,'w',newline=''); w=csv.writer(f,lineterminator='\n'); w.writerow(head); w.writerows(rows); f.close(); print(name,len(rows))
M=[];T=[];W=[];C=[]
for r in ('384','705'):
    u=pickle.load(open(H+r+'-all.pkl','rb')); C.append((r,{k:(v.tolist() if hasattr(v,'tolist') else v) for k,v in u['cal'].items()}))
    for n,v in sorted(u['rec'].items()):
        W+=[(n,k,repr(w['interval']),round(w['uneven'],5),round(v['noise'],3),v['seconds'],w['row'][6],round(float(w['row'][11]),2),w['row'][8]) for k,w in enumerate(v['whales'])] or [(n,'','','',round(v['noise'],3),v['seconds'],'','','')]
    for m in sorted(pickle.load(open(H+f'mixes2-{r}.pkl','rb')),key=lambda m:int(m['mix'])):
        M.append((r,m['mix'],m['lone'],m['host'],m['group'],round(m['seconds'],2),m['n'],round(m['noise'],3)))
        T+=[(r,m['mix'],repr(t['interval']),round(t['uneven'],5),t['clicks'],t['steady'],round(t['snr'],2),round(t['planted'],4),round(t['host'],4),t['which']) for t in m['tracks']]
out('mixes.csv.gz','recorder mix lone host group seconds clicks noise'.split(),M); out('tracks.csv.gz','recorder mix interval uneven clicks steady snr share_planted share_host which'.split(),T); out('whales.csv','recording whale interval uneven noise seconds bearing snr steady'.split(),W)
open(os.path.join(O,'calibration.txt'),'w').write('\n'.join(f'AMAR{r} {c}' for r,c in C)+'\n')
