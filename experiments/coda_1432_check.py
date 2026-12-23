"""Separate S04 read and direct Fourier sums, four similarities per assignment."""
from hashlib import sha256
import math
from pathlib import Path
import sys
import numpy as np
import soundfile
import xlrd


def blocks(path,base):
    table = {}
    for m in ['inputs.sha256','may-audio.sha256']:
        for line in (base/m).read_text().splitlines():
            digest,name = line.split()
            if name[:4]=='S04/':
                table[Path(name).name] = digest
    for file,digest in table.items():
        assert sha256((path/file).read_bytes()).hexdigest()==digest
    keys = sorted(Path(f).stem for f in table if f.endswith('.flac'))
    assert len(keys)==27
    for name in keys:
        x,rate = soundfile.read(path/(name+'.flac'),dtype='int16')
        assert rate==60000
        sheet = xlrd.open_workbook(str(path/(name+'.xls'))).sheets()[0]
        cells = {}
        for row in range(1,sheet.nrows):
            marks = [round(v*rate) for v in sheet.row_values(row)[4:] if v!='']
            cells[row+1] = (sheet.cell_value(row,1),marks)
        yield name,x.astype(float),cells


def extract(x,cells,whole):
    n = np.arange(120)
    w = (.5-.5*np.cos(2*np.pi*n/119))
    fourier = np.exp((-2j*np.pi/120)*np.outer(np.arange(10,41),n))
    all_marks = [t for role,y in cells.values() for t in y]
    for row,(role,y) in cells.items():
        if len(y)<3 or not y[0]<y[1]<y[2]:
            continue
        z = []
        for t in y[:3]:
            if t<120 or t+120>=len(x) or sum(abs(s-t)<300 for s in all_marks)!=1:
                break
            if np.max(np.abs(x[t-120:t+121]))>32734:
                break
            avg = np.sum(x[t-60:t+61])/121
            start = max(range(t-60,t+61),key=lambda k:abs(x[k]-avg))-60
            a = x[start:start+120]
            samples = (a-sum(a)/120)*w
            v = fourier@samples
            if np.min(np.abs(v))<1e-14:
                break
            z.append(v)
        if len(z)==3:
            norm = math.sqrt(math.fsum(t*t for t in samples)) if whole else np.linalg.norm(z[2])
            yield row,(y[0],y[1]-y[0],y[2],role,20*math.log10(norm),np.array(z))


def compare(a,b,c,d):
    def cos(v,x):
        return np.mean((np.conjugate(v)*x).real)
    delta = cos(a,c)+cos(b,d)-cos(a,d)-cos(b,c)
    return 1+int(delta>1e-10)-int(delta< -1e-10)


if __name__=='__main__':
    rng = np.random.default_rng(1397)
    if sys.argv[3:] not in ([], ['--whole']):
        raise ValueError('Optional flag: --whole')
    for name,x,raw in blocks(*map(Path,sys.argv[1:3])):
        items = dict(extract(x,raw,bool(sys.argv[3:])))
        used = set()
        for i,(l,p,r,role,e,u) in items.items():
            if i in used:
                continue
            options = [(abs(e-f),j) for j,(s,q,t,who,f,v) in items.items()
                       if j>i and j not in used and (s>r or t<l) and
                       2/3<=p/q<=1.5 and abs(e-f)<=6]
            if not options:
                continue
            gap,j = min(options)
            used.add(j)
            s,q,t,who,f,v = items[j]
            a,b = u/np.abs(u),v/np.abs(v)
            au,bv = (abs(y)/np.linalg.norm(y,axis=1)[:,None] for y in (u,v))
            first,second = (a[0]+a[1])/2,(b[0]+b[1])/2
            joint = compare(first,second,a[2],b[2])
            last = compare(a[1],b[1],a[2],b[2])
            mag = compare((au[0]+au[1])*15.5,(bv[0]+bv[1])*15.5,au[2],bv[2])
            null = sum(compare(first,second,rng.permutation(a[2]),rng.permutation(b[2]))
                       for _ in range(199))
            print('pair',name,i,j,int(who==role),int(gap<=3),joint,last,mag,null)
