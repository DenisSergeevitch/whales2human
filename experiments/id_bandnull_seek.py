"""Offline synthetic FLAC check for exact #2686 cut reproduction."""
from pathlib import Path
import csv
import hashlib
import io
import os
import runpy
import subprocess
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf


pinned = {
    'hawaii-codas.csv': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-minutes.csv': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'hawaii-codas-encounters.csv': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'who-clicks/codas.py': 'e7448d79aca00673a32b0e8acca91686761b6657043de4835b8c8e6643def948',
    'id-bandcopy-history-queries.csv': '1c05d7786811fc6beeb3918d6a7410f8b836268efbbbad579adbf92209e8abdc',
}


def source(name):
    raw = (Path(__file__).parent / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != pinned[name]:
        raise ValueError(name)
    return raw


class Reader:
    """Simulate a seekable compressed object through only aligned 64 KiB reads."""
    def __init__(self, path):
        self.pos = 0
        self.fail = False
        self.size = path.stat().st_size
        self.path = path
        self.cache = {}

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0,self.pos,self.size)[whence]+offset
        self.fail |= not 0 <= self.pos <= self.size
        return self.pos

    def read(self, n):
        block = 65536
        end = min(self.pos+n,self.size)
        data = bytearray()
        while self.pos < end:
            a = self.pos//block*block
            b = min(a+block,self.size)
            if a not in self.cache:
                with self.path.open('rb') as f:
                    f.seek(a)
                    self.cache[a] = f.read(b-a)
                if len(self.cache[a])!=b-a:
                    self.fail = True
                    return b''
            stop = min(end,b)
            data.extend(self.cache[a][self.pos-a:stop-a])
            self.pos = stop
        return bytes(data)


fs = 500000
size = 60*fs
ids = {int(r[k]) for r in csv.DictReader(io.StringIO(source(
    'id-bandcopy-history-queries.csv').decode()))
       if r['label']=='outside' for k in ('recent','rival','query')}
assert len(ids)==36
with TemporaryDirectory() as tmp:
    base = Path(tmp)
    (base/'cuts').mkdir()
    for name in ['hawaii-codas.csv','hawaii-codas-minutes.csv','hawaii-codas-encounters.csv']:
        (base/name).write_bytes(source(name))
    (base/'codas.py').write_bytes(source('who-clicks/codas.py'))
    model = runpy.run_path(str(base/'codas.py'))
    rows = [r for r in model['runs'](base,model['TEST']) if r['row'] in ids]
    lengths = {r['file']:int(r['seconds']) for r in csv.DictReader(
        (base/'hawaii-codas-minutes.csv').read_text().splitlines())}
    assert len(rows)==36 and {lengths[r['file']] for r in rows}=={60}
    # Exact start/stop, then one frame beyond each. Last case has silent channel 5.
    rows.append(dict(row=-1,lag=[0.]*6,at=[.004+a/fs for a in
                 (200,size-10200,199,size-10199,fs)]))
    x = np.zeros((size,6),dtype=np.int16)
    rng = np.random.default_rng(3094)
    for r in rows:
        for t in r['at']:
            for ch, lag in enumerate(r['lag']):
                a = round(fs*(t+lag/1000-.004))
                if 200<=a<=size-10200:
                    x[a-200:a+10200,ch] = rng.integers(-9000,9000,10400,dtype=np.int16)
    x[fs-200:fs+10200,5] = 0
    file = base/'mock.flac'
    sf.write(file,x,fs,subtype='PCM_16')
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    os.link(file,base/'whole.flac')
    with patch.object(subprocess,'run',return_value=None) as stub:
        model['fetch']((base,'whole',digest,'unused',rows))
        assert stub.call_count==1
    archive = base/'cuts/whole.npz'
    with np.load(archive) as z:
        full = z['cuts']
        keys = z['who']
    expected = model['measure'](archive)
    reader = Reader(file)
    cuts, labels = [], []
    raw_checks = bad_cuts = 0
    with sf.SoundFile(reader) as f:
        assert len(f)==size and f.samplerate==fs and f.channels==6
        for r in rows:
            for t in r['at']:
                starts = [int(round((t+d/1000-.004)*fs))-200 for d in r['lag']]
                if min(starts)<0 or max(starts)+10400>len(f):
                    continue
                cut = []
                for k, start in enumerate(starts):
                    assert f.seek(start)==start
                    raw = f.read(10400,dtype='int16')
                    assert np.array_equal(raw,x[start:start+10400])
                    raw_checks += 1
                    w = raw[:,k].astype(float)
                    y = resample_poly(w,1,5)[40:-40].astype('f4')
                    bad = resample_poly(w[200:-200],1,5).astype('f4')
                    bad_cuts += int(not np.array_equal(y,bad))
                    cut.append(y)
                if np.any(cut,axis=1).all():
                    labels.append(r['row'])
                    cuts.append(cut)
    assert not reader.fail and bad_cuts
    assert np.array_equal(labels,keys) and labels.count(-1)==2
    assert np.array_equal(cuts,full)
    actual = [model['voice'](i,np.array(cuts)[keys==i]) for i in sorted(ids)
              if labels.count(i)>=3]
    assert expected==actual
    print('libsndfile',sf.__libsndfile_version__,'FLAC bytes',reader.size)
    print('raw windows',raw_checks,'unpadded differences',bad_cuts)
    print('catalogue marks',sum(len(r['at']) for r in rows[:-1]),
          'cuts',len(labels)-2,'voices',len(actual))
    print('below three',[(i,labels.count(i)) for i in sorted(ids) if labels.count(i)<3])
