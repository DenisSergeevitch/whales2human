"""Hawaii derived tables. Row numbers are zero-based except where noted."""
from itertools import combinations
from fractions import Fraction
import subprocess

import numpy as np
from scipy.signal import butter, sosfiltfilt, correlate
import csv
from hashlib import sha256
from pathlib import Path
import sys

HASH = {
    'hawaii-within-group-ipis.csv':'409be613487d068e3df89e9aa156f5d630ae8c0ab3b3c8f34e5eeec9b285d553',
    'far-groups-codas.csv':'826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60',
    'hawaii-codas.csv':'04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-encounters.csv':'5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'who-clicks/codas-voices.csv':'879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc',
}


def read(name):
    p = Path(sys.argv[1])/name
    if sha256(p.read_bytes()).hexdigest()!=HASH[name]:
        raise ValueError(name)
    with p.open() as f:
        return list(csv.DictReader(f))


RATE = 500000
S = 500  # samples per millisecond
STEM = '1706_20170719_013446_862'
DIGEST = '4ad512795d0edbcf759d50f71643a294a83755f041ffec1e6fd03b9d5138a91e'


def case():
    calls = read('hawaii-codas.csv')
    old = read('far-groups-codas.csv')
    ipi = {int(r['row_idx']):r for r in read('hawaii-within-group-ipis.csv')}
    voice = {int(r['row']):r for r in read('who-clicks/codas-voices.csv')}
    geo, = [r for r in read('hawaii-codas-encounters.csv') if r['encounter']=='2017-07-19']
    assert (geo['pair'],geo['far'],geo['ratio'])==('3 4','2','-37.96')
    for i in (803,804):
        r = calls[i]
        j = i+503
        assert all(r[k]==old[j][k] for k in ('start','end','clicks','delay_ms','gaps_ms'))
        d = float(r['delay_ms'])
        step = d/float(geo['ratio'])
        # In integer tenths of a millisecond from beginning of file.
        times = [round((float(r['start'])-5686)*10000)]
        for g in r['gaps_ms'].split():
            times.append(times[-1]+round(float(g)*10))
        print('row',i,'marks ms',[t/10 for t in times],'delay',d,
              'spacing',voice[i]['spacing_ms'],'upright',voice[i]['upright'],
              'third',voice[i]['third'],'old index',j,'old IPI34',
              ipi[j]['ipi_34_ms'],'reliable',ipi[j]['reliable'])
        yield times, {5:2*step,0:d-2*step,1:d-step}, float(voice[i]['spacing_ms'])


def max_matches(a,b,limit):
    # For paired marks x,y, offsets y-x-rate*x must fit in a common
    # interval of width 4 ms (40 ticks). Intersect slope intervals.
    for n in range(min(len(a),len(b)),0,-1):
        for x in combinations(a,n):
            for y in combinations(b,n):
                lo,hi = -limit,limit
                for i,j in combinations(range(n),2):
                    dx = x[j]-x[i]
                    diff = y[j]-y[i]-dx
                    lo = max(lo,Fraction(diff-40,dx))
                    hi = min(hi,Fraction(diff+40,dx))
                if lo<=hi:
                    return n


def pcm(path):
    if sha256(path.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('wrong NOAA source')
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-t','7',
                                   '-acodec','pcm_s16le','-f','s16le','-'])
    return np.frombuffer(raw,'<i2').reshape(7*RATE,6)


def curve(ref,y,left,right):
    # Each candidate has its own energy normalization.
    h = len(ref)//2
    x = y[left-h:right+h]
    energy = np.r_[0.,np.cumsum(x*x)]
    den = np.sqrt((energy[len(ref):]-energy[:-len(ref)])*(ref @ ref))
    num = np.abs(correlate(x,ref,mode='valid',method='fft'))
    return np.divide(num,den,out=np.zeros_like(num),where=den>0)


def directions(sound,trains,width=2,shift=0,detail=False):
    h = width*S//2
    span = 30*S
    print('width',width,'shift',shift)
    for k,(times,off,_) in enumerate(trains):
        alt = trains[1-k][1]
        hits = wrong = 0
        for t in times:
            center = t*50+round(off[5]*S)+shift*S
            ref = sound[5][center-h:center+h]
            own = other = True
            info = []
            for ch in (0,1):
                scores = curve(ref,sound[ch],center-span,center+span)
                j = scores.argmax()
                lag = (j-span)/S
                err = lag-(off[ch]-off[5])
                own &= scores[j]>=.5 and abs(err)<=.3
                other &= scores[j]>=.5 and abs(lag-(alt[ch]-alt[5]))<=.3
                info.append(f'ch{ch} {lag:.3f} {scores[j]:.4f} {err:+.4f}')
            if detail:
                print('mark',t/10,'lag ms, score, error ms',*info)
            hits += int(own)
            wrong += int(other)
        print(803+k,'joint hits',hits,'of',len(times),'other',wrong)


def pulses(sound,trains):
    h = S
    lags = np.arange(800,3741,5)
    for k,(times,off,spacing) in enumerate(trains):
        stable = True
        for ch in (0,1,5):
            y = sound[ch]
            marks = []
            for t in times:
                p = t*50+round(off[ch]*S)
                marks.append(curve(y[p-h:p+h],y,p+800,p+3740)[::5])
            def peak(rows):
                r = np.median(rows,axis=0)
                return lags[r.argmax()]/S,r.max()
            full,height = peak(marks)
            drop = [float(peak(marks[:i]+marks[i+1:])[0]) for i in range(len(marks))]
            print(803+k,'channel',ch,'peak ms',full,'score',round(float(height),4),
                  'omit each',drop)
            stable &= all(abs(round(v*1000)-round(spacing*1000))<=100 for v in [full,*drop])
        print('stable',stable)


if __name__=='__main__':
    trains = list(case())
    a,b = [t[0] for t in trains]
    print('overlap ms',(min(a[-1],b[-1])-max(a[0],b[0]))/10,
          'nearest ms',min(abs(x-y) for x in a for y in b)/10)
    for rate in (0,5):
        print('drift bound ms/s',rate,'matches',max_matches(a,b,Fraction(rate,1000)))
    raw = pcm(Path(sys.argv[2])/f'{STEM}.flac')
    for band in ((2000,18000),(4000,15000)):
        print('band Hz',band)
        sos = butter(4,band,fs=RATE,btype='bandpass',output='sos')
        sound = {ch:sosfiltfilt(sos,raw[:,ch]) for ch in (0,1,5)}
        primary = band[0]==2000
        directions(sound,trains,detail=primary)
        for shift in (-30,30):
            directions(sound,trains,shift=shift)
        if primary:
            for width in (1,4):
                directions(sound,trains,width)
            pulses(sound,trains)
