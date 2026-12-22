"""T-986. Independent repeated-window and reduced-panel audit."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import remote_peaks_extension_check as audit


def memberships(windows):
    # Sort whole byte records, without fingerprints. IDs are identical if
    # and only if all 7,001 two-byte samples agree. Windows are row-major.
    pcm = np.asarray(windows,dtype='<i2')
    assert pcm.shape==(146,7,7001)
    records = np.ascontiguousarray(pcm).view('V14002').reshape(-1)
    _,inverse = np.unique(records,return_inverse=True)
    token = inverse.reshape(len(pcm),7)
    assert not np.any(np.diff(np.sort(token,axis=1),axis=1)==0)
    same = (token[:,None,:]==token[None,:,:]).all(axis=2)
    matching = token[:,None,:,None]==token[None,:,None,:]
    shared = matching.sum(axis=(2,3))
    # Treat rows as connected even when there is no direct shared window.
    reach = shared>0
    for k in range(len(token)):
        reach |= reach[:,k,None] & reach[None,k,:]
    return same,shared,reach


def run(roots,loader=audit.load):
    panel,pins = audit.sheets(roots)
    names,marks,windows,rows = [],[],[],[]
    for file in sorted(panel):
        calls = panel[file]
        chunks = loader(roots,file,pins[file+'.WAV'],calls)
        for i in sorted(calls):
            t = calls[i]
            names.append((file,i))
            marks.append(t)
            raw = np.stack([chunks[i,j] for j in range(7)])
            windows.append(raw)
            parts = [audit.signals(y) for y in raw]
            native = [audit.flags(audit.align(t,parts,d,0)) for d in (0,1)]
            suspect = any(audit.align(t,parts,d,k) is not None
                          for k in [-17,17] for d in [0,1])
            rows.append((file,audit.flags(t),native,suspect))
    same,shared,reach = memberships(windows)
    for i,j in zip(*np.nonzero(np.triu(shared,1))):
        print(*names[i],*names[j],int(shared[i,j]),bool(same[i,j]),
              np.array_equal(marks[i],marks[j]))
    for label,adj in [('exact',same),('connected',reach)]:
        # The smallest column reachable in each row is the representative.
        first = adj.argmax(axis=1)
        ids = np.flatnonzero(first==np.arange(len(first)))
        assert np.array_equal(first[first],first)
        keep = [rows[i] for i in ids]
        print(label,len(keep),'of',len(rows))
        print('controls',sum(ctrl for _,_,_,ctrl in keep))
        pairs = [(a,b) for _,_,(a,b),_ in keep if a and b]
        print('paired',len(pairs),'differences',
              [sum(a[j]!=b[j] for a,b in pairs) for j in range(6)])
        print('worksheet',Counter(s[:3] for _,s,_,_ in keep))
        lines = []
        for d in (0,1):
            for clean in (False,True):
                audit.summary(lines,keep,d,clean)
        print(*lines,sep='\n')


if __name__=='__main__':
    run(list(map(Path,sys.argv[1:])))
