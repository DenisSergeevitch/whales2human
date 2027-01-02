"""inputs.py HOURS FLASHES positions.csv OUTDIR LOG...: the lists behind the vote, so that anybody can check it without the sound and the satellite files.
hour is a number from 1 to 26, the key of all lists. sound.csv: the 26 files of sound with size and MD5 of the archive; satellite.csv: the satellite hours; near.csv: every flash within 60 km inside these hours; clicks.csv.gz: our click times"""
import sys,os,csv,gzip,io,json,base64,urllib.request,urllib.parse,re,numpy as np
import score as Q
O=sys.argv[4]; B='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
def listing(d,n):
    p='boem/audio/boem_ngomexpam/rockhopper/%s/audio/'%d; tok=None
    while 1:
        q=dict(prefix=p,matchGlob=p+'*'+n+'.flac',fields='items(name,size,md5Hash),nextPageToken'); 
        if tok: q['pageToken']=tok
        r=json.load(urllib.request.urlopen(B+urllib.parse.urlencode(q),timeout=60)); i=r.get('items',[])
        if i: assert len(i)==1; return i[0]
        tok=r['nextPageToken']
def table(name,head,rows):
    s=io.StringIO(); w=csv.writer(s,lineterminator='\n'); w.writerow(head); w.writerows(rows); b=s.getvalue().encode()
    if name.endswith('.gz'): b=gzip.compress(b,9,mtime=0)
    open(O+'/'+name,'wb').write(b)
snd=[];near=[];clk=[]; use=set()
for i,h in enumerate(Q.H,1):
    x=listing(h['dep'],h['nm']); f=h['fl']; m=(f[:,1]<60)&(f[:,0]>0)&(f[:,0]<h['n']); n15=len(Q.times(h)); snd.append([i,h['dep'],os.path.basename(x['name']),x['size'],base64.b64decode(x['md5Hash']).hex(),'%.3f'%h['n'],len(h['c']),n15]); near+=[[i,'%.3f'%a,'%.4f'%b] for a,b in f[m,:2]]; clk+=[[i,'%.4f'%c] for c in h['c']]
    use|={Q.D.datetime.fromtimestamp(q,Q.D.timezone.utc).strftime('%Y%m%d_%H') for q in (h['t0'],h['t0']+h['n'])}
table('sound.csv','hour deployment file bytes md5 seconds clicks flashes_within_15_km'.split(),snd); table('near.csv','hour second_in_file km'.split(),near); table('clicks.csv.gz','hour second_in_file'.split(),clk)
log={}
for p in sys.argv[5:]:
    for a in re.finditer(r'(\d{8}):(\d\d) (\d+) files (\d+) bad (\d+) flashes',open(p).read()): log[a[1]+'_'+a[2]]=a.groups()[2:]
rows=[]
for f in sorted(os.listdir(sys.argv[2])):
    u=f[:-4]; g=log.get(u); rows.append([u,*(g or ('','','')),len(np.load(sys.argv[2]+'/'+f)),int(u in use)])
table('satellite.csv','utc_hour files_read files_failed flashes_in_log flashes_within_100_km_of_S6 laid_beside_the_sound'.split(),rows)
print(len(snd),'hours',len(near),'flashes',len(clk),'clicks',len(rows),'satellite hours'); [print(r) for r in snd if not r[-1] or not r[-2]]; print([r for r in rows if r[1]=='' or r[2]!='0' or str(r[3])!=str(r[4])][:10]); print('no satellite file for',sorted(use-{r[0] for r in rows}))
