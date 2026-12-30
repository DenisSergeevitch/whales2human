"""Copy seconds 300-1800 of four buoys, two channels, of the 29 December 2023 file: compressed pieces as they are. Resumes; stops under 156 GiB free."""
import h5py,sys,shutil,time,numpy as np;from remote import Part;from concurrent.futures import ThreadPoolExecutor
N='2023-12-29--17-12-53--01-55-12.hdf5';S0,S1=300,1800;O=__import__('os').path.join(__import__('os').environ.get('ECHO_DATA','data'),'dec29.hdf5')
import os;os.makedirs(os.path.dirname(O),exist_ok=True);p=Part(N,int(sys.argv[1]),cap=5e9);f=h5py.File(p,'r');t0=time.time();g=h5py.File(O,'a');g.attrs['seconds']=[S0,S1]
if 'depth_profiles' not in g:
    f.copy('depth_profiles',g);f.copy('excursion',g)
for r in f['recorders']:
    q=f['recorders'][r]
    for c in('Tetra-A','Tetra-B'):
        d=q['channels'][c];k=f'recorders/{r}/channels/{c}'
        if k not in g:
            e=g.create_dataset(k,(S1*100000,),d.dtype,chunks=d.chunks,compression=d.compression,compression_opts=d.compression_opts,shuffle=d.shuffle)
            for a,v in d.attrs.items():e.attrs[a]=v
            for a,v in q['channels'].attrs.items():g[f'recorders/{r}/channels'].attrs[a]=v
            if 'track' not in g[f'recorders/{r}']:f.copy(q['track'],g[f'recorders/{r}'],'track')
        e=g[k];have=int(e.attrs.get('done',S0))
        while have<S1:
            if shutil.disk_usage('/System/Volumes/Data').free/2**30<156:print('STOP disk',flush=True);sys.exit(1)
            I=[(s,d.id.get_chunk_info_by_coord((s*100000,))) for s in range(have,min(have+25,S1))]
            with ThreadPoolExecutor(6) as x:B=list(x.map(lambda i:p.fetch(i[1].byte_offset,i[1].byte_offset+i[1].size),I))
            for (s,i),b in zip(I,B):e.id.write_direct_chunk((s*100000,),b,i.filter_mask)
            have=I[-1][0]+1;e.attrs['done']=have;g.flush()
        print(r,c,'MB',round(p.got/1e6),'s',round(time.time()-t0),flush=True)
print('complete',flush=True)
