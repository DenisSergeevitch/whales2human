"""T-803, independent reconstruction from integer PCM and Fourier sums."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile
import xlrd


def checked_files(root, folder):
    # Pin only these 13 pairs. Other studies can extend either manifest.
    clips = {'sw140a': (2, 3, 15, 16), 'sw143a': range(1, 10)}
    for name, suffix, expected in [
        ('inputs.sha256', 'xls', '20e9192f503a153608cb09eec3ba76121dcad974d96c5ac05feadc8c91e9fb3e'),
        ('may-audio.sha256', 'flac', '3e414f2cf2058322430dc6cc76656b37123683143391fa65100ca3bc830bdd23'),
    ]:
        wanted = {f'S04/{tag}_Coda_{i}.{suffix}' for tag in clips for i in clips[tag]}
        rows = []
        for line in (folder/name).read_text(encoding='utf-8').splitlines():
            fields = line.split()
            if len(fields) == 2 and fields[1] in wanted:
                rows.append((fields[1], fields[0]))
        rows.sort()
        canonical = ''.join(f'{h}  {rel}\n' for rel, h in rows)
        if sha256(canonical.encode()).hexdigest() != expected:
            raise ValueError(f'Changed or missing S04 entries in {name}')
        for rel, digest in rows:
            path = root / Path(rel).name
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(path)
            yield path


def read(directory, manifests):
    paths = set(checked_files(directory,manifests))
    assert len(paths)==26
    freqs = [i for i in range(129) if 2000<=i*60000/256<=16000]
    matrix = np.exp((-2j*np.pi/256)*np.outer(freqs,np.arange(240)))
    def sample(t):
        wave.seek(t)
        return wave.read(240,dtype='int32').astype(float)/2**31

    for path in sorted(p for p in paths if p.suffix=='.xls'):
        audio = path.with_suffix('.flac')
        assert audio in paths
        tab = xlrd.open_workbook(str(path)).sheet_by_index(0)
        with soundfile.SoundFile(audio) as wave:
            assert wave.channels==1 and wave.samplerate==60000
            for i in range(1,tab.nrows):
                values = tab.row_values(i)
                marks = [round(60000*q) for q in values[4:] if q!='']
                if len(marks)!=values[0] or values[1] not in (0,1):
                    continue
                if any(t+1200>u for t,u in zip(marks,marks[1:])):
                    continue
                for n in (3,4):
                    times = marks[:n]
                    if len(times)<n or min(times)<1200 or max(times)>len(wave)-1200:
                        continue
                    x = np.array([sample(t) for offset in (0,960) for t in (u-offset for u in times)])
                    if np.any(np.max(np.abs(x),axis=1)==0):
                        continue
                    mag = np.abs(matrix@x.T).T.reshape(2,n,-1)
                    yield path.stem, n, (times[-1]+240,i+1,times[0]-960,int(values[1]),
                                         mag[:,-3:],np.abs(x[:n]).max())


def slope(v, width):
    # Differences of local smooths require only the entering and leaving bins.
    delta = v[...,1:]-v[...,:-1]
    if not width:
        return np.sign(delta)
    h = width//2
    j = np.arange(v.shape[-1]-1)
    step = v[...,np.minimum(j+h+1,v.shape[-1]-1)] - v[...,np.maximum(j-h,0)]
    return np.sign(width*delta-step)


def summarize(records,width=9):
    def acc(left,right):
        return np.where((left==0)|(right==0),.5,left==right).mean()
    results, groups = [],defaultdict(list)
    for file,(_,_,_,role,v,_) in records:
        pulse, off = slope(v,width)
        results.append([acc(pulse[1],pulse[2]),acc(pulse[0],pulse[2]),
                        acc(off[1],off[2]),acc(off[0],off[2])])
        groups[file,role].append(pulse)
    rot = []
    for seq in groups.values():
        if len(seq)>1:
            k = len(seq)//2
            rot.extend(acc(u[1],v[2]) for u,v in zip(seq,seq[k:]+seq[:k]))
    return np.r_[np.mean(results,0),np.mean(rot)]


def verify(root,manifests):
    trials = defaultdict(list)
    for file,n,row in read(root,manifests):
        trials[n,file].append(row)
    for day in ('140','143'):
        for n in (3,4):
            inputs, selected = [],[]
            for (length,file),group in trials.items():
                if length!=n or not file.startswith('sw'+day):
                    continue
                pending = sorted(group,key=lambda r:r[:2])
                inputs.extend((file,r) for r in pending)
                while pending:
                    first = pending.pop(0)
                    selected.append((file,first))
                    pending = [r for r in pending if r[2]>=first[0]]
            print(day,n,'all and disjoint',len(inputs),len(selected))
            scores = summarize(selected)
            print('primary or fourth', scores)
            expected = {
                ('140',3):[.71438388,.61475034,.69056344,.70682547,.53069171],
                ('143',3):[.72416085,.65503490,.72094827,.71197519,.54492079],
                ('140',4):[.75164783,.68832392,.70574388,.69044256,.55014124],
                ('143',4):[.77823871,.69574493,.70819011,.71518312,.55043262]}
            np.testing.assert_allclose(scores, expected[day,n], rtol=0, atol=6e-9)
            if n==3:
                def gain(rec,w=9):
                    a,b = summarize(rec,w)[:2]
                    return a-b
                unclipped = [(f,r) for f,r in selected if r[-1]<.999]
                print('all, five, raw, below .999', gain(inputs), gain(selected,5),
                      gain(selected,0), gain(unclipped))
                omit = [gain([(f,r) for f,r in selected if f!=x]) for x in {f for f,_ in selected}]
                print('omit-file gain range',min(omit),max(omit))


if __name__=='__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).resolve().parent)
