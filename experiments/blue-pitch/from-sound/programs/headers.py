"""WAV headers (first 332 bytes, no sound) of three sampled days a year: the first, the one in the middle and the last. SHA-256 of the 332 bytes at the end of each line."""
import hashlib,csv,urllib.request,struct,concurrent.futures as cf
r=[x['date'] for x in csv.DictReader(open('data/sample.csv'))]
pick=[]
for y in sorted({d[:4] for d in r}):
    c=[d for d in r if d[:4]==y];pick+=[c[0],c[len(c)//2],c[-1]]
def f(d):
    y,m,dd=d.split('-');u=f'https://pacific-sound-2khz.s3.us-west-2.amazonaws.com/{y}/{m}/MARS-{y}{m}{dd}T000000Z-2kHz.wav'
    b=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-331'}),timeout=60).read()
    p=12;o=[];h=hashlib.sha256(b).hexdigest()
    while p<len(b)-8:
        k=b[p:p+4];n=struct.unpack('<I',b[p+4:p+8])[0]
        if k==b'fmt ':o.append(('fmt',struct.unpack('<HHIIHH',b[p+8:p+24])))
        elif k==b'data':o.append(('data at',p+8,n,n/3/2000));break
        else:o.append((k.decode(),n,b[p+8:p+8+n][:300].decode('latin1').replace('\0','|')))
        p+=8+n+(n&1)
    return d,o+[h]
with cf.ThreadPoolExecutor(12) as p:
    for d,o in p.map(f,pick):print(d,o)
