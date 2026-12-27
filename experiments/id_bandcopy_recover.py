"""Recover #2686 missing readings using checked HTTP ranges."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import runpy
import hashlib
from tempfile import TemporaryDirectory

fs = 500000
block = 192*1024


pinned = {
    'hawaii-codas.csv': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-minutes.csv': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'hawaii-codas-encounters.csv': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'who-clicks/codas.py': 'e7448d79aca00673a32b0e8acca91686761b6657043de4835b8c8e6643def948',
    'who-clicks/codas-voices.csv': '879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc',
    'far-groups.sha256': '4d2fdaa877f3c9b1e15ab521b4498bdd43126f07e321ad2d3451a8159ceb9bd7',
    'beat-clicks.md5': 'dc3f61c22729caebf280d5829c0ba186f3821a83dcff2c9241c792a294ce489c',
    'hawaii-codas.md5': '8d35bd7fc231087d44e7a054ca3c4f17e8a9d6168844dfa42e1a6bc22d25fbb8',
    'id-bandcopy-history-queries.csv': '1c05d7786811fc6beeb3918d6a7410f8b836268efbbbad579adbf92209e8abdc',
    'id-bandcopy-window-spans.csv': 'da7353e5f1d73fba1daa1de7ab711db881cf71948b1a3d124e36287be7924988',
}


def source(name):
    raw = (Path(__file__).parent / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pinned[name]:
        raise ValueError(name)
    return raw


def read(name):
    return list(csv.DictReader(source(name).decode().splitlines()))


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-recover-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


outside = [r for r in read('id-bandcopy-history-queries.csv') if r['label']=='outside']
assert len(outside)==12
used = Counter(int(r[k]) for r in outside for k in ('query','recent','rival'))
minutes = {r['file']:int(r['seconds'])*fs for r in read('hawaii-codas-minutes.csv')}
archive = {int(r['row']):int(r['clicks']) for r in read('who-clicks/codas-voices.csv')}
names = {}
for path in ('far-groups.sha256','beat-clicks.md5','hawaii-codas.md5'):
    for line in source(path).decode().splitlines():
        digest,name,*_ = line.split()
        names[Path(name).stem] = digest
with TemporaryDirectory() as work:
    base = Path(work)
    for name in ('hawaii-codas.csv','hawaii-codas-minutes.csv','hawaii-codas-encounters.csv','who-clicks/codas.py'):
        (base/Path(name).name).write_bytes(source(name))
    model = runpy.run_path(str(base/'codas.py'))
    runs = model['runs'](base,model['TEST'])
    requested = {r['row'] for r in model['needed'](runs)}
index = {r['row']:r for r in runs}
files = {index[i]['file'] for i in used}
keep = set(used)
for file in files:
    known = sorted(i for i in archive.keys() & index.keys() if index[i]['file']==file)
    if known and not keep.intersection(known):
        keep.add(known[0])


import numpy as np
from scipy.signal import resample_poly
import soundfile as sf
from http.client import HTTPSConnection, HTTPException
from threading import Lock
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

lock = Lock()
spent = 0


class Reader:
    def __init__(self,file):
        self.pos = self.cost = self.calls = 0
        self.error = self.size = None
        self.conn = HTTPSConnection('storage.googleapis.com',timeout=30)
        self.file = file
        self.cache = {0:self.fetch(0,block)}

    def fetch(self,start,stop):
        global spent
        for i in range(3):
            with lock:
                if spent+stop-start>160000000:
                    raise RuntimeError('byte ceiling')
                spent += stop-start
                self.cost += stop-start
                self.calls += 1
            try:
                url = '/noaa-pifsc-bioacoustic/'+self.file[:4]+'_FLAC/'+self.file+'.flac'
                self.conn.request('GET',url,headers={'Range':f'bytes={start}-{stop-1}',
                                                     'If-Match':'"'+names[self.file]+'"'})
                with self.conn.getresponse() as r:
                    assert r.status==206 and r.getheader('ETag').strip('"')==names[self.file]
                    assert int(r.getheader('Content-Length'))==stop-start
                    cr = r.getheader('Content-Range')
                    size = int(cr.split('/')[-1])
                    assert cr==f'bytes {start}-{stop-1}/{size}' and stop-start<size
                    gen = r.getheader('x-goog-generation')
                    assert gen.isdigit()
                    if self.size is None:
                        self.size,self.gen = size,gen
                    assert (size,gen)==(self.size,self.gen)
                    body = r.read()
                    assert len(body)==stop-start
                    return body
            except (OSError,HTTPException):
                self.conn.close()
                if i==2:
                    raise

    def seek(self,offset,whence=0):
        self.pos = (0,self.pos,self.size)[whence]+offset
        if not 0<=self.pos<=self.size:
            self.error = ValueError('seek outside object')
            return -1
        return self.pos

    def tell(self):
        return self.pos

    def read(self,n):
        if self.error:
            return b''
        try:
            end = min(self.pos+n,self.size)
            out = bytearray()
            while self.pos<end:
                start = self.pos//block*block
                stop = min(start+block,self.size)
                if start not in self.cache:
                    self.cache[start] = self.fetch(start,stop)
                last = min(stop,end)
                out.extend(self.cache[start][self.pos-start:last-start])
                self.pos = last
            return bytes(out)
        except Exception as exc:
            self.error = exc
            return b''


class Windows:
    def __init__(self,handle,spans):
        self.size = len(handle)
        self.parts = []
        self.hash = sha256()
        for a,b in spans:
            assert handle.seek(a)==a and handle.tell()==a
            pcm = handle.read(b-a,dtype='int16')
            assert pcm.shape==(b-a,6) and handle.tell()==b
            self.hash.update(pcm.astype('<i2').tobytes())
            self.parts.append((a,b,pcm))

    def __len__(self):
        return self.size

    def __getitem__(self,key):
        s,k = key
        for a,b,x in self.parts:
            if a<=s.start<s.stop<=b:
                return x[s.start-a:s.stop-a,k]
        raise IndexError('missing slice')


code = source('who-clicks/codas.py').decode()
loop = code[code.index('    cuts, who = [], []'):code.index('    np.savez_compressed(out, cuts=')]
exec('def cut(some,x,fs):\n'+loop+'    return np.array(cuts,np.float32),np.array(who,int)\n')
truth = {int(r['row']):r for r in read('who-clicks/codas-voices.csv')}
jobs = defaultdict(list)
for i in sorted(keep):
    jobs[index[i]['file']].append(i)
spans = defaultdict(list)
for r in read('id-bandcopy-window-spans.csv'):
    if r['mode']=='envelope':
        spans[r['file']].append((int(r['start']),int(r['stop'])))
checks = sorted(f for f in jobs if set(jobs[f]).intersection(archive))
assert sorted(i for f in checks for i in jobs[f])==[1354,1355,1356,1365]


def measure(file):
    remote = Reader(file)
    try:
        with sf.SoundFile(remote) as handle:
            assert (handle.format,handle.samplerate,handle.channels,len(handle))==('FLAC',fs,6,minutes[file])
            x = Windows(handle,spans[file])
    finally:
        remote.conn.close()
        if remote.error is not None:
            raise remote.error
    cuts,who = cut([index[i] for i in jobs[file]],x,fs)
    voices = []
    for i in jobs[file]:
        if (who==i).sum()<3:
            assert i not in archive
            continue
        row = list(map(str,model['voice'](i,cuts[who==i])))
        if i in archive:
            assert row==list(truth[i].values()),(i,[j for j,(a,b) in enumerate(zip(row,truth[i].values())) if a!=b])
        voices.append(dict(zip(next(iter(truth.values())).keys(),row,strict=True)))
    info = dict(file=file,generation=remote.gen,md5=names[file],bytes_charged=remote.cost,
                calls=remote.calls,pcm_sha256=x.hash.hexdigest(),runs=len(jobs[file]),
                measured=len(voices),validation=int(file in checks))
    print(file,remote.cost,len(voices),spent,flush=True)
    return info,voices


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    results = []
    try:
        with ThreadPoolExecutor(max_workers=3) as pool:
            results.extend(pool.map(measure,checks))
            print('four validation rows verified',spent,flush=True)
            results.extend(pool.map(measure,sorted(set(jobs)-set(checks))))
    finally:
        print('charged',spent,flush=True)
    assert spent==sum(info['bytes_charged'] for info,_ in results)<=160000000
    write('files',[info for info,_ in results])
    write('features',[{k:r[k] for k in ('row','clicks','spacing_ms','quality','front_ms','rear_ms')}
                      for _,voices in results for r in voices])
