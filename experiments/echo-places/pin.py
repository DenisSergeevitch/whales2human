"""Pins the sound of 29 December 2023: per buoy, channel and 100 s, where the compressed pieces lie in the archive file, and their SHA-256. Reads only the archive file's index."""
import h5py,sys,csv,hashlib,numpy as np;from remote import Part
N='2023-12-29--17-12-53--01-55-12.hdf5';S0,S1=300,1800
p=Part(N,int(sys.argv[1]),cap=3e8);f=h5py.File(p,'r');g=h5py.File(__import__('os').path.join(__import__('os').environ.get('ECHO_DATA','data'),'dec29.hdf5'),'r');W=csv.writer(open('sound_dec29.csv','w',newline=''));W.writerow('file buoy channel second_from second_to first_byte last_byte bytes_used sha256'.split())
for r in g['recorders']:
    for c in g['recorders'][r]['channels']:
        a=f['recorders'][r]['channels'][c].id;b=g['recorders'][r]['channels'][c].id
        for s in range(S0,S1,100):
            I=[a.get_chunk_info_by_coord((t*100000,)) for t in range(s,s+100)];h=hashlib.sha256();n=0
            for t,i in zip(range(s,s+100),I):
                m,raw=b.read_direct_chunk((t*100000,));assert len(raw)==i.size and m==i.filter_mask;h.update(raw);n+=len(raw)
            W.writerow([N,r,c,s,s+100,min(i.byte_offset for i in I),max(i.byte_offset+i.size for i in I)-1,n,h.hexdigest()])
    print(r,'MB read',round(p.got/1e6,1),flush=True)
