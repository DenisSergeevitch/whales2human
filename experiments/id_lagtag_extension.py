"""Interior pairs of the automatic-only screen. Keep original calibration."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np


def prepare(src, paths, command):
    import id_twoarrays_fetch as fetch
    import id_twoarrays_extract as extract
    import shutil
    base = paths/('interior-replay-'+command)
    base.mkdir(exist_ok=True)
    shutil.copyfile(here/'id-lagtag-interior.csv',base/'id-twoarrays-extra.csv')
    extract.here = base
    if command == 'fetch':
        fetch.folder = paths/'dual-interior'
        fetch.folder.mkdir(exist_ok=True)
        fetch.expected = {r[k]:r[k+'_sha256'] for r in rows for k in ('first','second')}
        for name in fetch.expected:
            fetch.download(name)
    else:
        sys.argv.append('--extra')
        extract.run(paths/'dual-interior',paths/'twoarrays-interior',command)


def evaluate(paths):
    import id_lagtag as test
    import id_lagtag_gate as gate
    import id_twoarrays as old
    import id_relink as replay
    test.old = old
    cache = paths/'twoarrays-interior'
    out = {}
    tracks = set()
    files = set()
    masked = Counter()
    for r in rows:
        day = r['first'].split('.')[1][:8]
        x = replay.series(cache,r['first'],0)
        y = replay.series(cache,r['second'],int(r['offset'])-51)
        for i,(a,b) in enumerate(zip(x,y)):
            links = test.seeds(a,b)
            group = ('none','single','multi')[min(len(links),2)]
            c = out.setdefault((day,group),Counter())
            c['windows'] += 1
            if not links:
                continue
            keys = list(links)
            popular = max(keys,key=lambda k:links[k][2])
            lags = [links[k][1] for k in keys]
            stream = np.concatenate(list(b.values()))
            for k,times in a.items():
                for t in times[(times >= 12.02) & (times < 16)]:
                    if group == 'multi':
                        files.add(r['first'])
                        if k in links:
                            left = [j for j in keys if j != k]
                            other = test.choose(t,left,[links[j][1] for j in left],stream)
                            masked['known'] += 1
                            masked['delay'] += int(other is not None)
                            for _,m,called,_,_,_ in gate.gate(r,i,a,t,k,left,'pooled',other,'transfer'):
                                if m == 'pooled_spec_both':
                                    masked['veto'] += called
                    call = test.choose(t,keys,lags,stream)
                    c['known' if k in keys else 'outside'] += 1
                    for _,method,called,correct,outsider,base in gate.gate(
                            r,i,a,t,k,keys,'pooled',call,'transfer'):
                        if method == 'pooled_spec_both':
                            if group == 'multi' and correct:
                                tracks.add((r['first'],k))
                            for name,value in zip(('calls','hits','false','popular'),
                                                  (called,correct,outsider,base)):
                                c[name] += value
                    c['delay_calls'] += int(call is not None)
                    c['delay_hits'] += int(call == k)
                    c['delay_false'] += int(call is not None and k not in keys)
                    c['delay_popular'] += int(call is not None and k == popular)
    cols = 'windows known outside delay_calls delay_hits delay_false delay_popular calls hits false popular'.split()
    print('day group',*cols)
    for (day,group),c in sorted(out.items()):
        print(day,group,*(c[k] for k in cols))
    print('multi files',len(files),'correct file-tracks',len(tracks),'masked known delay veto',
          masked['known'],masked['delay'],masked['veto'])
    assert sum(c['windows'] for c in out.values()) == 414


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    src,other,root = map(Path,sys.argv[1:4])
    sys.path[:0] = [str(here),str(src.resolve()),str(other.resolve())]
    with (here/'id-lagtag-interior.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 46
    mode = sys.argv[4]
    if mode in ('fetch','first','second'):
        prepare(src,root,mode)
    elif mode == 'score':
        import id_lagtag_gate as g
        g.mode = 'main'
        g.folder = root
        g.audio_dir = 'dual-interior'
        evaluate(root)
    else:
        raise ValueError(mode)
