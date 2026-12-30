"""11 January 2024 again, only the seconds that the 49 checked picks need (pick_clicks.csv, 1 s around). Resumes; stops under 156 GiB free."""
import h5py,sys,os,shutil,time,csv,hashlib,numpy as np;from remote import Part;from concurrent.futures import ThreadPoolExecutor,as_completed
N='2024-01-11--08-00-48--04-35-27.hdf5';O=os.environ.get('ECHO_DATA','data')+'/part3.hdf5';RR=('Rec-A','Rec-B','Rec-C','Rec-D')
W={r:set() for r in RR};G={}
for c in csv.DictReader(open('pick_clicks.csv')):
    if c['stretch']=='new' and c['heard_by']=='three':
        for r in RR:
            if c[r]:G.setdefault((c['pick'],r),[]).append(float(c[r]))
for (_,r),t in G.items():W[r]|=set(range(int(min(t)-.85),int(max(t)+.85)+1))
print('seconds per buoy',{r:len(v) for r,v in W.items()},'chunks',2*sum(map(len,W.values())),flush=True)
p=Part(N,int(sys.argv[1]),cap=5e9,block=1<<16);f=h5py.File(p,'r');t0=time.time();g=h5py.File(O+'.new','w')
for k in('depth_profiles','excursion'):
    if k not in g:f.copy(k,g)
# Where each piece lies: a direct read goes down the index tree and then asks for the piece itself. That last request is only noted, not made.
# (get_chunk_info_by_coord walks through the whole index from the start.) Kept in index_jan11.csv: buoy channel second first_byte bytes filter_mask
class Spy(Part):
    note=None
    def readinto(s,m):
        if len(m)>150000:s.note=(s.p,len(m));s.p+=len(m);return len(m)
        return super().readinto(m)
IX={}
if os.path.exists('index_jan11.csv'):
    for r,c,s,o,z,m in csv.reader(open('index_jan11.csv')):IX[r,c,int(s)]=(int(o),int(z),int(m))
q=Spy(N,int(sys.argv[1]),cap=1e9,block=1<<14);fi=h5py.File(q,'r');V=csv.writer(open('index_jan11.csv','a',newline='',buffering=1));J=[]
for r in RR:
    if f'recorders/{r}/track' not in g:f.copy(f['recorders'][r]['track'],g.require_group(f'recorders/{r}'),'track')
    for c in('Tetra-A','Tetra-B'):
        d=fi['recorders'][r]['channels'][c];k=f'recorders/{r}/channels/{c}'
        if k not in g:g.create_dataset(k,(10500*100000,),d.dtype,chunks=d.chunks,compression=d.compression,compression_opts=d.compression_opts,shuffle=d.shuffle)
        e=g[k];have=set(e.attrs['seconds'].tolist()) if 'seconds' in e.attrs else set()
        for s in sorted(W[r]):
            if (r,c,s) not in IX:
                q.note=None;m,raw=d.id.read_direct_chunk((s*100000,));assert q.note and q.note[1]==len(raw),(r,c,s,q.note,len(raw));IX[r,c,s]=(*q.note,m);V.writerow([r,c,s,*IX[r,c,s]])
            if s not in have:J.append((r,c,s,IX[r,c,s]))
        print(r,c,'index known, MB',round(q.got/1e6,1),'s',round(time.time()-t0),flush=True)
print('to fetch MB',round(sum(j[3][1] for j in J)/1e6),flush=True);done={}
P=os.environ.get('ECHO_DATA','data')+'/pieces/';os.makedirs(P,exist_ok=True);V=None
def name(j):return f'{P}{j[0]}_{j[1]}_{j[2]}'
left=[j for j in J if not(os.path.exists(name(j)) and os.path.getsize(name(j))==j[3][1])];R=[]
for j in left:                                             # neighbours in the file: up to 8 pieces in one request
    if R and len(R[-1])<8 and R[-1][-1][3][0]+R[-1][-1][3][1]==j[3][0]:R[-1].append(j)
    else:R.append([j])
print('pieces left',len(left),'requests',len(R),flush=True)
def one(q):
    if shutil.disk_usage('/System/Volumes/Data').free/2**30<156:raise SystemExit('STOP disk')
    a=q[0][3][0];b=p.fetch(a,q[-1][3][0]+q[-1][3][1])
    for j in q:open(name(j)+'.part','wb').write(b[j[3][0]-a:j[3][0]-a+j[3][1]]);os.replace(name(j)+'.part',name(j))
with ThreadPoolExecutor(8) as x:
    for i,_ in enumerate(x.map(one,R)):
        if i%50==0:print(i,'of',len(R),'MB',round(p.got/1e6),'s',round(time.time()-t0),flush=True)
for r,c,s,(o,z,m) in J:
    b=open(f'{P}{r}_{c}_{s}','rb').read();assert len(b)==z;g[f'recorders/{r}/channels/{c}'].id.write_direct_chunk((s*100000,),b,m)
g.close();os.replace(O+'.new',O);print('complete',flush=True);os._exit(0)  # closing the remote files can fail at exit and would look like a failed run
