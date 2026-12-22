"""Read raw samples independently. Compare absolute log ratios in power units."""
from hashlib import file_digest
from math import fsum, log10
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def extract(path,base):
    names = []
    for manifest in ('inputs.sha256','may-audio.sha256'):
        for line in (base/manifest).read_text().splitlines():
            digest,key = line.split()
            if key.startswith('S04/'):
                f = path/Path(key).name
                with f.open('rb') as stream:
                    assert file_digest(stream,'sha256').hexdigest()==digest
                if f.suffix=='.flac':
                    names.append(f.stem)
    assert len(names)==27
    for name in sorted(names):
        samples,hz = sf.read(path/(name+'.flac'),dtype='int16')
        assert hz==60000 and samples.ndim==1
        sheet = xlrd.open_workbook(str(path/(name+'.xls'))).sheets()[0]
        events = [[round(v.value*hz) for v in row[4:] if v.value!='']
                  for i,row in enumerate(sheet.get_rows()) if i]
        marks = [t for seq in events for t in seq]
        for row,seq in enumerate(events,2):
            if len(seq)<2 or seq[1]<seq[0]+7200:
                continue
            pair = []
            for t in seq[:2]:
                if t<5100 or t+900>=len(samples):
                    break
                if sum(-5100<=p-t<=900 for p in marks)!=1:
                    break
                w = samples[t-5100:t+901].astype(float)
                if max(w.max(),-w.min())>=32735:
                    break
                peak = w[5040:5160].tolist()
                mu = fsum(peak)/len(peak)
                high = max(abs(s-mu) for s in peak)**2
                def power(i):
                    v = w[i:i+600].tolist()
                    center = fsum(v)/600
                    return fsum((s-center)**2 for s in v)/600
                nums = high,power(5400),power(4200),power(300)
                if min(nums)<=0:
                    break
                pair.append(nums)
            if len(pair)==2:
                diff = log10(pair[0][0]/pair[1][0])
                if abs(diff)<=.3:
                    yield name,row,seq[1]-seq[0],diff,pair


def sign(x):
    return int(x>1e-10)-int(x< -1e-10)


table = list(extract(*map(Path,sys.argv[1:])))
for date in ('sw140','sw143'):
    slope,level = [],0
    for name,row,n,d,(a,b) in table:
        if name.startswith(date):
            continue
        slope.append(log10(a[1]/b[2])/log10((n-600)/600))
        level += sign(d)
    if not slope:
        continue
    slope.sort()
    k = len(slope)//2
    beta = max(0,(slope[k]+slope[-1-k])/2)
    for name,row,n,d,(a,b) in table:
        if not name.startswith(date):
            continue
        def wins(ix,t):
            scale = ((n-t)/600)**beta
            def error(first,next_one):
                return abs(log10(first[1]/(scale*next_one[ix])))
            return 1+sign(error(b,a)-error(a,b))
        print('case',name,row,int(abs(d)<=.1),wins(2,600),
              1+sign(d)*(1 if level>=0 else -1),wins(3,4500))
