"""Export every multi-seed block for a scoring replay without audio."""
from pathlib import Path
import csv
import gzip
import json
import sys
import numpy as np


def blocks(src, lag, root):
    seen = set()
    for extra in (False, True):
        table = lag/'id-lagtag-interior.csv' if extra else src/'id-twoarrays.csv'
        folder = root/('twoarrays-interior' if extra else 'twoarrays')
        gate.audio_dir = 'dual-interior' if extra else 'dual-audio'
        with table.open() as f:
            for r in csv.DictReader(f):
                name = r['first']
                day = name.split('.')[1][:8]
                if not extra and day not in seen:
                    seen.add(day)
                    continue
                offset = int(r['offset'])-51
                with np.load(folder/(Path(name).stem+'.npz')) as z:
                    times, labels = z['times'], z['labels']
                with np.load(folder/(Path(r['second']).stem+'.npz')) as z:
                    pooled = z['times']-offset
                peaks = None
                for i in range(9):
                    t = times-i*20
                    seeds = {}
                    for k in sorted(set(labels)):
                        u = t[(labels == k) & (t >= 2) & (t < 7)]
                        if len(u) >= 5:
                            seeds[int(k)] = u
                    if len(seeds) < 2:
                        continue
                    if peaks is None:
                        peaks = one.receiver(r, root, offset) if extra else tag.pools(root,r['second'],offset)[1]

                    def cut(v):
                        return sorted((v[(v >= 20*i) & (v < 20*i+20)]-20*i).tolist())

                    def describe(time):
                        return gate.describe(name,r['first_sha256'],time+i*20)[:12]

                    sparse = cut(peaks)
                    lags = one.delays(seeds,np.array([p for p in sparse if p < 10]))
                    profiles = {}
                    for k, u in seeds.items():
                        spec = np.stack([describe(a) for a in u])
                        center = np.median(spec,axis=0)
                        profiles[k] = center, 2*np.median(np.linalg.norm(spec-center,axis=1))
                    picks = []
                    for j in np.flatnonzero((t >= 12.02) & (t < 16)):
                        x = describe(t[j])
                        order = sorted((np.linalg.norm(x-c),k) for k,(c,_) in profiles.items())
                        picks.append([t[j],int(labels[j]),[[k,bool(d<=profiles[k][1])] for d,k in order]])
                    yield dict(split='interior' if extra else 'transfer',file=name,receiver=r['second'],
                               block=i,marks=list(zip(t[(t>=0)&(t<20)].tolist(),labels[(t>=0)&(t<20)].tolist())),
                               sparse=sparse,pooled=cut(pooled),lag_ms={k:round(v*1000) for k,v in lags.items()},
                               picks=picks)


if __name__ == '__main__':
    source, lag, mono, root, output = map(Path,sys.argv[1:])
    sys.path[:0] = [str(d.resolve()) for d in (Path(__file__).parent,source,lag,mono)]
    import id_oneanchor as one
    import id_lagtag_gate as gate
    import id_lagtag as tag
    import id_crossmono_repeat
    one.repeat = id_crossmono_repeat
    gate.folder = root
    with gzip.GzipFile(filename=str(output),mode='wb',mtime=0) as f:
        for record in blocks(source,lag,root):
            f.write((json.dumps(record,allow_nan=False,separators=(',',':'))+'\n').encode())
