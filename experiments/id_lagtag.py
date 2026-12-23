"""One observation, frozen early lags. Never use a later group to predict."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np


def seeds(a, b):
    early = {k:t[t < 10] for k,t in b.items() if min(t) < 10}
    links = {}
    for k,t in sorted(a.items()):
        x = t[(t >= 2) & (t < 7)]
        if len(x) >= 5:
            m = old.best_match(x, early)
            if m:
                links[k] = m[-1], m[2]/1000, len(x)
    counts = Counter(v[0] for v in links.values())
    return {k:v for k,v in links.items() if counts[v[0]] == 1}


def pools(root, name, offset):
    with np.load(root/'quality1622'/(Path(name).stem+'.npz')) as z:
        t, level = z['times'], z['x'][:,0]
    # The noise denominator is constant within each file second.
    groups = np.split(np.arange(len(t)), np.where(np.diff(np.floor(t)))[0]+1)
    keep = np.concatenate([g[np.argsort(-level[g], kind='stable')[:8]] for g in groups])
    return t-offset, t[keep]-offset


def choose(t, keys, delays, stream):
    matches = [k for k,d in zip(keys, delays)
               if np.any(abs(stream-(t+d)) <= .0100000001)]
    return matches[0] if len(matches) == 1 else None


def run(src, root, extra=None, mode="main"):
    seen = set()
    with (src/'id-twoarrays.csv').open() as f:
        for r in csv.DictReader(f):
            stamp = r['first'].split('.')[1]
            day = stamp[:8]
            split = 'transfer' if day in seen else 'screen'
            seen.add(day)
            offset = int(r['offset'])-51
            x = relink.series(root/'twoarrays', r['first'], 0)
            y = relink.series(root/'twoarrays', r['second'], offset)
            dense, sparse = pools(root, r['second'], offset)
            for i,(a,b) in enumerate(zip(x,y)):
                links = seeds(a,b)
                if (len(links) != 1 if mode == "single" else len(links) < 2):
                    continue
                streams = {'pooled': np.concatenate(list(b.values()))}
                for name,p in [('dense',dense), ('sparse',sparse)]:
                    streams[name] = p[(p >= i*20) & (p < i*20+20)]-i*20
                for t,k in sorted((t,k) for k,v in a.items() for t in v if 12.02 <= t < 16):
                    if mode == "mask" and k not in links:
                        continue
                    keys = [key for key in links if mode != "mask" or key != k]
                    lags = [links[key][1] for key in keys]
                    popular = max(keys, key=lambda key:links[key][2])
                    for name,p in streams.items():
                        call = choose(t,keys,lags,p)
                        if extra:
                            yield from extra(r,i,a,t,k,keys,name,call,split)
                            continue
                        cycle = choose(t,keys,lags[1:]+lags[:1],p)
                        shift = choose(t+.5,keys,lags,p)
                        assert (call is None) == (cycle is None)
                        yield (split,day,stamp,i,name,k,int(k in keys),call is not None,
                               call == k, call is not None and popular == k, cycle == k,
                               shift is not None, shift == k)


if __name__ == '__main__':
    source, replay, folder = map(Path,sys.argv[1:])
    sys.path[:0] = [str(source.resolve()),str(replay.resolve())]
    import id_twoarrays as old
    import id_relink as relink
    rows = list(run(source,folder))
    print('sample day method files windows known outsiders calls correct outsider_calls popular_correct cycled_correct shifted_calls shifted_correct')
    for split in ('transfer','screen'):
        days = sorted({r[1] for r in rows if r[0] == split})
        for d in ['all'] + days + ['-'+x for x in days]:
            for method in ('pooled','dense','sparse'):
                part = [r for r in rows if r[0] == split and r[4] == method and
                        (d in ('all',r[1]) or (d.startswith('-') and d[1:] != r[1]))]
                print(split,d,method,len({r[2] for r in part}),len({r[2:4] for r in part}),
                      sum(r[6] for r in part),sum(1-r[6] for r in part),
                      sum(r[7] for r in part),sum(r[8] for r in part),
                      sum(r[7] and not r[6] for r in part),
                      *(sum(r[j] for r in part) for j in range(9,13)))
