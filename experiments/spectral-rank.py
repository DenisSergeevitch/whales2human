"""T-803. Predict the signs of local frequency changes at one marked click."""
import argparse
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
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


class Row(NamedTuple):
    file: str
    index: int
    role: int
    start: int
    end: int
    peak: float
    signal: np.ndarray
    prior: np.ndarray


def files(root, folder):
    return sorted({p.stem for p in checked_files(root, folder)})


def spectrum(samples):
    # One 4 ms window from each of three marks. Band bins 9 through 68.
    return abs(np.fft.rfft(samples, n=256, axis=1))[:,9:69]


def openings(root, stem, count):
    wave, fs = sf.read(root/(stem+'.flac'))
    assert fs==60000 and wave.ndim==1
    sheet = xlrd.open_workbook(str(root/(stem+'.xls'))).sheet_by_index(0)
    for i in range(1,sheet.nrows):
        n, role, _, _, *marks = sheet.row_values(i)
        t = [round(fs*v) for v in marks if v!='']
        if role not in (0,1) or len(t)!=n or n<count or min(np.diff(t))<1200:
            continue
        t = t[:count]
        if t[0]<1200 or t[-1]+1200>len(wave):
            continue
        pulse = np.stack([wave[q:q+240] for q in t])
        prior = np.stack([wave[q-960:q-720] for q in t])
        if min(abs(pulse).max(1).min(),abs(prior).max(1).min())<=0:
            continue
        yield Row(stem,i+1,int(role),t[0]-960,t[-1]+240,abs(pulse).max(),
                  spectrum(pulse[-3:]),spectrum(prior[-3:]))


def select(rows):
    end = defaultdict(int)
    for r in sorted(rows,key=lambda q:(q.file,q.end,q.index)):
        if r.start>=end[r.file]:
            end[r.file]=r.end
            yield r


def slopes(v, width):
    if width:
        padded = np.pad(v, ((0,0),(width//2,width//2)), mode='edge')
        smooth = np.lib.stride_tricks.sliding_window_view(padded,width,axis=1).mean(-1)
        v = v-smooth
    return np.sign(np.diff(v,axis=1))


def score(p,q):
    return (1+np.mean(p*q))/2


def evaluate(label, rows, width=9, details=False):
    if not rows:
        print(label, 'no support')
        return
    main = []
    rotated = []
    strata = defaultdict(list)
    for row in rows:
        a,b,c = slopes(row.signal,width)
        x,y,z = slopes(row.prior,width)
        main.append((score(b,c),score(a,c),score(y,z),score(x,z)))
        strata[row.file,row.role].append((row.end,row.index,b,c))
    for group in strata.values():
        n = len(group)
        if n<2:
            continue
        group.sort()
        for i, (_,_,b,c) in enumerate(group):
            rotated.append((score(b,c),score(b,group[(i+n//2)%n][-1])))
    m = np.mean(main,0)
    print(label,len(rows),'next older bg-next bg-older',*(f'{v:.8f}' for v in m),
          'gain',f'{m[0]-m[1]:.8f}', 'bg-gain',f'{m[2]-m[3]:.8f}')
    if rotated:
        print('  rotated sample',len(rotated),'true rotated',*(f'{v:.8f}' for v in np.mean(rotated,0)))
    if details:
        gains = [r[0]-r[1] for r in main]
        i = int(np.argmin(gains))
        print('  worst file, row, next, older',rows[i].file,rows[i].index,*main[i][:2])
        print('  wins ties losses',sum(g>0 for g in gains),gains.count(0),sum(g<0 for g in gains))


def run(root, manifest, details=False):
    stems = files(root,manifest)
    for date in ['140','143']:
        names = [k for k in stems if k[2:5]==date]
        print('May 2018 tag',date)
        all_rows = [r for name in names for r in openings(root,name,3)]
        primary = list(select(all_rows))
        if details:
            for r in primary:
                a,b,c = slopes(r.signal,9)
                print('row',r.file,r.index,'next older',score(b,c),score(a,c))
        evaluate('all',all_rows)
        evaluate('primary',primary,details=True)
        for role in (0,1):
            evaluate('role-'+str(role),[r for r in primary if r.role==role])
        evaluate('five bins',primary,5)
        evaluate('raw differences',primary,0)
        evaluate('below .999',[r for r in primary if r.peak<.999])
        for file in names:
            evaluate('omit '+file,[r for r in primary if r.file!=file])
        four = [r for name in names for r in openings(root,name,4)]
        evaluate('fourth',list(select(four)))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('S04', type=Path)
    p.add_argument('--manifest', type=Path, default=Path(__file__).resolve().parent)
    p.add_argument('--rows', action='store_true', help='print individual primary scores')
    args = p.parse_args()
    run(args.S04,args.manifest,args.rows)
