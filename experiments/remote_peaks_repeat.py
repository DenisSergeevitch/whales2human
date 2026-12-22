"""T-986. Exact sound reuse in the 146-row worksheet extension."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import remote_peaks_extension as ex


def replay(roots,loader=ex.clips):
    raw,times = {},{}
    def track(root,name,pin,batch):
        windows = dict(loader(root,name,pin,batch))
        for _,_,i,t in batch:
            key = name,i
            raw[key] = tuple(windows[i,j] for j in range(7))
            assert all(len(x)==14002 for x in raw[key])
            times[key] = tuple(t)
        return windows
    full = ex.replay(roots,track)
    assert len(raw)==len(full)==146 and list(raw)==sorted(raw)
    results = dict(zip(raw,full))
    seen,graph = {},defaultdict(set)
    for key in raw:
        seen.setdefault(raw[key],key)
    pairs = 0
    for a,b in combinations(raw,2):
        common = set(raw[a]).intersection(raw[b])
        if common:
            print('pair',a,b,len(common),'same order',raw[a]==raw[b],
                  'same times',times[a]==times[b])
            graph[a].add(b)
            graph[b].add(a)
            pairs += 1
    leaders,covered = [],set()
    for key in raw:
        if key in covered:
            continue
        leaders.append(key)
        todo = [key]
        while todo:
            k = todo.pop()
            if k not in covered:
                covered.add(k)
                todo.extend(graph[k])
    print('pairs with overlap',pairs)
    for label,keys in [('all-seven',list(seen.values())),('any-window',leaders)]:
        print(label,'retained',len(keys),'excluded',sorted(raw.keys()-set(keys)))
        rows = [results[k] for k in keys]
        print('shifted',sum(r[3] for r in rows))
        for e in (0,1):
            for clean in (False,True):
                ex.summary(rows,e,clean)


if __name__=='__main__':
    replay(list(map(Path,sys.argv[1:])))
