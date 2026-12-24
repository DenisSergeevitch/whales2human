"""Independent tag join and order statistics in doubled nanoseconds."""
from csv import reader
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


def load(f,g):
    assert sha256(f.read_bytes()).hexdigest()=='6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
    digest = sha256()
    with g.open('rb') as fp:
        for block in iter(lambda:fp.read(1024*1024),b''):
            digest.update(block)
    assert digest.hexdigest()=='266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    with f.open() as fp:
        table = reader(fp)
        header = next(table)
        names = ['ind','sfromtot','duration','label','ClickN','ICI_first','ICI_med']
        fields = [header.index(k) for k in names]
        unique = {}
        for cells in table:
            tag,t,d,k,n,x,m = [cells[i] for i in fields]
            if any(u in ('','NA') for u in (n,x,m)) or int(n)<2:
                continue
            key = tag,round(float(t)*1e9),round(float(d)*1e9),k,int(n),float(x),float(m)
            if key[1]>=0 and key[2]>0:
                unique.setdefault(key,int(cells[0]))
    tags = {key[0]:[] for key in unique}
    with g.open() as fp:
        next(fp)
        for line in fp:
            fields = line.replace('"','').split()
            if fields[2] in tags:
                tags[fields[2]].append(float(fields[1]))
    for tag,values in sorted(tags.items()):
        z = np.unique(np.rint(np.array(values)*1e9).astype(np.int64))
        if not len(z):
            continue
        gaps = np.diff(z)
        for (who,s,d,kind,n,x,m),row in unique.items():
            if who!=tag:
                continue
            i,j = z.searchsorted([s,s+d+1])
            if not (i>0 and j<len(z) and j==i+n):
                continue
            def ok(a,b):
                v = np.sort(gaps[a:b])
                h = (b-a)//2
                return int(abs(gaps[a]*.00012-x*120000)<=1 and
                           abs((v[h]+v[-1-h])*.00006-m*120000)<=1)
            print('case',tag,row,n,kind,ok(i-1,j-1),ok(i,j-1),ok(i,j))


if __name__=='__main__':
    load(*map(Path,sys.argv[1:]))
