"""One proposed seven-click repetition, conditioned on known waveform windows."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import runpy
import subprocess

import numpy as np


HERE = Path(__file__).parent
FS = 60000
PIN = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
READER = '6d3024d4c1286accfd717e5d11deb7fa92abad295d91fa4a39c1dba7f4b06c26'
A,B = 'sw140a_Coda_15','sw140b_Coda_19'
LABELS = ('AD','BD','AL','BL')
SORTS = np.array(list(permutations(range(7))))
INDEX = np.arange(7)
PAIR = ((0,1),(2,3),(0,2),(1,3),(0,3),(1,2))
EPS = 1e-12


def verify(path,key,size=3000000):
    if not __debug__ or path.is_symlink() or not path.is_file() or path.stat().st_size>size:
        raise ValueError('Check flags or input')
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=key:
        raise ValueError('Check version of '+path.name)
    return raw


def decode(root,decoder,name,pins):
    raw = verify(root/(name+'.flac'),pins[name+'.flac'],40000000)
    assert raw[:4]==b'fLaC' and raw[4]&127==0 and raw[5:8]==b'\x00\x00\x22'
    bits = int.from_bytes(raw[18:26],'big')
    n = bits%2**36
    assert bits>>36==(FS<<8)|15 and 0<n<=45000000
    pcm = subprocess.run([decoder,'-d','-s','-c','--force-raw-format','--endian=little',
                          '--sign=signed','-'],input=raw,stdout=subprocess.PIPE,
                         timeout=90,check=True).stdout
    assert len(pcm)==2*n
    return np.frombuffer(pcm,dtype='<i2')


def unit(z):
    amp = np.abs(z)
    # A bin with no energy carries no phase. Its contribution is zero.
    return np.divide(z,amp,out=np.zeros_like(z),where=amp>0)


def center(x,lo,hi):
    assert 0<=lo<=hi<len(x)
    w = x[lo:hi+1].astype(float)
    a = abs(w-w.mean())
    j = int(a.argmax())
    other = a[abs(np.arange(len(a))-j)>30]
    return lo+j,float(other.max()/a[j]),j in (0,len(a)-1)


def access(root,decoder):
    reader = HERE/'burst_input.py'
    verify(reader,READER)
    lib = runpy.run_path(str(reader))
    text = verify(HERE/'sensor-shape.sha256',PIN).decode()
    pins = {f:key for key,f in map(str.split,text.splitlines())}
    data = {}
    sheets = {}
    for stem in (A,B):
        data[stem] = decode(root,decoder,stem,pins)
        key = stem+'.xls'
        raw = verify(root/key,pins[key])
        sheets[stem] = lib['cells'](lib['workbook'](raw))
    locations = []
    for stem,line in ((A,7),(B,7),(A,8),(B,None)):
        x = data[stem]
        if line:
            row = sheets[stem][line-1]
            marks = np.array([round(row[k]*FS) for k in sorted(row) if k>=4])
            assert len(marks)==row[0]==7 and min(np.diff(marks))>0
            bounds = [(i-120,i+120) for i in marks]
        else:
            bounds = [(i+2400,i+3900) for i in locations[1]]
        peaks,ratios,edge = zip(*(center(x,lo,hi) for lo,hi in bounds))
        pos = np.array(peaks)
        print(stem,line,'sample errors',(pos-marks).tolist() if line else 'unmarked',
              'competitor >0.9 more than .5 ms away',sum(t>.9 for t in ratios),
              'edge',sum(edge))
        locations.append(pos)
    print('late minus early ms',((np.array(locations[2:])-locations[:2])/60).round(5).tolist())
    return [data[A],data[B]]*2,np.stack(locations)


def clips(audio,times,offset,ds=0,ls=0):
    v = times + np.array([ds,ds,ls,ls])[:,None] + offset*60
    assert min(v.flatten())>=0 and all(t.max()+1200<=len(x) for t,x in zip(v,audio))
    return np.stack([x[z[:,None]+np.arange(1200)] for x,z in zip(audio,v)]).astype(float)


def features(v):
    assert v.shape==(4,7,1200)
    cuts = v.reshape(4,7,5,240)*np.hanning(240)
    s = np.fft.rfft(cuts,n=256,axis=-1)[...,9:69]
    power = (abs(s)**2).mean(axis=-2)
    assert np.all(power>0)
    energy = np.log(power.sum(axis=-1))
    shape = np.log(power)
    shape -= shape.mean(axis=-1,keepdims=True)
    shape /= np.linalg.norm(shape,axis=-1,keepdims=True)
    return unit(s),energy,shape


def matrices(feats,kind):
    phase,energy,shape = feats
    data = []
    for i,j in PAIR:
        if kind=='phase':
            # For each bin, permit one arbitrary phase offset shared over five cuts.
            z = phase[i,:,None]*phase[j,None].conj()
            value = abs(z.mean(axis=2)).mean(axis=-1)
        elif kind=='shape':
            value = shape[i]@shape[j].T
        else:
            assert kind=='energy'
            value = -abs(energy[i,:,None]-energy[j,None])
        assert value.shape==(7,7) and np.isfinite(value).all()
        data.append(value)
    return data+[np.mean(data[2:],axis=0)]


def advantage(m):
    return float(np.mean(m.diagonal())-np.mean(m))


def metrics(m,reference=INDEX):
    m = m[:,reference]
    values = m[INDEX,SORTS].mean(axis=-1)
    rank = int(sum(values>=values[0]-EPS))
    assert abs(values.mean()-m.mean())<=EPS and np.array_equal(SORTS[0],INDEX)
    tied = SORTS[values>=values.max()-EPS]
    hits = int(np.min((tied==INDEX).sum(axis=-1)))
    mutual = sum(m[i,i]>max(np.max(m[i,INDEX!=i]),np.max(m[INDEX!=i,i]))+EPS for i in INDEX)
    return rank,round(advantage(m),8),hits,int(mutual)


def details(m):
    print('cyclic margins',[round(float(np.mean(m.diagonal()-m[INDEX,(INDEX+i)%7])),8)
                            for i in range(1,7)])
    print('adjacent losses',[round(float(m[j,j]+m[j+1,j+1]-m[j,j+1]-m[j+1,j]),8)
                             for j in range(6)])
    print('omit',[round(advantage(m[INDEX!=i][:,INDEX!=i]),8) for i in INDEX])


def report(raw,kind='phase',show=False):
    data = matrices(features(raw),kind)
    for name,m in zip([LABELS[i]+'-'+LABELS[j] for i,j in PAIR]+['combined'],data):
        print(name,*metrics(m))
        if show:
            for row in m:
                print(*['%.6f'%x for x in row])
    details(data[-1])
    return data


def inject(raw,noise):
    # L position j receives a copy of D position (j-shift) mod 7.
    for shift in range(7):
        x = raw.copy()
        added = np.roll(raw[:2],shift,axis=1)
        background = noise[2:]
        def rms(z):
            return np.sqrt(np.mean(z**2,axis=-1,keepdims=True))
        assert np.min(rms(added))>0 and np.min(rms(background))>0
        x[2:] = background+added*(rms(background)/rms(added))
        m = matrices(features(x),'phase')[-1]
        print('injected',shift,'planted',metrics(m,(INDEX+shift)%7),'worksheet',metrics(m))


def main():
    parser = ArgumentParser()
    parser.add_argument('data',type=Path)
    parser.add_argument('--decoder',type=Path,required=True)
    opt = parser.parse_args()
    audio,times = access(opt.data,opt.decoder)
    print('rank, diagonal advantage, optimal correct, mutual nearest')
    raw = clips(audio,times,-1)
    assert np.array_equal(raw,clips(audio,times,-1,0,0))
    for offset in (-1,-21,3,24):
        v = clips(audio,times,offset)
        overlap = sum(np.count_nonzero(abs(times[i,:,None]-times[i+2,None])<1200)
                      for i in (0,1))
        print('offset ms',offset,'full-scale',np.count_nonzero((v==-32768)|(v==32767)),
              'overlap pairs same stream',overlap)
        report(v,show=offset==-1)
    for kind in ('energy','shape'):
        print(kind)
        report(raw,kind)
    for d,l in product(range(-1,2),repeat=2):
        m = matrices(features(clips(audio,times,-1,d,l)),'phase')[-1]
        print('shift samples',d,l,metrics(m))
    inject(raw,clips(audio,times,-21))


if __name__=='__main__':
    main()
