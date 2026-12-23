"""T-796. Second-window crest and a near-full-scale third window in S04."""
import argparse
from collections import Counter, defaultdict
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


RULES = {
    'peaks': [0,1], 'crest': [0,1,2], 'indicator': [0,1,3], 'RMS': [0,1,4],
    'expanded': [0,1,3,4,5,6], 'expanded+crest': [0,1,3,4,5,6,2],
}


class Row(NamedTuple):
    day: str
    file: str
    row: int
    start: int
    end: int
    x: list
    y: int


def collect(folder,manifest):
    stems = {p.stem for p in checked_files(folder, manifest)}
    result = []
    for stem in sorted(stems):
        wave,fs = sf.read(folder/(stem+'.flac'))
        assert fs==60000 and wave.ndim==1
        tab = xlrd.open_workbook(str(folder/(stem+'.xls'))).sheet_by_index(0)
        for i in range(1,tab.nrows):
            n,role,_,_,*alltimes = tab.row_values(i)
            t = [round(q*fs) for q in alltimes if q!='']
            if role not in (0,1) or n!=len(t) or n<3 or min(np.diff(t))<1200:
                continue
            if t[0]<1200 or t[2]+1200>len(wave):
                continue
            current = np.stack([wave[j:j+240] for j in t[:3]])
            rms = lambda v: np.sqrt(np.mean(v**2))
            a,b,c = abs(current).max(1)
            v = rms(current[1])
            assert v>0
            x = [a,b,np.log(b/v),int(b>=.999),v,*[rms(wave[j-960:j-360]) for j in t[:2]]]
            result.append(Row(stem[2:5],stem,i+1,t[0]-960,t[2]+240,x,int(c>=.999)))
    return result


def nonoverlap(data):
    sub = []
    for stem in sorted({r.file for r in data}):
        group = sorted([r for r in data if r.file==stem],key=lambda r:(r.end,r.row))
        count = sum(b.start<a.end for i,a in enumerate(group) for b in group[i+1:])
        start,kept = 0,0
        for row in group:
            if row.start>=start:
                sub.append(row)
                start,kept = row.end,kept+1
        print('overlap',stem,'rows, intersecting pairs, retained',len(group),count,kept)
    return sub


def predict(data,label,details):
    X,Y = np.asarray([r.x for r in data]),np.asarray([r.y for r in data])
    all_days = np.asarray([r.day for r in data])
    for date in ('140','143'):
        test = all_days==date
        if min(sum(test),sum(~test))<1:
            print(label,date,'unsupported')
            continue
        losses = {}
        for name,ids in RULES.items():
            x = X[:,ids]
            mu,sd = x[~test].mean(0),x[~test].std(0)
            sd[sd<1e-12] = 1
            z = (x-mu)/sd
            a,b = z[~test],Y[~test]
            beta = np.linalg.solve(a.T@a+10*np.eye(len(ids)),a.T@(b-b.mean()))
            p = np.clip(b.mean()+z[test]@beta,0,1)
            losses[name] = np.mean((p-Y[test])**2)
            if name=='crest':
                slope = beta[-1]
            if details and label=='full':
                for row,est in zip([r for r in data if r.day==date],p):
                    print('case',name,row.file,row.row,row.y,est,(est-row.y)**2)
        losses['repeat'] = np.mean((Y[test]-X[test,3])**2)
        gains = [losses['peaks']-losses['crest'],losses['expanded']-losses['expanded+crest']]
        print(label,date,'n and positive',sum(test),sum(Y[test]),'loss',*np.round(list(losses.values()),9),
              'slope and gains',slope,*gains)


def run(folder,manifest,details):
    data = collect(folder,manifest)
    print('order of losses',*RULES,'repeat')
    print('second and third flags',Counter((r.x[3],r.y) for r in data))
    predict(data,'full',details)
    predict([r for r in data if not r.x[3]],'below',False)
    predict(nonoverlap(data),'separate',False)
    for stem in sorted({r.file for r in data}):
        predict([r for r in data if r.file!=stem],'omit-'+stem,False)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--details',action='store_true')
    args = parser.parse_args()
    run(args.folder,Path(__file__).parent,args.details)
