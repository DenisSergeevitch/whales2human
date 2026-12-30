"""Pins the seconds of 11 January 2024 that the 49 checked picks need: where each compressed 1 s piece lies in the archive file, its size and SHA-256. sound_jan11.csv. Offsets come from the download (`index_jan11.csv`)."""
import h5py,csv,hashlib,os
N='2024-01-11--08-00-48--04-35-27.hdf5';g=h5py.File(os.environ.get('ECHO_DATA','data')+'/part3.hdf5','r');W=csv.writer(open('sound_jan11.csv','w',newline=''));W.writerow('file buoy channel second first_byte bytes sha256'.split());n=0
for r,c,s,o,z,m in csv.reader(open('index_jan11.csv')):
    k,raw=g['recorders'][r]['channels'][c].id.read_direct_chunk((int(s)*100000,));assert len(raw)==int(z) and k==int(m);W.writerow([N,r,c,s,o,z,hashlib.sha256(raw).hexdigest()]);n+=len(raw)
print('MB',round(n/1e6))
