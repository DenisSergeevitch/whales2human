"""Score all five panels and omit each participating file in turn."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import load,mix,detect,spans,hits,match


def evaluate(a,b,panel):
    offset = {'together':0,'offset':4800}.get(panel, round(int(a[0][-1])/2))
    audio, refs, times = mix(a,b,offset,.25 if panel=='weak' else 1.,panel=='mono')
    peaks, stereo, shape = detect(audio,refs)
    close = sum(int(abs(i-j)<864) for i in times[0] for j in times[1])
    c = Counter(pairs=1,peaks=len(peaks),planted=sum(map(len,times)),
                recovered=match(peaks,times),close=close)
    for name, labels in [('stereo',stereo),('shape',shape)]:
        pred = spans(peaks,labels)
        correct = hits(pred,times)
        c[name+'_proposals'] = sum(p is not None for p in pred)
        c[name+'_spans'] = int(sum(correct))
        c[name] = int(all(correct))
        c[name+'_swapped'] = int(all(hits(pred[::-1],times)))
    return c


if __name__ == '__main__':
    clips = load(sys.argv[1])
    print('files and click counts',[(k,len(t)) for k,(t,_) in clips.items()])
    for panel in ['interrupt','together','offset','weak','mono']:
        results = {(i,j):evaluate(clips[i],clips[j],panel) for i,j in combinations(clips,2)}
        total = Counter()
        for c in results.values():
            total.update(c)
        print(panel,dict(total))
        print('omit: stereo minus shape', {k:sum(c['stereo']-c['shape']
              for pair,c in results.items() if k not in pair) for k in clips})
        print('pair order as combinations of listed files, X both, S stereo, M magnitude, - neither')
        print(''.join('-MSX'[2*c['stereo']+c['shape']] for c in results.values()))
