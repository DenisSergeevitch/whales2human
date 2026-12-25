"""tables2.py FOLDER : the raw results of the tests after the score as plain tables (crowds.csv.gz, crowd-tracks.csv.gz, empty.csv.gz, empty-tracks.csv.gz)"""
import csv,glob,gzip,io,os,pickle,sys
O=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__))+'/box/'
def out(name,head,rows):
    f=io.TextIOWrapper(gzip.GzipFile(os.path.join(O,name),'wb',mtime=0),newline=''); w=csv.writer(f,lineterminator='\n'); w.writerow(head); w.writerows(rows); f.close(); print(name,len(rows))
C=[];T=[];E=[];F=[]
for r in ('384','705'):
    R=pickle.load(open(H+r+'-all.pkl','rb'))['rec']; J={int(j['crowd']):j for j in csv.DictReader(open(H+f'crowds-{r}.csv'))}
    for o in sorted((o for f in sorted(glob.glob(H+f'crowds-{r}.*.pkl')) for o in pickle.load(open(f,'rb'))),key=lambda o:o['crowd']):
        j=J[o['crowd']]; N=j['members'].split(); C.append((r,o['crowd'],j['arm'],j['fold'],j['group'],o['clicks'],' '.join(N),' '.join(repr(R[n]['whales'][0]['interval']) for n in N)))
        T+=[(r,o['crowd'],repr(t['interval']),round(t['uneven'],5),t['member'],' '.join(f'{s:.4f}' for s in t['shares'])) for t in o['tracks']]
    for m in sorted(pickle.load(open(H+f'empty-{r}.pkl','rb')),key=lambda m:int(m['mix'])):
        E.append((r,m['mix'],m['lone'],m['host'],m['group'],round(m['seconds'],2),m['n'],round(m['noise'],3))); F+=[(r,m['mix'],repr(t['interval']),round(t['uneven'],5),t['clicks'],t['steady'],round(t['snr'],2),round(t['host'],4),t['which']) for t in m['tracks']]
out('crowds.csv.gz','recorder crowd companions fold others clicks members intervals_alone'.split(),C); out('crowd-tracks.csv.gz','recorder crowd interval uneven member share_of_each_member'.split(),T)
out('empty.csv.gz','recorder mix added host group seconds clicks noise'.split(),E); out('empty-tracks.csv.gz','recorder mix interval uneven clicks steady snr share_host which'.split(),F)
