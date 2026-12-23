"""Verify shifted picks with repeated maxima and rebuild matches by enumeration."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,find_peaks,sosfiltfilt
import soundfile as sf
import xlrd

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_gridphase import checked,manifest


def read(key):
    with (here/f'id-gridphase-{key}.csv').open() as f:
        return list(csv.DictReader(f))


def shifted(f,start,fs):
    pad = fs//50
    f.seek(start-pad)
    samples = f.read(fs+2*pad,always_2d=True)[:,0]
    z = abs(sosfiltfilt(butter(4,(3000,20000),btype='bandpass',fs=fs,output='sos'),samples))
    peaks = find_peaks(z)[0]
    peaks = peaks[(peaks>=pad)&(peaks<pad+fs)]
    values = z[peaks].copy()
    chosen = []
    for _ in range(13):
        j = np.argmax(values)
        if values[j]<=0:
            break
        chosen.append(peaks[j])
        lo,hi = np.searchsorted(peaks,[peaks[j]-fs//100,peaks[j]+fs//100+1])
        values[lo:hi] = 0
    k = np.argmax(-np.diff(np.log(z[chosen])))+1
    return [int(i+start-pad) for i in chosen[:k]]


root = Path(sys.argv[1])
windows = read('windows')
table = read('decisions')
by_file = defaultdict(list)
for r in windows:
    by_file[r['file']].append(r)
flags = {}
expected = set()
for stem,batch in by_file.items():
    audio, = [name for name in manifest if Path(name).stem==stem and name.lower().endswith(('.wav','.flac'))]
    sheet, = [name for name in manifest if Path(name).stem==stem and name.endswith('.xls')]
    book = xlrd.open_workbook(str(checked(root/sheet,manifest[sheet]))).sheet_by_index(0)
    with sf.SoundFile(checked(root/audio,manifest[audio])) as f:
        fs = f.samplerate
        lines = {}
        for i in range(int(fs==60000),book.nrows):
            items = tuple(round(v*fs) for v in book.row_values(i)[4 if fs==60000 else 0:] if isinstance(v,(int,float)))
            lines.setdefault(items,i+1)
        entries = sorted((t,i,j+1) for row,i in lines.items() for j,t in enumerate(row))
        times = np.array([t for t,i,j in entries])
        for mark in entries:
            c = mark[0]-mark[0]%(fs//2)
            bounds = [c-fs//2,c]
            if min(bounds)<fs//50 or max(bounds)+fs+fs//50>len(f):
                continue
            if all(np.sum((times>=t)&(times<t+fs))<=12 for t in bounds):
                expected.add((stem,*mark))
        for r in batch:
            t = int(r['start'])
            candidates = [m for m in entries if t<=m[0]<t+fs]
            picks = list(map(int,r['picks'].split()))
            if t%fs:
                assert picks==shifted(f,t,fs)
            possible = sorted((abs(k-p),k,line,j,p) for k,line,j in candidates for p in picks if abs(k-p)<=fs//500)
            found = {}
            for _,k,line,j,p in possible:
                if p not in found.values():
                    found[k,line,j] = p
            full = int(len(found)==len(candidates)==len(picks))
            assert full==int(r['full'])
            for m in candidates:
                flags[stem,m,int(t%fs!=0)] = str(found.get(m,'')),str(full)
assert len(table)==len(expected)
for r in table:
    mark = tuple(int(r[k]) for k in ('sample','row','position'))
    expected.remove((r['file'],*mark))
    for i,side in enumerate(('before','after')):
        assert flags[r['file'],mark,i]==(r[side],r['full_'+side])
assert not expected
print('Verified all shifted picks, shared entry keys, assignments and full recovery flags.')
